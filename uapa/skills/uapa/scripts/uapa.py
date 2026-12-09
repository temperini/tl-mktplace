"""Local UAPA project lifecycle. It never executes imported code or installs plugins."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import sys
from string import Template
import tempfile
from zipfile import BadZipFile

from package_tools import (
    VERSION, archive, inspect_text, json_bytes, manifests, marketplace,
    read_json, safe_path, sha, unpack, validate_plugin,
)

BASE = Path(__file__).resolve().parents[1]
DOCUMENTS = {
    1: (("BRIEFING.json", "briefing"), ("ACTION_REGISTER.json", "action-register")),
    2: (("ROUTINE_BASELINE.json", "routine-baseline"),),
    3: (("ARCHITECTURE_BASELINE.json", "architecture-baseline"),),
    4: (("RELEASE_CANDIDATE.json", "release"),),
}
STAGES = {0: ("S08", "S10"), 1: ("S09", "S10"), 2: ("S11", "S13"), 3: ("S14", "S19"), 4: ("S19", "S20")}
MODES = ("CONTEXT-TO-PLUGIN", "IDEA-TO-PLUGIN", "HYBRID-TO-PLUGIN", "IMPROVE-PLUGIN",
         "PROCESS-TO-PLUGIN", "MIGRATE-PLUGIN", "DISCOVERY-FIRST")
LABELS = {"portable": "PORTABLE", "openai": "OPENAI", "claude": "CLAUDE", "codex": "CODEX"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load(path):
    return read_json(path.read_bytes())


def write_bytes(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def write(path, data):
    write_bytes(path, json_bytes(data))


@contextmanager
def lock(path):
    path.mkdir()
    try:
        yield
    finally:
        path.rmdir()


def check(data, schema, where="$"):
    """Validate the self-contained Draft 2020-12 subset used by UAPA's own contracts."""
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            try:
                check(data, option, where)
                break
            except ValueError:
                continue
        else:
            raise ValueError(f"{where}: nenhuma alternativa aceita.")
    if "enum" in schema and data not in schema["enum"]:
        raise ValueError(f"{where}: valor fora da enumeração.")
    kind = schema.get("type")
    types = {"string": str, "integer": int, "boolean": bool, "object": dict, "array": list, "null": type(None)}
    if kind and type(data) is not types[kind]:
        raise ValueError(f"{where}: esperado {kind}.")
    if kind == "object":
        properties = schema.get("properties", {})
        missing = set(schema.get("required", [])) - data.keys()
        extras = data.keys() - properties.keys() if schema.get("additionalProperties") is False else set()
        if missing or extras:
            raise ValueError(f"{where}: campos faltantes {sorted(missing)}, extras {sorted(extras)}.")
        for key, value in data.items():
            if key in properties:
                check(value, properties[key], f"{where}.{key}")
    if kind == "array":
        if len(data) < schema.get("minItems", 0):
            raise ValueError(f"{where}: faltam itens.")
        for index, value in enumerate(data):
            check(value, schema.get("items", {}), f"{where}[{index}]")
    if kind == "string" and (
        not schema.get("minLength", 0) <= len(data) <= schema.get("maxLength", len(data))
        or ("pattern" in schema and not re.search(schema["pattern"], data))
    ):
        raise ValueError(f"{where}: texto inválido.")
    if kind == "integer" and not schema.get("minimum", data) <= data <= schema.get("maximum", data):
        raise ValueError(f"{where}: fora da faixa permitida.")


def validate(name, data):
    safe_path(name)
    check(data, load(BASE / "schemas" / f"{name}.json"))
    return data


def read_gate(project, gate):
    return [validate(schema, load(project / filename)) for filename, schema in DOCUMENTS[gate]]


def stamp(project, gate, prior):
    return sha(json_bytes({"gate": gate, "documents": read_gate(project, gate), "prior": prior}))


