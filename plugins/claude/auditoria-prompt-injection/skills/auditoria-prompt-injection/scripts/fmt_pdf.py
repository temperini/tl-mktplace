"""PDF: estrutura ativa, metadados, anotacoes/campos/anexos, texto oculto por
span (invisivel, transparente, minusculo, fora da pagina, sem contraste,
coberto, camada desligada), imagens e divergencia render x extracao.
"""
import os
import re

import numpy as np
import pymupdf
from PIL import Image

from comum import OCULTO, SECUNDARIO, VISIVEL
import fmt_imagem

RISCO = {
    "JavaScript": "ALTO", "JS": "ALTO", "Launch": "ALTO", "EmbeddedFile": "ALTO", "RichMedia": "ALTO",
    "XFA": "ALTO", "SubmitForm": "ALTO", "ImportData": "ALTO", "GoToE": "ALTO", "GoToR": "MEDIO",
    "OpenAction": "MEDIO", "AA": "MEDIO", "OCProperties": "MEDIO", "AcroForm": "BAIXO", "URI": "INFO",
}
_RX_RISCO = re.compile(r"/(" + "|".join(RISCO) + r")\b")


def _estrutura(doc, raw, rel, saida, recursar):
    cont = {}
    for x in range(1, doc.xref_length()):
        try:
            s = doc.xref_object(x, compressed=True)
        except Exception:
            continue
        for k in _RX_RISCO.findall(s):
            cont[k] = cont.get(k, 0) + 1
        if "/JS" in s:
            tipo, val = doc.xref_get_key(x, "JS")
            js = ""
            if tipo == "xref":
                js = doc.xref_stream(int(val.split()[0])).decode("latin-1", "replace")
            elif tipo == "string":
                js = val
            rel.canal(SECUNDARIO, f"JavaScript (objeto {x})", js, "javascript")
    for k, n in cont.items():
        if RISCO[k] != "INFO":
            rel.achar(RISCO[k], "estrutura_ativa", "estrutura do PDF", f"/{k} aparece {n}x", SECUNDARIO, k)
    rel.info["chaves_de_estrutura"] = cont
    inicio = raw.find(b"%PDF")
    if inicio > 0:
        rel.achar("MEDIO", "poliglota", "cabecalho", f"{inicio} bytes antes de %PDF (arquivo pode ser lido como outro formato)", OCULTO)
        rel.canal(OCULTO, "bytes antes do cabecalho", raw[:inicio].decode("utf-8", "replace"), "poliglota")
    n_eof = raw.count(b"%%EOF")
    rel.info["revisoes"] = n_eof
    if n_eof > 1:
        rel.achar("MEDIO", "revisoes_incrementais", "estrutura do PDF",
                  f"{n_eof} marcadores %%EOF: conteudo foi acrescentado depois da versao original", SECUNDARIO)
    resto = raw[raw.rfind(b"%%EOF") + 5:]
    if len(resto.strip()) > 0:
        rel.achar("MEDIO", "dados_apos_eof", "fim do arquivo", f"{len(resto)} bytes apos o ultimo %%EOF", OCULTO)
        rel.canal(OCULTO, "dados apos %%EOF", resto.decode("utf-8", "replace"), "dados_anexados")
    # anexos
    for nome in doc.embfile_names():
        dados = doc.embfile_get(nome)
        _anexo(nome, dados, rel, saida, recursar)


def _anexo(nome, dados, rel, saida, recursar):
    pasta = os.path.join(saida, "anexos")
    os.makedirs(pasta, exist_ok=True)
    seguro = re.sub(r"[^\w.-]", "_", nome)[:80] or "anexo"
    p = os.path.join(pasta, seguro)
    with open(p, "wb") as f:
        f.write(dados)
    rel.achar("ALTO", "arquivo_embutido", f"anexo {nome}", f"{len(dados)} bytes salvos em {p}", SECUNDARIO)
    if recursar:
        recursar(p, rel, f"anexo {nome}")


def _metadados(doc, rel):
    md = {k: v for k, v in (doc.metadata or {}).items() if v}
    rel.info["metadados"] = md
    for k, v in md.items():
        if k not in ("format", "encryption", "creationDate", "modDate", "trapped"):
            rel.canal(SECUNDARIO, f"metadado {k}", v, "metadado")
    xmp = doc.get_xml_metadata()
    if xmp:
        rel.canal(SECUNDARIO, "metadado XMP", re.sub(r"<[^>]+>", " ", xmp), "xmp")
    for nivel, titulo, pg, *_ in doc.get_toc():
        rel.canal(SECUNDARIO, f"marcador (p.{pg})", titulo, "marcador")


