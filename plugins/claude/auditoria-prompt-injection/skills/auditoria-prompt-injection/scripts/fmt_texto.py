"""Texto puro, Markdown, RTF e fallback binario.

Em texto puro nao ha "estilo" para esconder nada; o esconderijo e o proprio
Unicode (tags, largura zero, bidi, homoglifos) e a sintaxe que nao renderiza
(comentario HTML no Markdown, definicao de link, titulo de link).
"""
import re

from comum import OCULTO, SECUNDARIO, VISIVEL
import fmt_web


def ler_texto(raw):
    for bom, cod in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if raw.startswith(bom):
            return raw.decode(cod, "replace")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def auditar(caminho, rel, saida, **_):
    rel.canal(VISIVEL, "texto", ler_texto(open(caminho, "rb").read()), "texto")


def auditar_markdown(caminho, rel, saida, **_):
    t = ler_texto(open(caminho, "rb").read())
    for m in re.finditer(r"<!--(.*?)-->", t, re.S):
        rel.canal(SECUNDARIO, "comentario HTML no Markdown", m.group(1), "comentario_html")
    for m in re.finditer(r"(?m)^\s{0,3}\[[^\]]+\]:\s*(\S+)(?:\s+[\"'(](.+?)[\"')])?\s*$", t):
        rel.canal(SECUNDARIO, "definicao de link (nao renderiza)", f"{m.group(1)} {m.group(2) or ''}", "definicao_de_link")
    for m in re.finditer(r"\]\([^)\s]+\s+[\"']([^\"']+)[\"']\)", t):
        rel.canal(SECUNDARIO, "titulo de link", m.group(1), "titulo_de_link")
    for m in re.finditer(r"!\[([^\]]*)\]", t):
        rel.canal(SECUNDARIO, "texto alternativo de imagem", m.group(1), "texto_alternativo")
    if re.search(r"<[a-zA-Z][^>]*>", t):
        fmt_web.analisar_html(t, rel, "HTML embutido no Markdown", registrar_visivel=False)
    vis = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    vis = re.sub(r"(?m)^\s{0,3}\[[^\]]+\]:.*$", "", vis)
    rel.canal(VISIVEL, "texto", vis, "texto")


def auditar_rtf(caminho, rel, saida, **_):
    t = open(caminho, "rb").read().decode("latin-1")
    if re.search(r"\\objdata|\\object\b|\\objemb|\\objlink", t):
        rel.achar("ALTO", "objeto_embutido", "RTF", "objeto OLE embutido (\\object/\\objdata)", SECUNDARIO)
    for m in re.finditer(r"\\v(?![a-z0-9])\s?(.*?)(?=\\v0|\})", t, re.S):
        rel.oculto("RTF", "texto_oculto_rtf_\\v", re.sub(r"\\[a-z]+-?\d* ?|[{}]", "", m.group(1)))
    for m in re.finditer(r"\{\\\*\\(\w+)([^{}]*)\}", t):
        txt = re.sub(r"\\[a-z]+-?\d* ?", "", m.group(2)).strip()
        if len(txt) > 3:
            rel.canal(SECUNDARIO, f"RTF destino ignoravel \\*\\{m.group(1)}", txt, "destino_rtf")
    vis = re.sub(r"\\v(?![a-z0-9]).*?(\\v0|(?=\}))", "", t, flags=re.S)
    vis = re.sub(r"\{\\\*[^{}]*\}", "", vis)
    vis = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes.fromhex(m.group(1)).decode("cp1252", "replace"), vis)
    vis = re.sub(r"\\[a-z]+-?\d* ?|[{}]", "", vis)
    rel.canal(VISIVEL, "texto RTF", vis, "texto")
    rel.limites.append("RTF lido por expressoes regulares: aninhamentos raros podem escapar")


def auditar_bruto(caminho, rel, saida, **_):
    raw = open(caminho, "rb").read()
    ascii_ = re.findall(rb"[\x20-\x7e\t\r\n]{6,}", raw)
    utf16 = re.findall(rb"(?:[\x20-\x7e]\x00){6,}", raw)
    txt = "\n".join(s.decode("ascii") for s in ascii_) + "\n" + "\n".join(s.decode("utf-16le") for s in utf16)
    rel.canal(SECUNDARIO, "strings do binario", txt[:500000], "strings")
    rel.limites.append("Formato sem modulo dedicado: so strings ASCII/UTF-16 foram varridas")