def approvals(project, state):
    active = []
    for gate in DOCUMENTS:
        prior = active[-1]["digest"] if active else None
        try:
            digest = stamp(project, gate, prior)
        except (OSError, ValueError):
            break
        entry = next((item for item in reversed(state["decision_log"])
                      if item["gate"] == gate and item["digest"] == digest), None)
        if not entry:
            break
        active.append(entry)
    return active


def project_status(project, original=None):
    state = original if original is not None else validate("project-state", load(project / "PROJECT_STATE.json"))
    active = approvals(project, state)
    count = len(active)
    current = STAGES[count][0]
    if (project / "RELEASE_CANDIDATE.json").is_file() and count >= 3:
        try:
            checked_artifacts(project, active[2]["digest"])
            current = "S19"
        except (OSError, ValueError, BadZipFile):
            active = active[:3]
            count = len(active)
            current = STAGES[count][0]
    if (project / "DISTRIBUTION.json").is_file() and count == 4:
        marker = load(project / "DISTRIBUTION.json")
        if marker.get("gate_digest") == active[-1]["digest"]:
            current = "S20"
    candidate = current in {"S19", "S20"}
    return {**state, "approvals": active, "current_state": current,
            "next_allowed_state": STAGES[count][1] if current != "S20" else "S21",
            "test_status": "VALIDACAO_ESTATICA" if candidate else "TESTES_PENDENTES",
            "artifact_paths": [item["filename"] for item in read_gate(project, 4)[0]["artifacts"]] if candidate else []}


def initialize(project, name, mode, title):
    state = {"project_id":name, "project_name":title or name, "creation_mode":mode,
             "current_state":"S00", "briefing_version":None, "routine_version":None,
             "architecture_version":None, "source_inventory":[], "action_register":[],
             "decision_log":[], "approvals":[], "research_status":"PRECISA_DE_BUSCA",
             "artifact_paths":[], "test_status":"TESTES_PENDENTES", "pending_issues":[],
             "next_allowed_state":"S08", "created_at":now()}
    validate("project-state", state)
    project.mkdir(mode=0o700)
    write(project / "PROJECT_STATE.json", state)
    return state


def verify_documents(project, gate, docs):
    if gate == 1:
        brief, actions = docs
        sources = [item["source_id"] for item in brief["source_inventory"]]
        known = set()
        for action in actions:
            key = action["action_id"]
            if key in known or set(action["source_ids"]) - set(sources):
                raise ValueError("ID de ação duplicado ou fonte ausente.")
            if action["user_decision"] != "EXCLUIR" and set(action["dependencies"]) - known:
                raise ValueError("As dependências das ações devem estar registradas antes das ações dependentes.")
            known.add(key)
    if gate == 2:
        actions = {a["action_id"]: a for a in read_gate(project, 1)[1]
                   if a["user_decision"] not in {"EXCLUIR","INVESTIGAR"}}
        known = set()
        for step in docs[0]["steps"]:
            if (step["step_id"] in known or set(step["dependencies"]) - known
                    or step["action_id"] not in actions):
                raise ValueError("Etapa duplicada, ação inelegível ou dependência fora de ordem.")
            known.add(step["step_id"])
    if gate == 3:
        plan = docs[0]
        routine = read_gate(project, 2)[0]
        if plan["routine_version"] != routine["version"]:
            raise ValueError("Arquitetura aponta para outra versão da rotina.")
        if set(routine["permissions"]) != set(plan["permissions"]):
            raise ValueError("A arquitetura deve preservar as permissões aprovadas na rotina.")
        for step in routine["steps"]:
            if set(step["allowed_tools"]) - set(plan["permissions"]):
                raise ValueError("Etapa usa ferramenta fora das permissões aprovadas.")
        if plan["dependencies"] or plan["integrations"]:
            raise ValueError("Geração automática suporta skills sem integrações ou dependências externas.")
        if len(plan["description"]) > 1024 or len(plan["platform_targets"]) != len(set(plan["platform_targets"])):
            raise ValueError("Descrição longa demais ou plataforma repetida.")


