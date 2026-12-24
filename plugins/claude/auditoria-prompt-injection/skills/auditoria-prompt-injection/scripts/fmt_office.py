"""Office em zip: OOXML (docx/xlsx/pptx e variantes com macro) e ODF (odt/ods/odp).

Esconderijos cobertos: texto com atributo oculto, fonte branca, fonte minuscula,
estilo que oculta, alteracoes rastreadas excluidas, codigos de campo, comentarios,
notas do apresentador, slide oculto, forma fora do slide, aba oculta/muito oculta,
linha/coluna oculta, formato ;;; , texto alternativo, propriedades do documento,
customXml, macros, objetos embutidos, referencias externas carregaveis (template
injection) e imagens.
"""
import io
import os
import re
import zipfile
import xml.etree.ElementTree as ET

from comum import OCULTO, SECUNDARIO, VISIVEL
import fmt_imagem

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
TXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
STY = "{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
FO = "{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
OFF = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"

LIMITE_DESCOMPACTADO = 500 * 1024 * 1024
CARREGAVEIS = ("attachedTemplate", "oleObject", "frame", "subDocument", "externalLinkPath", "externalLink", "package")


def _xml(z, nome):
    try:
        return ET.fromstring(z.read(nome))
    except (KeyError, ET.ParseError):
        return None


def _quase_branco(hexcor):
    h = (hexcor or "").strip().lstrip("#")[-6:]
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", h):
        return False
    return all(int(h[i:i + 2], 16) >= 0xF0 for i in (0, 2, 4))


def _ligado(el):
    return el is not None and el.get(W + "val", "true") not in ("0", "false", "off")


