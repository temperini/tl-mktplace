"""Build the branded UAPA and its offline marketplace bundles."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/uapa/scripts"))
from package_tools import archive, json_bytes, manifests, marketplace, read_json, sha, unpack, validate_plugin

VERSION = "0.9.0"
SLUG = "uapa-techlemonade"
TITLE = "UAPA | Tech Lemonade"
DESCRIPTION = "Crie e evolua plugins para rotinas profissionais com pesquisa, aprovações por versão e empacotamento."
AUTHOR = "Tech Lemonade"
PREFIX = f"UAPA-TechLemonade-v{VERSION}"


def files_under(folder):
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in folder.rglob("*") if path.is_file() and not path.is_symlink()
            and "__pycache__" not in path.parts and "downloads" not in path.relative_to(folder).parts and not any(part.startswith(".") for part in path.relative_to(folder).parts)}


def build(out):
    out.mkdir(exist_ok=True, parents=True)
    payload = {f"skills/{key}":value for key,value in files_under(ROOT/"skills").items()}
    for name in ("logo-light.png", "logo-dark.png"):
        payload[f"assets/{name}"] = (ROOT / "assets" / name).read_bytes()
    report = []
    for platform in ("portable","claude","openai","codex"):
        package = payload | manifests(SLUG,TITLE,DESCRIPTION,VERSION,platform,AUTHOR,True)
        if platform == "codex":
            location, marketplace_data = marketplace(SLUG, platform, AUTHOR)
            package = {location:marketplace_data} | {f"plugins/{SLUG}/{key}":value for key,value in package.items()}
        path = out / f"{PREFIX}-{platform.upper()}.zip"
        archive(path,package)
        result = validate_plugin(unpack(path))
        digest = sha(path.read_bytes())
        evidence_file = ROOT / "tests/codex-install.json"
        native = platform == "codex" and evidence_file.exists() and read_json(evidence_file.read_bytes()).get("sha256") == digest
        status = "INSTALACAO_E_DESCOBERTA_TESTADAS" if native else "VALIDACAO_ESTATICA"
        report.append({"filename":path.name,"purpose":"Distribuição da candidata","version":VERSION,
                       "platform":platform,"type":"plugin","size_bytes":path.stat().st_size,
                       "sha256":digest,"status":status,"limitations":"Consultar a matriz de compatibilidade.",**result})
    source = out / f"{PREFIX}-SOURCE.zip"
    archive(source,{f"uapa/{key}":value for key,value in files_under(ROOT).items()})
    unpack(source)
    report.append({"filename":source.name,"purpose":"Reconstrução, documentação e evidências","version":VERSION,
                   "platform":"multi","type":"source","size_bytes":source.stat().st_size,
                   "sha256":sha(source.read_bytes()),"status":"INTEGRIDADE_ZIP_VALIDADA","limitations":"Python 3.10+ para a CLI."})
    (out / "Manifesto-UAPA.json").write_bytes(json_bytes(report))
    return report


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    print(json_bytes(build(parser.parse_args().out)).decode())