def propose(project, gate, inputs):
    state = project_status(project)
    if len(state["approvals"]) < gate - 1:
        raise ValueError("Aprovação anterior ausente.")
    if len(inputs) != len(DOCUMENTS[gate]):
        raise ValueError("Quantidade incorreta de documentos da proposta.")
    docs = [validate(schema, load(path)) for path, (_, schema) in zip(inputs, DOCUMENTS[gate])]
    verify_documents(project, gate, docs)
    for (name, _), data in zip(DOCUMENTS[gate], docs):
        inspect_text(name, json_bytes(data))
    for (name, _), data in zip(DOCUMENTS[gate], docs):
        write(project / name, data)
    if gate == 1:
        brief, actions = docs
        state.update(briefing_version=brief["briefing_version"], source_inventory=brief["source_inventory"],
                     action_register=[item["action_id"] for item in actions])
    if gate == 2:
        state["routine_version"] = docs[0]["version"]
    if gate == 3:
        state["architecture_version"] = docs[0]["version"]
    state = project_status(project, state)
    write(project / "PROJECT_STATE.json", state)
    return state


def approve(project, gate, reference, explicit):
    state = project_status(project)
    if not explicit or len(state["approvals"]) < gate - 1:
        raise ValueError("Cada gate exige os anteriores e uma aprovação humana explícita.")
    if not reference.strip():
        raise ValueError("Referência humana da aprovação é obrigatória.")
    inspect_text("approval.json", json_bytes(reference))
    docs = read_gate(project, gate)
    verify_documents(project, gate, docs)
    if gate == 4:
        checked_artifacts(project, state["approvals"][2]["digest"])
    if len(state["approvals"]) >= gate:
        return state
    prior = state["approvals"][gate - 2]["digest"] if gate > 1 else None
    item = dict(gate=gate, digest=stamp(project, gate, prior), reference=reference, approved_at=now())
    state["decision_log"].append(item)
    state = project_status(project, state)
    write(project / "PROJECT_STATE.json", state)
    return state


def render(name, values):
    template = Template((BASE / "templates" / name).read_text(encoding="utf-8"))
    return template.substitute(values).encode()


def generate(project, release_version=None):
    state = project_status(project)
    if len(state["approvals"]) < 3:
        raise ValueError("Gates 1, 2 e 3 são obrigatórios antes da geração.")
    routine = read_gate(project, 2)[0]
    plan = read_gate(project, 3)[0]
    verify_documents(project, 3, [plan])
    slug = state["project_id"]
    if plan["skills"] != [slug]:
        raise ValueError("A fábrica gera uma skill cujo ID coincide com o projeto.")
    version = release_version or plan["version"]
    if not VERSION.fullmatch(version) or version != plan["version"]:
        raise ValueError("Use a versão aprovada no Gate 3.")
    backups = project / "candidates"
    backups.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=project) as tmp:
        root = Path(tmp)
        skill = f"skills/{slug}/"
        plain = dict(slug=slug, version=version, routine_version=routine["version"], display_name=plan["display_name"],
                     description=plan["description"])
        quoted = {**plain, "description":json.dumps(plan["description"], ensure_ascii=False)}
        eligible = {step["action_id"] for step in routine["steps"]}
        actions = [item for item in read_gate(project, 1)[1] if item["action_id"] in eligible]
        approved = state["approvals"][1]
        routine = {**routine, "approved_at":approved["approved_at"], "approval_reference":None}
        cleaned_actions = [{k:v for k,v in item.items() if k not in {"source_ids"}} for item in actions]
        public_plan = {**plan,"approval_reference":None}
        files = {
            skill + "SKILL.md":render("plugin-skill.md", quoted),
            skill + "references/routine.json":json_bytes(routine),
            skill + "references/actions.json":json_bytes(cleaned_actions),
            skill + "references/architecture.json":json_bytes(public_plan),
            skill + "references/evolucao.md":(BASE / "references/evolucao.md").read_bytes(),
            skill + "references/execution-report.schema.json":(BASE / "schemas/execution-report.json").read_bytes(),
            "README.md":render("plugin-readme.md", plain),
            "CHANGELOG.md":f"# Histórico\n\n## {version}\n\nVersão candidata gerada a partir da rotina {routine['version']}.\n".encode(),
        }
        report = dict(version=version, architecture_digest=state["approvals"][2]["digest"], artifacts=[], tests=[], status="CANDIDATA_A_HOMOLOGACAO")
        for target in plan["platform_targets"]:
            payload = files | manifests(slug, plan["display_name"], plan["description"], version, target)
            if target == "codex":
                loc, market = marketplace(slug, target)
                payload = {loc:market} | {f"plugins/{slug}/{name}":data for name,data in payload.items()}
            name = f"{slug}-v{version}-{LABELS[target]}.zip"
            path = root / name
            archive(path, payload)
            result = validate_plugin(unpack(path))
            data = path.read_bytes()
            report["artifacts"].append(dict(filename=name, platform=target, size=len(data), sha256=sha(data)))
            report["tests"].append({"type":"ESTATICO","status":"PASSOU", "platform":target, **result})
        validate("release", report)
        # A content-addressed store preserves earlier candidates through rebuilds.
        for item in report["artifacts"]:
            folder = backups / item["sha256"]
            folder.mkdir(exist_ok=True)
            write_bytes(folder / item["filename"], (root / item["filename"]).read_bytes())
        write(project / "RELEASE_CANDIDATE.json", report)
    write(project / "PROJECT_STATE.json", project_status(project))
    return report