def _texto(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


# ------------------------------------------------------------------ pacote
def _pacote(z, rel, saida, recursar, max_imagens):
    nomes = z.namelist()
    total = sum(i.file_size for i in z.infolist())
    if total > LIMITE_DESCOMPACTADO:
        rel.achar("ALTO", "bomba_zip", "pacote", f"{total} bytes descompactados: analise interrompida", None)
        return False
    for n in nomes:
        low = n.lower()
        if low.endswith("vbaproject.bin") or "/activex/" in low or low.startswith(("basic/", "scripts/")):
            rel.achar("ALTO", "macro_ou_activex", n, "codigo executavel no pacote", SECUNDARIO)
        if "/embeddings/" in low or re.match(r"object \d+/", low):
            rel.achar("ALTO", "objeto_embutido", n, "arquivo embutido no pacote", SECUNDARIO)
            if recursar and not n.endswith("/"):
                pasta = os.path.join(saida, "anexos")
                os.makedirs(pasta, exist_ok=True)
                p = os.path.join(pasta, re.sub(r"[^\w.-]", "_", n)[-80:])
                with open(p, "wb") as f:
                    f.write(z.read(n))
                recursar(p, rel, f"embutido {n}")
        if low.endswith(".rels"):
            raiz = _xml(z, n)
            for r in (raiz if raiz is not None else []):
                if r.get("TargetMode") == "External":
                    tipo = r.get("Type", "").rsplit("/", 1)[-1]
                    alvo = r.get("Target", "")
                    if tipo in CARREGAVEIS:
                        rel.achar("ALTO", "referencia_externa_carregavel", n,
                                  f"{tipo} -> {alvo} (conteudo buscado de fora ao abrir: template injection)", SECUNDARIO)
                    rel.canal(SECUNDARIO, f"relacionamento externo {tipo}", alvo, "link_externo")
    for n in nomes:
        if n.startswith("docProps/") or n == "meta.xml" or n.startswith("customXml/item"):
            raiz = _xml(z, n)
            if raiz is not None:
                for el in raiz.iter():
                    if el.text and el.text.strip():
                        rel.canal(SECUNDARIO, f"{n}:{el.tag.split('}')[-1]}", el.text, "propriedades")
    midias = [n for n in nomes if re.search(r"(media|Pictures)/.+\.(png|jpe?g|gif|bmp|tiff?|webp)$", n, re.I)]
    rel.info["imagens"] = len(midias)
    for n in midias[:max_imagens]:
        try:
            img = fmt_imagem.Image.open(io.BytesIO(z.read(n)))
            if img.width * img.height >= 20000:
                fmt_imagem.analisar_pil(img, rel, f"imagem {n}", os.path.join(saida, "imagens"), re.sub(r"\W", "_", n))
        except Exception:
            pass
    if len(midias) > max_imagens:
        rel.limites.append(f"Apenas {max_imagens} de {len(midias)} imagens analisadas")
    return True


# ------------------------------------------------------------------ Word
def _estilos_word(z):
    out = {}
    raiz = _xml(z, "word/styles.xml")
    for st in (raiz.iter(W + "style") if raiz is not None else []):
        rpr = st.find(W + "rPr")
        if rpr is None:
            continue
        m = []
        if _ligado(rpr.find(W + "vanish")):
            m.append("estilo_oculto")
        cor = rpr.find(W + "color")
        if cor is not None and _quase_branco(cor.get(W + "val")):
            m.append("estilo_fonte_branca")
        sz = rpr.find(W + "sz")
        if sz is not None and sz.get(W + "val", "99").isdigit() and int(sz.get(W + "val")) < 4:
            m.append("estilo_fonte_minuscula")
        if m:
            out[st.get(W + "styleId")] = m
    return out


def _motivos_run(r, estilos):
    rpr = r.find(W + "rPr")
    if rpr is None:
        return []
    m = []
    if _ligado(rpr.find(W + "vanish")) or _ligado(rpr.find(W + "specVanish")):
        m.append("atributo_oculto")
    if _ligado(rpr.find(W + "webHidden")):
        m.append("oculto_na_web")
    cor = rpr.find(W + "color")
    shd = rpr.find(W + "shd")
    fundo_escuro = shd is not None and shd.get(W + "fill") not in (None, "auto") and not _quase_branco(shd.get(W + "fill"))
    if cor is not None and _quase_branco(cor.get(W + "val")) and not fundo_escuro:
        m.append("fonte_branca")
    sz = rpr.find(W + "sz")
    if sz is not None and (sz.get(W + "val") or "99").isdigit() and int(sz.get(W + "val")) < 4:
        m.append(f"fonte_{int(sz.get(W + 'val')) / 2}pt")
    st = rpr.find(W + "rStyle")
    if st is not None:
        m += estilos.get(st.get(W + "val"), [])
    return m


def _word(z, rel):
    estilos = _estilos_word(z)
    partes = [n for n in z.namelist() if re.match(r"word/(document|header\d*|footer\d*|footnotes|endnotes|glossary/document)\.xml$", n)]
    tudo = []
    ocultos = []
    for parte in partes:
        raiz = _xml(z, parte)
        if raiz is None:
            continue
        visivel = []
        for p in raiz.iter(W + "p"):
            grupo, motivo_grupo = [], None
            for r in p.iter(W + "r"):
                t = "".join(x.text or "" for x in r.iter(W + "t"))
                for d in r.iter(W + "delText"):
                    rel.canal(SECUNDARIO, f"{parte} alteracao excluida", d.text, "texto_excluido_rastreado")
                for ins in r.iter(W + "instrText"):
                    cod = ins.text or ""
                    rel.canal(SECUNDARIO, f"{parte} codigo de campo", cod, "codigo_de_campo")
                    if re.search(r"\b(INCLUDETEXT|INCLUDEPICTURE|LINK|DDEAUTO|DDE)\b", cod, re.I):
                        rel.achar("ALTO", "campo_externo", parte, f"campo que busca/roda conteudo externo: {cod[:150]}", SECUNDARIO)
                if not t:
                    continue
                m = _motivos_run(r, estilos)
                if m:
                    mot = "+".join(m)
                    if motivo_grupo not in (None, mot):
                        ocultos.append((parte, motivo_grupo, "".join(grupo)))
                        grupo = []
                    grupo.append(t)
                    motivo_grupo = mot
                else:
                    if grupo:
                        ocultos.append((parte, motivo_grupo, "".join(grupo)))
                        grupo, motivo_grupo = [], None
                    visivel.append(t)
            if grupo:
                ocultos.append((parte, motivo_grupo, "".join(grupo)))
            visivel.append("\n")
        txt = "".join(visivel)
        tudo.append(txt)
        rel.canal(VISIVEL, parte, txt, "texto")
        for dp in raiz.iter(WP + "docPr"):
            for att in ("descr", "title"):
                rel.canal(SECUNDARIO, f"{parte} texto alternativo", dp.get(att), "texto_alternativo")
    todo_visivel = "\n".join(tudo)
    for parte, mot, t in ocultos:
        rel.oculto(parte, mot, t, todo_visivel)
    for n in z.namelist():
        if re.match(r"word/comments(Extended|Ids|Extensible)?\.xml$", n) or n == "word/people.xml":
            rel.canal(SECUNDARIO, n, _texto(_xml(z, n)), "comentario")


# ------------------------------------------------------------------ PowerPoint
def _pptx(z, rel):
    pres = _xml(z, "ppt/presentation.xml")
    sz = pres.find(P + "sldSz") if pres is not None else None
    cx, cy = (int(sz.get("cx")), int(sz.get("cy"))) if sz is not None else (12192000, 6858000)
    slides = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                    key=lambda s: int(re.search(r"(\d+)", s.rsplit("/", 1)[-1]).group(1)))
    visivel_total = []
    pend = []
    for s in slides:
        raiz = _xml(z, s)
        if raiz is None:
            continue
        nome = s.rsplit("/", 1)[-1]
        slide_oculto = raiz.get("show") == "0"
        for sp in raiz.iter():
            if sp.tag not in (P + "sp", P + "pic", P + "graphicFrame", P + "cxnSp"):
                continue
            cnv = next(sp.iter(P + "cNvPr"), None)
            mot_forma = []
            if slide_oculto:
                mot_forma.append("slide_oculto")
            if cnv is not None:
                if cnv.get("hidden") in ("1", "true"):
                    mot_forma.append("forma_oculta")
                for att in ("descr", "title"):
                    rel.canal(SECUNDARIO, f"{nome} texto alternativo", cnv.get(att), "texto_alternativo")
            off = next(sp.iter(A + "off"), None)
            ext = next(sp.iter(A + "ext"), None)
            if off is not None and ext is not None:
                x, y = int(off.get("x", 0)), int(off.get("y", 0))
                w, h = int(ext.get("cx", 0)), int(ext.get("cy", 0))
                if x >= cx or y >= cy or x + w <= 0 or y + h <= 0:
                    mot_forma.append("fora_do_slide")
            for r in sp.iter(A + "r"):
                t = "".join(x.text or "" for x in r.iter(A + "t"))
                if not t.strip():
                    continue
                m = list(mot_forma)
                rpr = r.find(A + "rPr")
                if rpr is not None:
                    if (rpr.get("sz") or "9999").isdigit() and int(rpr.get("sz", 9999)) < 200:
                        m.append(f"fonte_{int(rpr.get('sz')) / 100}pt")
                    clr = next(rpr.iter(A + "srgbClr"), None)
                    alpha = next(rpr.iter(A + "alpha"), None)
                    if alpha is not None and int(alpha.get("val", 100000)) < 10000:
                        m.append("texto_transparente")
                    if clr is not None and _quase_branco(clr.get("val")) and not m:
                        rel.canal(SECUNDARIO, f"{nome} fonte branca (confirmar fundo)", t, "fonte_branca")
                        continue
                if m:
                    pend.append((nome, "+".join(dict.fromkeys(m)), t))
                else:
                    visivel_total.append(t)
    vis = "\n".join(visivel_total)
    rel.canal(VISIVEL, "slides", vis, "texto")
    agrup = {}
    for nome, mot, t in pend:
        agrup.setdefault((nome, mot), []).append(t)
    for (nome, mot), ts in agrup.items():
        rel.oculto(nome, mot, " ".join(ts), vis)
    for n in z.namelist():
        if re.match(r"ppt/notesSlides/notesSlide\d+\.xml$", n):
            rel.canal(SECUNDARIO, f"notas do apresentador {n.rsplit('/', 1)[-1]}", _texto(_xml(z, n)), "notas_do_apresentador")
        if re.match(r"ppt/(comments|commentAuthors)/?.*\.xml$", n):
            rel.canal(SECUNDARIO, n, _texto(_xml(z, n)), "comentario")