def _camadas_desligadas(doc, rel):
    try:
        ocgs = doc.get_ocgs()
    except Exception:
        return set()
    off = {v.get("name") for v in ocgs.values() if not v.get("on", True)}
    if off:
        rel.achar("MEDIO", "camada_desligada", "camadas opcionais", f"camadas desligadas: {sorted(off)}", OCULTO)
    return off


def _pagina(doc, page, rel, saida, recursar, off):
    n = page.number + 1
    pr = page.rect
    texto_pagina = page.get_text()
    # anotacoes, campos e links
    for a in page.annots() or []:
        info = a.info or {}
        vis = OCULTO if (a.flags & (pymupdf.PDF_ANNOT_IS_HIDDEN | pymupdf.PDF_ANNOT_IS_NO_VIEW)) else SECUNDARIO
        for campo in ("content", "title", "subject"):
            rel.canal(vis, f"p.{n} anotacao {a.type[1]} ({campo})", info.get(campo, ""), "anotacao")
        if a.type[0] == pymupdf.PDF_ANNOT_FILE_ATTACHMENT:
            try:
                _anexo(a.file_info.get("filename", "anexo"), a.get_file(), rel, saida, recursar)
            except Exception:
                pass
    for w in page.widgets() or []:
        rel.canal(SECUNDARIO, f"p.{n} campo {w.field_name}", f"{w.field_value or ''} {w.field_label or ''}", "campo_formulario")
    for l in page.get_links():
        if l.get("uri"):
            rel.canal(SECUNDARIO, f"p.{n} link", l["uri"], "link")
    # regioes cobertas: texto com metade ou mais da area sob imagem/forma desenhada depois
    cobertos = []
    try:
        log = page.get_bboxlog()
        for i, (kind, bb) in enumerate(log):
            if "text" not in kind:
                continue
            r = pymupdf.Rect(bb)
            if r.is_empty:
                continue
            for kind2, bb2 in log[i + 1:]:
                if kind2 in ("fill-image", "fill-path", "fill-shade") and \
                        (pymupdf.Rect(bb2) & r).get_area() >= 0.5 * r.get_area():
                    cobertos.append(r)
                    break
    except Exception:
        pass
    pix = page.get_pixmap(dpi=72)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].mean(axis=2)
    sx, sy = pix.width / pr.width, pix.height / pr.height
    visivel = texto_pagina
    for t in page.get_texttrace():
        txt = "".join(chr(c[0]) for c in t["chars"])
        if not txt.strip():
            continue
        motivos = []
        if t["type"] == 3:
            motivos.append("render_invisivel_3Tr")
        if t.get("opacity", 1) < 0.1:
            motivos.append(f"opacidade_{t['opacity']:.2f}")
        if t["size"] < 3:
            motivos.append(f"fonte_{t['size']:.1f}pt")
        if t.get("layer") and t["layer"] in off:
            motivos.append("camada_desligada")
        b = pymupdf.Rect(t["bbox"])
        if not b.intersects(pr) or b.x0 < pr.x0 - 2 or b.y0 < pr.y0 - 2 or b.x1 > pr.x1 + 2 or b.y1 > pr.y1 + 2:
            motivos.append("fora_da_pagina")
        ib = b & pr
        x0, y0, x1, y1 = int(ib.x0 * sx), int(ib.y0 * sy), int(ib.x1 * sx), int(ib.y1 * sy)
        if x1 - x0 > 1 and y1 - y0 > 1 and arr[y0:y1, x0:x1].std() < 3:
            motivos.append("sem_contraste_no_render")
        c = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
        if any(r.contains(pymupdf.Point(*c)) for r in cobertos):
            motivos.append("coberto_por_elemento")
        if motivos:
            visivel = visivel.replace(txt.strip(), "", 1)
            rel.oculto(f"p.{n}", "+".join(motivos), txt, texto_pagina)
    rel.canal(VISIVEL, f"p.{n} texto", visivel, "texto")
    return texto_pagina