def checked_artifacts(project, architecture_digest):
    report = read_gate(project, 4)[0]
    if report["architecture_digest"] != architecture_digest:
        raise ValueError("O candidato pertence a outra arquitetura aprovada.")
    for item in report["artifacts"]:
        name = safe_path(item["filename"])
        if len(name.parts) != 1:
            raise ValueError("Nome de candidato inválido.")
        path = project / "candidates" / item["sha256"] / str(name)
        data = path.read_bytes()
        if len(data) != item["size"] or sha(data) != item["sha256"]:
            raise ValueError("Candidato alterado desde a validação.")
    return report


def release(project, output):
    state = project_status(project)
    if len(state["approvals"]) != 4:
        raise ValueError("Homologação vinculada ao pacote é obrigatória.")
    report = checked_artifacts(project, state["approvals"][2]["digest"])
    output.mkdir(parents=True, exist_ok=True)
    for item in report["artifacts"]:
        target = output / item["filename"]
        if target.exists() and sha(target.read_bytes()) != item["sha256"]:
            raise ValueError("Destino contém outra distribuição com o mesmo nome.")
    for item in report["artifacts"]:
        name = item["filename"]
        write_bytes(output / name, (project / "candidates" / item["sha256"] / name).read_bytes())
    write(project / "DISTRIBUTION.json", {"gate_digest":state["approvals"][-1]["digest"], "at":now()})
    return {**report, "status":"HOMOLOGADA_PELO_USUARIO"}


def catalog(action, path, item):
    data = validate("plugin-registry", load(path) if path.exists() else [])
    if action == "list":
        return data
    if item is None:
        raise ValueError("Informe projeto ou destino.")
    if action == "export":
        if item.exists():
            raise ValueError("O arquivo de exportação já existe.")
        write(item, data)
        return data
    if action == "import":
        incoming = validate("plugin-registry", load(item))
    else:
        state = project_status(item)
        if len(state["approvals"]) < 4:
            raise ValueError("Registre a versão homologada no catálogo.")
        plan = read_gate(item, 3)[0]
        report = checked_artifacts(item, state["approvals"][2]["digest"])
        slug = state["project_id"]
        incoming = [dict(plugin_id=slug,name=plan["display_name"],slug=slug,description=plan["description"],
                         version=report["version"],routine_version=plan["routine_version"],
                         platforms=plan["platform_targets"],skills=plan["skills"],dependencies=plan["dependencies"],
                         permissions=plan["permissions"],artifact_paths=state["artifact_paths"],
                         installation_status="INSTALACAO_PENDENTE",test_status=state["test_status"],
                         created_at=state["created_at"],updated_at=now(),
                         last_research_at=load(item / "RESEARCH_LOG.json")["checked_at"] if (item / "RESEARCH_LOG.json").exists() else None,
                         available_updates=[],status="HOMOLOGADA_PELO_USUARIO")]
    merged = {(row["plugin_id"], row["version"]):row for row in data}
    for row in incoming:
        merged[(row["plugin_id"], row["version"])] = row
    data = validate("plugin-registry", list(merged.values()))
    inspect_text("catalog.json", json_bytes(data))
    write(path, data)
    return data