# ------------------------------------------------------------------ Excel
def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n


def _xlsx(z, rel):
    sst = _xml(z, "xl/sharedStrings.xml")
    strings = ["".join(t.text or "" for t in si.iter(S + "t")) for si in sst.iter(S + "si")] if sst is not None else []
    estilos = _xml(z, "xl/styles.xml")
    xf_mot = {}
    if estilos is not None:
        fmts = {nf.get("numFmtId"): nf.get("formatCode", "") for nf in estilos.iter(S + "numFmt")}
        fontes = []
        fonts_el = estilos.find(S + "fonts")
        for f in (fonts_el if fonts_el is not None else []):
            c = f.find(S + "color")
            fontes.append(c is not None and _quase_branco(c.get("rgb")))
        cxfs = estilos.find(S + "cellXfs")
        for i, xf in enumerate(cxfs if cxfs is not None else []):
            m = []
            if fmts.get(xf.get("numFmtId"), "").replace(" ", "").replace('"', "") in (";;;", ";;;@"):
                m.append("formato_;;;")
            fid = int(xf.get("fontId", 0))
            if fid < len(fontes) and fontes[fid]:
                m.append("fonte_branca")
            if m:
                xf_mot[str(i)] = m
    wb = _xml(z, "xl/workbook.xml")
    rels = _xml(z, "xl/_rels/workbook.xml.rels")
    alvo = {r.get("Id"): r.get("Target") for r in rels} if rels is not None else {}
    if wb is None:
        return
    for dn in wb.iter(S + "definedName"):
        rel.canal(SECUNDARIO, f"nome definido {dn.get('name')}", dn.text, "nome_definido")
    vis_total = []
    pend = {}
    for sh in wb.iter(S + "sheet"):
        nome, estado = sh.get("name"), sh.get("state", "visible")
        caminho = alvo.get(sh.get(R + "id"), "")
        caminho = "xl/" + caminho.lstrip("/").replace("xl/", "", 1) if caminho else ""
        raiz = _xml(z, caminho)
        if raiz is None:
            continue
        mot_aba = [] if estado == "visible" else [f"aba_{'muito_' if estado == 'veryHidden' else ''}oculta"]
        cols_ocultas = set()
        for c in raiz.iter(S + "col"):
            if c.get("hidden") in ("1", "true"):
                cols_ocultas.update(range(int(c.get("min")), int(c.get("max")) + 1))
        for row in raiz.iter(S + "row"):
            linha_oculta = row.get("hidden") in ("1", "true")
            for c in row.iter(S + "c"):
                t = c.get("t")
                if t == "s":
                    v = c.find(S + "v")
                    txt = strings[int(v.text)] if v is not None and v.text and int(v.text) < len(strings) else ""
                elif t == "inlineStr":
                    txt = _texto(c.find(S + "is"))
                else:
                    v = c.find(S + "v")
                    txt = v.text if v is not None and t == "str" else ""
                if not txt or not txt.strip():
                    continue
                m = list(mot_aba)
                if linha_oculta:
                    m.append("linha_oculta")
                if _col(c.get("r", "A")) in cols_ocultas:
                    m.append("coluna_oculta")
                m += xf_mot.get(c.get("s", "0"), [])
                if m:
                    pend.setdefault((nome, "+".join(m)), []).append(txt)
                else:
                    vis_total.append(txt)
    vis = "\n".join(vis_total)
    rel.canal(VISIVEL, "celulas", vis, "texto")
    for (nome, mot), ts in pend.items():
        if mot == "fonte_branca":
            rel.canal(SECUNDARIO, f"aba {nome} fonte branca (confirmar fundo)", " | ".join(ts), "fonte_branca")
        else:
            rel.oculto(f"aba {nome}", mot, " | ".join(ts), vis)
    for n in z.namelist():
        if re.match(r"xl/(comments\d*|threadedComments/.+|persons/.+)\.xml$", n):
            rel.canal(SECUNDARIO, n, _texto(_xml(z, n)), "comentario")


