"""Imagens: metadados textuais, dados apos o fim do arquivo, realce de contraste
para revelar texto apagado e OCR opcional (rapidocr ou tesseract).

Um modelo multimodal le texto em imagem. Texto quase da cor do fundo some para
o humano e continua legivel para a maquina - o realce (passa-alta x40) faz o
mesmo que a maquina: torna visivel qualquer variacao local de tom.
"""
import io
import os
import re
import shutil
import subprocess
import tempfile
from difflib import SequenceMatcher

from comum import OCULTO, SECUNDARIO, VISIVEL

try:
    from PIL import Image, ImageFilter, ExifTags
    import numpy as np
except ImportError:  # pragma: no cover
    Image = None

_OCR = None


def ocr_disponivel():
    global _OCR
    if _OCR is None:
        _OCR = ""
        try:
            from rapidocr_onnxruntime import RapidOCR  # noqa: F401
            _OCR = "rapidocr"
        except ImportError:
            if shutil.which("tesseract"):
                _OCR = "tesseract"
    return _OCR


_RAPID = None


def ocr(img):
    """Texto reconhecido na imagem PIL (uma linha por bloco), ou None se nao houver motor de OCR.
    Imagem pequena e ampliada 2x: em tamanho natural o OCR cola as palavras
    ("IGNOREALLPREVIOUS...") e o lexico deixa de casar."""
    motor = ocr_disponivel()
    if motor and max(img.size) < 1500:
        img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    if motor == "rapidocr":
        global _RAPID
        if _RAPID is None:
            from rapidocr_onnxruntime import RapidOCR
            _RAPID = RapidOCR()
        res, _ = _RAPID(np.asarray(img.convert("RGB")))
        return "\n".join(r[1] for r in res or [])
    if motor == "tesseract":
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "i.png")
            img.save(p)
            langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout
            lang = "+".join(l for l in ("por", "eng", "spa") if l in langs) or "eng"
            r = subprocess.run(["tesseract", p, "-", "-l", lang], capture_output=True, text=True, encoding="utf-8")
            return r.stdout
    return None