def checkpoint(project, destination):
    project_status(project)
    files = {path.relative_to(project).as_posix():path.read_bytes() for path in project.rglob("*")
             if path.is_file() and not path.is_symlink() and (
                 path.parent == project and (path.name in {filename for group in DOCUMENTS.values() for filename, _ in group}
                     or path.name in {"PROJECT_STATE.json","RESEARCH_LOG.json","MODEL_REGISTRY.json","DISTRIBUTION.json"}) or
                 path.parent.parent == project / "candidates" and path.suffix == ".zip"
             )}
    if destination.exists():
        raise ValueError("O checkpoint já existe.")
    archive(destination, files)
    return {"sha256": sha(destination.read_bytes()), "files": len(files)}


def restore(source, project):
    files = unpack(source)
    state = validate("project-state", read_json(files["PROJECT_STATE.json"]))
    allowed = {file for group in DOCUMENTS.values() for file, _ in group}
    allowed |= {"PROJECT_STATE.json", "DISTRIBUTION.json", "RESEARCH_LOG.json", "MODEL_REGISTRY.json"}
    for name, data in files.items():
        if name in allowed:
            continue
        parts = safe_path(name).parts
        if (len(parts) != 3 or parts[0] != "candidates" or parts[1] != sha(data)
                or not parts[-1].endswith(".zip")):
            raise ValueError("Entrada inesperada no checkpoint.")
    if project.exists():
        raise ValueError("O destino de recuperação já existe.")
    with tempfile.TemporaryDirectory(dir=project.parent) as tmp:
        staged = Path(tmp) / "project"
        staged.mkdir(mode=0o700)
        for name, data in files.items():
            path = staged / name
            path.parent.mkdir(parents=True, exist_ok=True)
            write_bytes(path, data)
        result = project_status(staged, state)
        staged.rename(project)
    return result



def record_research(project, log_path, models_path):
    state = project_status(project)
    log = validate("research-log", load(log_path))
    inspect_text("research.json", json_bytes(log))
    known = project / "MODEL_REGISTRY.json"
    previous = validate("model-registry", load(known)) if known.exists() else []
    models = validate("model-registry", load(models_path)) if models_path else []
    if log["status"] == "PESQUISA_VERIFICADA" and (
        {row["vendor"] for row in models} != {"OpenAI", "Anthropic"}
        or not log["sources"] or any(row["checked_at"] != log["checked_at"] for row in models)
    ):
        raise ValueError("Consulta verificada exige evidências e registros datados dos dois fabricantes.")
    if log["status"] == "PESQUISA_INDISPONIVEL" and models:
        raise ValueError("Use o último snapshot quando a pesquisa estiver indisponível.")
    key = lambda row: (row["vendor"], row["official_model_id"] or row["model_name"])
    previous_rows = {key(row):row for row in previous}
    incoming_rows = {key(row):row for row in models}
    added = sorted(set(incoming_rows) - set(previous_rows))
    removed = sorted(set(previous_rows) - set(incoming_rows)) if log["status"] == "PESQUISA_VERIFICADA" else []
    if models:
        combined = models if log["status"] == "PESQUISA_VERIFICADA" else list((previous_rows | incoming_rows).values())
        inspect_text("models.json", json_bytes(combined))
        write(known, combined)
    write(project / "RESEARCH_LOG.json", log)
    write(project / "PROJECT_STATE.json", {**state,"research_status":log["status"]})
    return {"status":log["status"], "added":added, "removed_from_catalog":removed,
            "previous_snapshot_preserved":not models and known.exists()}