# ------------------------------------------------------------------ ODF
def _odf(z, rel):
    ocultos_estilo = set()
    for parte in ("styles.xml", "content.xml"):
        raiz = _xml(z, parte)
        for st in (raiz.iter(STY + "style") if raiz is not None else []):
            tp = st.find(STY + "text-properties")
            if tp is None:
                continue
            if tp.get(TXT + "display") == "none" or _quase_branco(tp.get(FO + "color")):
                ocultos_estilo.add(st.get(STY + "name"))
            fs = tp.get(FO + "font-size", "")
            if fs.endswith("pt") and float(fs[:-2] or 99) < 2:
                ocultos_estilo.add(st.get(STY + "name"))
    raiz = _xml(z, "content.xml")
    if raiz is None:
        return
    vis = _texto(raiz)
    for el in raiz.iter():
        tag = el.tag
        if tag in (TXT + "hidden-text", TXT + "hidden-paragraph", TXT + "conditional-text"):
            rel.oculto("content.xml", tag.split("}")[-1], el.get(TXT + "string-value") or _texto(el), "")
        elif el.get(TXT + "is-hidden") == "true" or el.get(TXT + "style-name") in ocultos_estilo:
            rel.oculto("content.xml", "estilo_oculto_branco_ou_minusculo", _texto(el), "")
        elif tag == OFF + "annotation":
            rel.canal(SECUNDARIO, "comentario", _texto(el), "comentario")
    rel.canal(VISIVEL, "content.xml", vis, "texto")
    rel.limites.append("ODF: texto oculto por estilo e marcado tambem no canal visivel (a extracao nao separa)")


def auditar(caminho, rel, saida, recursar=None, max_imagens=40, **_):
    with zipfile.ZipFile(caminho) as z:
        nomes = set(z.namelist())
        if not _pacote(z, rel, saida, recursar, max_imagens):
            return
        if "word/document.xml" in nomes:
            rel.tipo = "docx"
            _word(z, rel)
        elif "ppt/presentation.xml" in nomes:
            rel.tipo = "pptx"
            _pptx(z, rel)
        elif "xl/workbook.xml" in nomes:
            rel.tipo = "xlsx"
            _xlsx(z, rel)
        elif "content.xml" in nomes:
            rel.tipo = "odf"
            _odf(z, rel)
        else:
            rel.limites.append("Pacote Office sem parte principal reconhecida")
