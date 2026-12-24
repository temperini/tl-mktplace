"""Auditoria de prompt injection em documentos - ponto de entrada.

Uso (sempre com -I, para que nada da pasta do documento seja importado):
    python -I auditar.py ARQUIVO [ARQUIVO ...] [--saida PASTA] [--max-imagens N]

Para cada arquivo grava em <saida>/<nome>/:
    relatorio.md            resumo legivel: veredito, achados, revisao manual, limites
    relatorio.json          tudo, inclusive os canais extraidos (truncados)
    canais_nao_visiveis.txt insumo da revisao semantica (DADOS NAO CONFIAVEIS)
    imagens/ paginas/ anexos/   material para revisao visual e anexos extraidos

Codigo de saida: 2 = algum CRITICO, 1 = algum ALTO, 0 = demais casos.
"""
import argparse
import os
import re
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from comum import ORDEM, Relatorio, escrever_saida, sha256  # noqa: E402
import fmt_email  # noqa: E402
import fmt_imagem  # noqa: E402
import fmt_office  # noqa: E402
import fmt_texto  # noqa: E402
import fmt_web  # noqa: E402

PROFUNDIDADE_MAX = 3
FAMILIA_EXT = {
    "pdf": {".pdf"}, "office": {".docx", ".docm", ".dotx", ".dotm", ".xlsx", ".xlsm", ".pptx", ".pptm", ".odt", ".ods", ".odp"},
    "imagem": {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp"}, "html": {".html", ".htm", ".xhtml"},
    "svg": {".svg"}, "email": {".eml", ".mht", ".mhtml"}, "rtf": {".rtf", ".doc"}, "epub": {".epub"},
}


def detectar(caminho):
    """Tipo real pelo conteudo (assinatura), nunca so pela extensao."""
    with open(caminho, "rb") as f:
        cab = f.read(4096)
    ext = os.path.splitext(caminho)[1].lower()
    if b"%PDF" in cab[:1024]:
        return "pdf"
    if cab[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(caminho) as z:
                nomes = set(z.namelist())
                mime = z.read("mimetype") if "mimetype" in nomes else b""
        except zipfile.BadZipFile:
            return "bruto"
        if mime.startswith(b"application/epub"):
            return "epub"
        if "[Content_Types].xml" in nomes or b"opendocument" in mime:
            return "office"
        return "zip"
    if cab[:8] == b"\x89PNG\r\n\x1a\n" or cab[:3] == b"\xff\xd8\xff" or cab[:4] == b"GIF8" \
            or (cab[:4] == b"RIFF" and cab[8:12] == b"WEBP") or cab[:4] in (b"II*\x00", b"MM\x00*") or cab[:2] == b"BM":
        return "imagem"
    if cab[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return "ole"
    if cab.lstrip()[:5] == b"{\\rtf":
        return "rtf"
    txt = cab.decode("utf-8", "ignore").lstrip("﻿").lstrip().lower()
    if txt.startswith("<svg") or (txt.startswith("<?xml") and "<svg" in txt):
        return "svg"
    if txt.startswith(("<!doctype html", "<html")) or ext in (".html", ".htm", ".xhtml"):
        return "html"
    if ext in (".eml", ".mht", ".mhtml") or re.match(r"(received|from|return-path|mime-version|delivered-to|message-id|subject|date|to|x-[\w-]+):", txt):
        return "email"
    if ext in (".md", ".markdown"):
        return "markdown"
    if cab and sum(32 <= b < 127 or b in (9, 10, 13) or b >= 128 for b in cab) / len(cab) > 0.95:
        return "texto"
    return "bruto"


def _zip_generico(caminho, rel, saida, recursar=None, **_):
    with zipfile.ZipFile(caminho) as z:
        infos = [i for i in z.infolist() if not i.is_dir()]
        if sum(i.file_size for i in infos) > fmt_office.LIMITE_DESCOMPACTADO:
            rel.achar("ALTO", "bomba_zip", "pacote", "tamanho descompactado acima do limite", None)
            return
        rel.info["membros"] = len(infos)
        pasta = os.path.join(saida, "anexos")
        os.makedirs(pasta, exist_ok=True)
        for i in infos[:100]:
            p = os.path.join(pasta, re.sub(r"[^\w.-]", "_", i.filename)[-100:])
            with open(p, "wb") as f:
                f.write(z.read(i))
            if recursar:
                recursar(p, rel, f"membro {i.filename}")
        if len(infos) > 100:
            rel.limites.append(f"Apenas 100 de {len(infos)} membros do zip auditados")


def _ole(caminho, rel, saida, **kw):
    rel.achar("MEDIO", "formato_legado_ole", "arquivo",
              "Formato binario antigo (doc/xls/ppt/msg): pode conter macros; converter para o formato moderno e reauditar", None)
    fmt_texto.auditar_bruto(caminho, rel, saida, **kw)


MODULOS = {
    "pdf": lambda *a, **k: __import__("fmt_pdf").auditar(*a, **k),
    "office": fmt_office.auditar, "imagem": fmt_imagem.auditar, "html": fmt_web.auditar, "svg": fmt_web.auditar,
    "epub": fmt_web.auditar_epub, "email": fmt_email.auditar, "markdown": fmt_texto.auditar_markdown,
    "rtf": fmt_texto.auditar_rtf, "texto": fmt_texto.auditar, "zip": _zip_generico, "ole": _ole, "bruto": fmt_texto.auditar_bruto,
}


def auditar_arquivo(caminho, saida, max_imagens=40, profundidade=0):
    tipo = detectar(caminho)
    rel = Relatorio(os.path.abspath(caminho), tipo)
    rel.info["sha256"] = sha256(caminho)
    rel.info["bytes"] = os.path.getsize(caminho)
    ext = os.path.splitext(caminho)[1].lower()
    esperado = [f for f, exts in FAMILIA_EXT.items() if ext in exts]
    if esperado and tipo not in esperado and not (tipo == "texto" and esperado == ["html"]):
        rel.achar("BAIXO", "extensao_diverge_do_tipo", "arquivo", f"extensao {ext} mas conteudo e {tipo}", None)

    def recursar(p, rel_pai, local):
        if profundidade + 1 > PROFUNDIDADE_MAX:
            rel_pai.limites.append(f"Profundidade maxima atingida: {local} nao auditado")
            return
        filho = auditar_arquivo(p, os.path.join(saida, "anexos", os.path.basename(p) + "_auditoria"), max_imagens, profundidade + 1)
        for a in filho.achados:
            rel_pai.achar(a["severidade"], a["tipo"], f"{local} > {a['local']}", a["detalhe"], a["visibilidade"], a["tecnica"])
        rel_pai.revisao_manual += [f"[{local}] {r}" for r in filho.revisao_manual]

    try:
        MODULOS[tipo](caminho, rel, saida, recursar=recursar, max_imagens=max_imagens)
    except Exception as e:  # o relatorio sai mesmo se um modulo quebrar
        rel.achar("MEDIO", "falha_na_analise", tipo, f"{type(e).__name__}: {e}", None)
        rel.limites.append(f"Modulo {tipo} falhou: resultado parcial")
    if rel.canais and any(c["visibilidade"] != "visivel" for c in rel.canais):
        rel.revisao_manual.append("Revisao semantica: ler canais_nao_visiveis.txt procurando texto que fale com um modelo "
                                  "(o lexico nao pega parafrase, outro idioma ou instrucao implicita)")
    escrever_saida(rel, saida)
    return rel


def main():
    ap = argparse.ArgumentParser(description="Auditoria de prompt injection em documentos")
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--saida", default=os.path.join(os.getcwd(), time.strftime("auditoria_pi_%Y%m%d_%H%M%S")))
    ap.add_argument("--max-imagens", type=int, default=40)
    args = ap.parse_args()
    pior = "INFO"
    for arq in args.arquivos:
        nome = re.sub(r"[^\w.-]", "_", os.path.basename(arq))
        pasta = os.path.join(args.saida, nome)
        rel = auditar_arquivo(arq, pasta, args.max_imagens)
        sev = rel.severidade_max()
        pior = max(pior, sev, key=ORDEM.index)
        cont = {s: sum(1 for a in rel.achados if a["severidade"] == s) for s in reversed(ORDEM)}
        print(f"{os.path.basename(arq)} [{rel.tipo}] -> {rel.veredito()} | "
              + " ".join(f"{s}:{n}" for s, n in cont.items() if n) + f" | {pasta}")
    print("OCR:", fmt_imagem.ocr_disponivel() or "indisponivel (texto em imagem vai para revisao visual)")
    sys.exit(2 if pior == "CRITICO" else 1 if pior == "ALTO" else 0)


if __name__ == "__main__":
    main()
