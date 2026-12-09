"""Deterministic archive and manifest helpers; never run package content."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile

SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")
PORTABLE = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
GATE_SECRET = re.compile(
    r"sk-(?:ant-|proj-)?[A-Za-z0-9_-]{22,}|gh[pousr]_[A-Za-z0-9]{25,}|"
    r"AKIA[A-Z0-9]{16}|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"
)
MAX_BYTES = 30_000_000
SAFE_PART = re.compile(r"[A-Za-z0-9._-]+")
TEXT_EXTENSIONS = {".json", ".md", ".txt", ".py", ".yaml", ".yml", ".html", ".css", ".js", ".svg"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read_json(data):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("JSON contém chaves duplicadas.")
        return result

    def invalid(value):
        raise ValueError(f"Número JSON inválido: {value}")

    return json.loads(data, object_pairs_hook=unique, parse_constant=invalid)


def safe_path(name):
    path = PurePosixPath(name)
    reserved = {"con", "prn", "aux", "nul"}
    reserved.update(f"{prefix}{n}" for prefix in ("com", "lpt") for n in range(1, 10))
    if not path.parts or any(
        not SAFE_PART.fullmatch(part) or part in {".", ".."} or part.endswith(".")
        or part.split(".")[0].casefold() in reserved
        for part in name.split("/")
    ):
        raise ValueError(f"Caminho inseguro no pacote: {name!r}")
    if path.as_posix() != name:
        raise ValueError(f"Caminho não canônico: {name!r}")
    return path


def inspect_text(name, data):
    suffix = PurePosixPath(name).suffix.lower()
    if suffix not in TEXT_EXTENSIONS:
        return
    source = data.decode("utf-8")
    if GATE_SECRET.search(source):
        raise ValueError(f"Possível segredo em {name}; revise localmente.")
    if re.search(r"\[TODO(?::[^\]]*)?\]|\{\{(?:TODO|PLACEHOLDER)\}\}", source):
        raise ValueError(f"Placeholder crítico em {name}.")
    if suffix == ".json":
        read_json(source)


def archive(path, files):
    if len(files) > 1000 or sum(map(len, files.values())) > MAX_BYTES:
        raise ValueError("Pacote acima dos limites locais.")
    for name, data in files.items():
        safe_path(name)
        inspect_text(name, data)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zip_out:
        for name, data in sorted(files.items()):
            member = zipfile.ZipInfo(name, (2026, 12, 9, 0, 0, 0))
            member.external_attr = (stat.S_IFREG | 0o644) << 16
            member.compress_type = zipfile.ZIP_DEFLATED
            zip_out.writestr(member, data)


def unpack(path):
    files = {}
    seen = set()
    seen_directories = set()
    with zipfile.ZipFile(path) as source:
        entries = source.infolist()
        if len(entries) > 1000 or sum(entry.file_size for entry in entries) > MAX_BYTES:
            raise ValueError("ZIP acima dos limites locais.")
        for entry in entries:
            kind = stat.S_IFMT(entry.external_attr >> 16)
            name = entry.filename.removesuffix("/") if entry.is_dir() else entry.filename
            member = safe_path(name)
            normalized = name.casefold()
            if kind not in {0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG} or entry.flag_bits & 1:
                raise ValueError("ZIP contém link, entrada especial ou conteúdo cifrado.")
            if normalized in seen:
                raise ValueError(f"Caminho duplicado ou ambíguo: {name}")
            seen.add(normalized)
            if entry.is_dir():
                seen_directories.add(normalized)
                continue
            data = source.read(entry)
            inspect_text(name, data)
            files[name] = data
        paths = {name.casefold() for name in files}
        for name in paths | seen_directories:
            if any(parent.as_posix() in paths for parent in PurePosixPath(name).parents):
                raise ValueError(f"Conflito arquivo/diretório: {name}")
    return files


def manifests(slug, title, description, version, platform, author=None, branded=False):
    author_fields = {"author": {"name": author}} if author else {}
    common = dict(name=slug, version=version, description=description, **author_fields)
    interface = dict(displayName=title, shortDescription="Fábrica de plugins" if branded else "Rotina especializada",
                     longDescription=description, category="Productivity", capabilities=["Interactive"],
                     defaultPrompt=f"{title}, mostre como começar.")
    if author:
        interface["developerName"] = author
    if branded:
        common["homepage"] = "https://www.techlemonade.org"
        interface.update(brandColor="#00572D", brandColorDark="#FFF200",
                         logo="./assets/logo-light.png", logoDark="./assets/logo-dark.png",
                         composerIcon="./assets/logo-light.png", composerIconDark="./assets/logo-dark.png")
    if platform in {"openai", "portable"}:
        portable = {"$schema": PORTABLE, **common}
        if platform == "openai":
            portable["extensions"] = {"com.openai": {"interface": interface}}
        return {"plugin.json": json_bytes(portable)}
    if platform == "claude":
        return {".claude-plugin/plugin.json": json_bytes(common)}
    if platform == "codex":
        legacy = {key: val for key, val in interface.items()
                  if key not in {"logo", "logoDark", "composerIconDark", "brandColorDark"}}
        if branded:
            legacy["logo"] = "./assets/logo-light.png"
        native = {**common, "skills": "./skills/", "interface": legacy}
        portable = {"$schema": PORTABLE, **common}
        return {"plugin.json": json_bytes(portable), ".codex-plugin/plugin.json": json_bytes(native)}
    raise ValueError(f"Plataforma inválida: {platform}")


def marketplace(slug, platform, author=None, name="uapa-local"):
    path = "./plugins/" + slug
    if platform == "claude":
        manifest = {"name": name, "owner": {"name": author or slug}, "plugins": [{"name": slug, "source": path}]}
        return ".claude-plugin/marketplace.json", json_bytes(manifest)
    if platform == "codex":
        manifest = {"name": name, "plugins": [{"name": slug, "source": {"source": "local", "path": path},
                                               "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                                               "category": "Productivity"}]}
        return ".agents/plugins/marketplace.json", json_bytes(manifest)
    raise ValueError("Marketplace aplica-se somente a Claude Code e Codex.")


def locate(files):
    marketplace_path = ".agents/plugins/marketplace.json"
    if marketplace_path in files:
        market = read_json(files[marketplace_path])
        path = safe_path(market["plugins"][0]["source"]["path"].removeprefix("./"))
        prefix = f"{path.as_posix()}/"
        return {name[len(prefix):]: data for name, data in files.items() if name.startswith(prefix)}
    if not any(item in files for item in ("plugin.json", ".claude-plugin/plugin.json")):
        roots = {name.split("/")[0] for name in files}
        if len(roots) == 1 and all("/" in name for name in files):
            return {name.split("/", 1)[1]: data for name, data in files.items()}
    return files


def validate_plugin(files):
    files = locate(files)
    manifest_names = [item for item in
                      ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
                      if item in files]
    if not manifest_names:
        raise ValueError("Manifesto de plugin ausente.")
    identities = set()
    for name in manifest_names:
        manifest = read_json(files[name])
        slug, version = manifest["name"], manifest["version"]
        if len(slug) > 64 or not SLUG.fullmatch(slug) or not VERSION.fullmatch(version):
            raise ValueError("Identidade ou versão do manifesto inválida.")
        if not isinstance(manifest.get("description"), str) or not manifest["description"].strip():
            raise ValueError("Descrição ausente no manifesto.")
        identities.add((slug, version))
        if name == "plugin.json" and manifest.get("$schema") != PORTABLE:
            raise ValueError("Schema do manifesto portátil ausente ou inválido.")
        extension = manifest.get("extensions", {}).get("com.openai", {})
        interface = extension.get("interface", manifest.get("interface", {}))
        if len(interface.get("shortDescription", "")) > 30:
            raise ValueError("Descrição curta de OpenAI acima do limite.")
        for key in ("logo", "logoDark", "composerIcon", "composerIconDark"):
            if key in interface and safe_path(interface[key].removeprefix("./")).as_posix() not in files:
                raise ValueError(f"Ativo não encontrado: {interface[key]}")
    if len(identities) != 1:
        raise ValueError("Manifestos com identidades divergentes.")
    skills = []
    for name, data in files.items():
        parts = name.split("/")
        if len(parts) != 3 or parts[0] != "skills" or parts[-1] != "SKILL.md":
            continue
        text = data.decode("utf-8")
        header = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not header or len(data) > 1_048_576:
            raise ValueError(f"Frontmatter ausente ou skill grande demais: {name}")
        fields = {}
        # The factory uses flat, JSON-compatible quoted or YAML plain scalar values.
        for line in header[1].splitlines():
            key, value = line.split(":", 1)
            value = value.strip()
            if key in fields or key not in {"name", "description"} or not value:
                raise ValueError(f"Frontmatter fora do formato aceito: {name}")
            fields[key] = read_json(value) if value.startswith('"') else value
        slug = fields.get("name", "")
        description = fields.get("description", "")
        if slug != parts[1] or not SLUG.fullmatch(slug) or len(slug) > 64 or not 1 <= len(description) <= 1024:
            raise ValueError(f"Nome ou descrição inválidos: {name}")
        if not text[header.end():].strip():
            raise ValueError(f"Skill sem instruções: {name}")
        for ref in re.findall(r"\]\(([^\s)]+)\)", text):
            if re.match(r"(?:https?://|#)", ref):
                continue
            relative = safe_path(ref.rstrip("/"))
            target = (PurePosixPath(name).parent / relative).as_posix()
            if target not in files and not any(item.startswith(f"{target}/") for item in files):
                raise ValueError(f"Referência ausente: {ref}")
        skills.append(slug)
    if not skills:
        raise ValueError("Nenhuma skill utilizável encontrada.")
    slug, version = identities.pop()
    return dict(plugin=slug, version=version, skills=sorted(skills), manifests=manifest_names, file_count=len(files))