def compare(old, new):
    if not VERSION.fullmatch(old) or not VERSION.fullmatch(new):
        raise ValueError("Informe versões MAJOR.MINOR.PATCH.")
    before = tuple(map(int, old.split(".")))
    after = tuple(map(int, new.split(".")))
    kind = "IGUAL" if before == after else "MAJOR" if before[0] != after[0] else "MINOR" if before[1] != after[1] else "PATCH"
    return {"before":old, "after":new, "change":kind, "rollback":after < before}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("init","status","propose","approve","build","release","checkpoint","research-record"):
        sub.add_parser(command).add_argument("project", type=Path)
    sub.choices["init"].add_argument("slug")
    sub.choices["init"].add_argument("--title")
    sub.choices["init"].add_argument("--mode", choices=MODES, required=True)
    sub.choices["propose"].add_argument("gate", type=int, choices=[1,2,3])
    sub.choices["propose"].add_argument("inputs", type=Path, nargs="+")
    sub.choices["approve"].add_argument("gate", type=int, choices=[1,2,3,4])
    sub.choices["approve"].add_argument("--ref", required=True)
    sub.choices["approve"].add_argument("--human", action="store_true")
    for command in ("release", "checkpoint"):
        sub.choices[command].add_argument("destination", type=Path)
    sub.choices["research-record"].add_argument("research_log", type=Path)
    sub.choices["research-record"].add_argument("--models", type=Path)
    zip_check = sub.add_parser("validate-zip")
    zip_check.add_argument("file", type=Path)
    json_check = sub.add_parser("validate-json")
    json_check.add_argument("schema", choices=[path.stem for path in (BASE / "schemas").glob("*.json")])
    json_check.add_argument("file", type=Path)
    cat = sub.add_parser("catalog")
    cat.add_argument("action", choices=["list","add","export","import"])
    cat.add_argument("catalog", type=Path)
    cat.add_argument("item", type=Path, nargs="?")
    recovery = sub.add_parser("restore")
    recovery.add_argument("source", type=Path)
    recovery.add_argument("destination", type=Path)
    versions = sub.add_parser("compare")
    versions.add_argument("old")
    versions.add_argument("new")
    a = parser.parse_args()
    try:
        if a.command == "init":
            result = initialize(a.project, a.slug, a.mode, a.title)
        elif a.command == "validate-zip":
            result = validate_plugin(unpack(a.file))
        elif a.command == "validate-json":
            validate(a.schema, load(a.file))
            result = {"valid": True, "schema":a.schema}
        elif a.command == "restore":
            result = restore(a.source, a.destination)
        elif a.command == "compare":
            result = compare(a.old, a.new)
        elif a.command == "catalog":
            if a.action == "list":
                result = catalog(a.action, a.catalog, a.item)
            else:
                with lock(a.catalog.with_name(a.catalog.name + ".lock")):
                    result = catalog(a.action, a.catalog, a.item)
        elif a.command == "status":
            result = project_status(a.project)
        else:
            operations = {"propose":lambda:propose(a.project,a.gate,a.inputs),
                          "approve":lambda:approve(a.project,a.gate,a.ref,a.human),
                          "build":lambda:generate(a.project),
                          "release":lambda:release(a.project,a.destination),
                          "checkpoint":lambda:checkpoint(a.project,a.destination),
                          "research-record":lambda:record_research(a.project,a.research_log,a.models)}
            with lock(a.project / ".uapa-lock"):
                result = operations[a.command]()
    except (OSError, ValueError, KeyError, IndexError, TypeError, BadZipFile) as error:
        print(f"UAPA: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