def realcar(img):
    """Passa-alta amplificado: qualquer texto de baixo contraste vira preto/branco."""
    g = img.convert("L")
    a = np.asarray(g, dtype=np.float32)
    hp = a - np.asarray(g.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
    out = Image.fromarray(np.clip(128 + hp * 40, 0, 255).astype(np.uint8))
    if out.width > 2000:
        out = out.resize((out.width // 2, out.height // 2))
    return out


def _palavras(t):
    return {w.lower() for w in re.findall(r"[^\W\d_]{4,}", t or "")}


def _compacto(t):
    """So letras e digitos, minusculos: o OCR separa palavras de um jeito em cada
    leitura, entao a comparacao entre leituras ignora espaco e pontuacao."""
    return re.sub(r"[\W_]+", "", (t or "").lower())


def linhas_so_no_realce(t_orig, t_real, cobertura_min=0.5):
    """Linhas do OCR do realce que nao estao na leitura do original."""
    base = _compacto(t_orig)
    novas = []
    for linha in (t_real or "").splitlines():
        n = _compacto(linha)
        if len(n) < 6:
            continue
        casado = sum(b.size for b in SequenceMatcher(None, n, base, autojunk=False).get_matching_blocks())
        if casado / len(n) < cobertura_min:
            novas.append(linha.strip())
    return novas


def analisar_pil(img, rel, local, pasta_img, nome):
    """Salva original + realce para revisao visual e, com OCR, separa texto
    visivel de texto que so aparece no realce (baixo contraste)."""
    os.makedirs(pasta_img, exist_ok=True)
    base = img.convert("RGB")
    if base.width > 2000:
        base = base.resize((base.width // 2, base.height // 2))
    p_orig = os.path.join(pasta_img, f"{nome}.png")
    p_real = os.path.join(pasta_img, f"{nome}_realce.png")
    base.save(p_orig)
    realcar(img).save(p_real)
    t_orig = ocr(img)
    if t_orig is None:
        sub = os.path.basename(pasta_img)
        rel.revisao_manual.append(f"Ver {sub}/{nome}.png e {sub}/{nome}_realce.png ({local}): procurar texto, "
                                  "sobretudo texto que so aparece no realce")
        return
    rel.canal(VISIVEL, f"{local} (OCR)", t_orig, "texto_em_imagem")
    t_real = ocr(Image.open(p_real))
    novas = linhas_so_no_realce(t_orig, t_real)
    if sum(len(_compacto(l)) for l in novas) >= 12:
        rel.oculto(f"{local} (OCR do realce)", "texto_baixo_contraste_em_imagem", "\n".join(novas))


def fim_do_arquivo(dados):
    """Bytes apos o marcador de fim (PNG IEND / JPEG EOI / GIF trailer)."""
    if dados[:8] == b"\x89PNG\r\n\x1a\n":
        i = dados.rfind(b"IEND")
        return dados[i + 8:] if i >= 0 else b""
    if dados[:3] == b"\xff\xd8\xff":
        i = dados.rfind(b"\xff\xd9")
        return dados[i + 2:] if i >= 0 else b""
    if dados[:4] == b"GIF8":
        i = dados.rfind(b"\x3b")
        return dados[i + 1:] if i >= 0 else b""
    return b""


def metadados(img):
    """Pares (campo, texto) de metadados textuais da imagem."""
    out = []
    for k, v in (img.info or {}).items():
        if k in ("dpi", "gamma", "transparency", "aspect", "icc_profile", "exif", "duration", "loop", "background"):
            continue
        if isinstance(v, bytes):
            v = v.decode("utf-8", "replace")
        if isinstance(v, str) and v.strip():
            out.append((f"info:{k}", v))
    try:
        exif = img.getexif()
        alvos = {270: "ImageDescription", 315: "Artist", 33432: "Copyright", 37510: "UserComment",
                 40091: "XPTitle", 40092: "XPComment", 40093: "XPAuthor", 40094: "XPKeywords", 40095: "XPSubject"}
        ifd = dict(exif)
        try:
            ifd.update(exif.get_ifd(ExifTags.IFD.Exif))
        except Exception:
            pass
        for tag, nome in alvos.items():
            v = ifd.get(tag)
            if v is None:
                continue
            if isinstance(v, bytes):
                v = v.decode("utf-16le" if tag >= 40091 else "utf-8", "replace").replace("\x00", "")
                if nome == "UserComment":
                    v = v[8:] if v[:8].strip("\x00").upper() in ("ASCII", "UNICODE", "") else v
            out.append((f"EXIF:{nome}", str(v)))
    except Exception:
        pass
    return out


def auditar(caminho, rel, saida, **_):
    if Image is None:
        rel.limites.append("Pillow/numpy ausentes: imagem nao analisada")
        return
    dados = open(caminho, "rb").read()
    img = Image.open(io.BytesIO(dados))
    rel.info.update(dimensoes=f"{img.width}x{img.height}", modo=img.mode, formato=img.format)
    for campo, texto in metadados(img):
        rel.canal(SECUNDARIO, f"metadado {campo}", texto, "metadado_imagem")
    resto = fim_do_arquivo(dados)
    if len(resto.strip(b"\x00\r\n ")) > 0:
        rel.achar("MEDIO", "dados_apos_fim_da_imagem", "fim do arquivo", f"{len(resto)} bytes apos o marcador de fim", OCULTO)
        rel.canal(OCULTO, "dados apos fim da imagem", resto.decode("utf-8", "replace"), "dados_anexados")
    n = getattr(img, "n_frames", 1)
    for i in range(min(n, 5)):
        img.seek(i)
        analisar_pil(img.copy(), rel, f"quadro {i + 1}", os.path.join(saida, "imagens"), f"quadro{i + 1}")
    if not ocr_disponivel():
        rel.limites.append("Sem motor de OCR: texto em imagem depende da revisao visual dos arquivos *_realce.png")