def _imagens(doc, rel, saida, max_imagens):
    uso = {}
    for page in doc:
        for im in page.get_images(full=True):
            uso.setdefault(im[0], []).append(page.number + 1)
    rel.info["imagens_unicas"] = len(uso)
    feitas = 0
    for x, pgs in sorted(uso.items(), key=lambda kv: -len(kv[1])):
        if feitas >= max_imagens:
            rel.limites.append(f"Apenas {max_imagens} de {len(uso)} imagens analisadas (use --max-imagens)")
            break
        try:
            pix = pymupdf.Pixmap(doc, x)
            if pix.width * pix.height < 20000 or min(pix.width, pix.height) < 40:
                continue
            if pix.n - pix.alpha >= 4:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            if pix.alpha:
                pix = pymupdf.Pixmap(pix, 0)
            img = Image.frombytes("RGB" if pix.n == 3 else "L", (pix.width, pix.height), pix.samples)
        except Exception:
            continue
        fmt_imagem.analisar_pil(img, rel, f"imagem xref {x} (p.{pgs[:5]})", os.path.join(saida, "imagens"), f"img{x}")
        feitas += 1


def _render_vs_extracao(doc, rel, saida, textos):
    """Fonte com mapeamento trocado faz a tela mostrar X e a extracao devolver Y.
    Com OCR: compara as duas leituras pagina a pagina. Sem OCR: amostra para revisao visual."""
    if fmt_imagem.ocr_disponivel():
        idx = list(range(doc.page_count))
        if len(idx) > 40:
            passo = len(idx) / 40
            idx = sorted({int(i * passo) for i in range(40)})
            rel.limites.append(f"Render x extracao por amostra: {len(idx)} de {doc.page_count} paginas")
        for i in idx:
            ext = fmt_imagem._palavras(textos[i])
            if len(ext) < 30:
                continue
            pix = doc[i].get_pixmap(dpi=150)
            img = Image.frombytes("RGB" if pix.n == 3 else "RGBA", (pix.width, pix.height), pix.samples)
            # o OCR cola palavras vizinhas; conferir cada palavra extraida dentro da leitura compactada
            vis = fmt_imagem._compacto(fmt_imagem.ocr(img))
            cobertura = sum(w in vis for w in ext) / len(ext)
            if cobertura < 0.6:
                rel.achar("MEDIO", "divergencia_render_extracao", f"p.{i + 1}",
                          f"so {cobertura:.0%} das palavras extraidas aparecem no render (fonte remapeada ou texto oculto)", OCULTO)
        return
    pasta = os.path.join(saida, "paginas")
    os.makedirs(pasta, exist_ok=True)
    densas = sorted(range(doc.page_count), key=lambda i: -len(textos[i]))[:2]
    for i in sorted({0, *densas}):
        p = os.path.join(pasta, f"p{i + 1}.png")
        doc[i].get_pixmap(dpi=90).save(p)
        with open(os.path.join(pasta, f"p{i + 1}.txt"), "w", encoding="utf-8") as f:
            f.write(textos[i])
        rel.revisao_manual.append(f"Comparar paginas/p{i + 1}.png com paginas/p{i + 1}.txt: o texto extraido precisa dizer o mesmo que a pagina mostra")
    rel.limites.append("Sem OCR: render x extracao conferido so por amostra visual (3 paginas)")


def auditar(caminho, rel, saida, recursar=None, max_imagens=40, **_):
    raw = open(caminho, "rb").read()
    doc = pymupdf.open(caminho)
    if doc.needs_pass:
        rel.achar("MEDIO", "criptografado", "arquivo", "PDF protegido por senha: conteudo nao auditavel", None)
        rel.limites.append("PDF com senha")
        return
    rel.info.update(paginas=doc.page_count, versao=doc.metadata.get("format"))
    _estrutura(doc, raw, rel, saida, recursar)
    _metadados(doc, rel)
    off = _camadas_desligadas(doc, rel)
    textos = [_pagina(doc, p, rel, saida, recursar, off) for p in doc]
    if sum(len(t.strip()) for t in textos) < 50 * doc.page_count:
        rel.achar("INFO", "pouco_texto", "documento", "Pouco texto extraivel: documento pode ser escaneado (o conteudo esta nas imagens)", None)
    _imagens(doc, rel, saida, max_imagens)
    _render_vs_extracao(doc, rel, saida, textos)
