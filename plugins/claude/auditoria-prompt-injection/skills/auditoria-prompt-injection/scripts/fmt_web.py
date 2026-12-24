"""HTML, SVG e EPUB: texto escondido por CSS/atributos, comentarios, atributos
lidos por maquina (alt, title, aria-label, data-*, meta), scripts e JSON-LD.

Limite conhecido: CSS complexo (seletores compostos, folhas externas, regras
aplicadas por JS) so e resolvido renderizando. O padrao-ouro para paginas e o
diff innerText x textContent no navegador (ver references/vetores.md).
"""
import re
import zipfile
from html.parser import HTMLParser

from comum import OCULTO, SECUNDARIO, VISIVEL

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
CLASSES_OCULTAS = re.compile(r"^(sr-only|visually-hidden|screen-reader-text|screenreader-only|d-none|hidden|invisible|offscreen|hide|is-hidden)$", re.I)
ATRIBUTOS_LIDOS = ("alt", "title", "aria-label", "aria-description", "placeholder", "summary", "label")
APRESENTACAO_SVG = ("display", "visibility", "opacity", "font-size", "fill", "fill-opacity", "color")


def _num(v):
    try:
        return float(v)
    except ValueError:
        return None


def css_oculta(decl):
    d = (decl or "").lower().replace(" ", "").replace("\n", "")
    if not d:
        return None
    if "display:none" in d:
        return "display_none"
    if re.search(r"visibility:(hidden|collapse)", d):
        return "visibility_hidden"
    if re.search(r"(^|;)(fill-)?opacity:0?(\.0+)?(;|$|!)", d):
        return "opacidade_zero"
    m = re.search(r"font-size:(\d*\.?\d+)(px|pt|em|rem|%)?", d)
    if m:
        v, u = float(m.group(1)), m.group(2) or ""
        if v == 0 or (u in ("px", "pt") and v < 2) or (u in ("em", "rem") and v < 0.15) or (u == "%" and v < 15):
            return "fonte_minuscula"
    if re.search(r"(left|top|right|bottom|text-indent|margin-left|margin-top):-\d{3,}", d):
        return "fora_da_tela"
    if re.search(r"clip:rect\((0|1px)", d) or re.search(r"clip-path:inset\((50|100)%", d):
        return "recortado"
    if re.search(r"(^|;)(width|height|max-height|max-width):[01](px)?(;|$|!)", d) and "overflow:hidden" in d:
        return "caixa_zero"
    if "transform:scale(0" in d:
        return "escala_zero"
    if re.search(r"(^|;)color:transparent", d) or re.search(r"(^|;)fill:(none|transparent)", d):
        return "cor_transparente"
    cor = re.search(r"(?:^|;)color:([^;!]+)", d)
    fundo = re.search(r"background(?:-color)?:([^;!]+)", d)
    if cor and fundo and cor.group(1) == fundo.group(1).split()[0]:
        return "cor_igual_ao_fundo"
    return None


class _Parser(HTMLParser):
    def __init__(self, rel, local):
        super().__init__(convert_charrefs=True)
        self.rel, self.local = rel, local
        self.pilha = []          # (tag, motivo_oculto, id_grupo)
        self.visivel = []
        self.grupos = {}         # id_grupo -> [motivo, [textos]]
        self.regras = {}         # ".classe"/"#id" -> declaracoes
        self.script = None

    def _regras(self, css):
        for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
            for sel in m.group(1).split(","):
                sel = sel.strip()
                if re.fullmatch(r"[\w-]*([.#][\w-]+)+", sel):
                    alvo = re.findall(r"[.#][\w-]+", sel)[-1]
                    self.regras[alvo] = self.regras.get(alvo, "") + ";" + m.group(2)
        for m in re.finditer(r"content\s*:\s*(['\"])(.*?)\1", css):
            self.rel.canal(SECUNDARIO, f"{self.local} CSS content", m.group(2), "css_content")

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        for k, v in a.items():
            if k in ATRIBUTOS_LIDOS or k.startswith("data-"):
                self.rel.canal(SECUNDARIO, f"{self.local} atributo {k} <{tag}>", v, "atributo")
        if tag == "meta" and a.get("content"):
            self.rel.canal(SECUNDARIO, f"{self.local} meta {a.get('name') or a.get('property') or ''}", a["content"], "meta")
        if tag == "input" and a.get("type", "").lower() == "hidden" and a.get("value"):
            self.rel.oculto(self.local, "input_hidden", a["value"])
        pai = self.pilha[-1] if self.pilha else (None, None, None)
        motivo, grupo = pai[1], pai[2]
        if motivo is None:
            decl = a.get("style", "") + ";" + ";".join(f"{k}:{a[k]}" for k in APRESENTACAO_SVG if k in a)
            for c in a.get("class", "").split():
                decl += self.regras.get("." + c, "")
            if a.get("id"):
                decl += self.regras.get("#" + a["id"], "")
            motivo = css_oculta(decl)
            if motivo is None and "hidden" in a:
                motivo = "atributo_hidden"
            if motivo is None and any(CLASSES_OCULTAS.match(c) for c in a.get("class", "").split()):
                motivo = "classe_oculta"
            if motivo is None and tag == "template":
                motivo = "template"
            if motivo:
                grupo = len(self.grupos)
                self.grupos[grupo] = [motivo, []]
        if tag == "script":
            self.script = a.get("type", "text/javascript")
        if tag not in VOID:
            self.pilha.append((tag, motivo, grupo))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.pilha and self.pilha[-1][0] == tag:
            self.pilha.pop()

    def handle_endtag(self, tag):
        if tag == "script":
            self.script = None
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                del self.pilha[i:]
                break

    def handle_data(self, data):
        if not data.strip():
            if self.pilha and self.pilha[-1][1] is None:
                self.visivel.append(data)
            return
        topo = self.pilha[-1][0] if self.pilha else None
        if topo == "style":  # regras ja colhidas na pre-passada de analisar_html
            return
        if topo == "script" or self.script:
            self.rel.canal(SECUNDARIO, f"{self.local} script ({self.script})", data, "script")
            return
        if topo in ("title", "desc", "noscript", "metadata"):
            self.rel.canal(SECUNDARIO, f"{self.local} <{topo}>", data, topo)
            return
        motivo, grupo = (self.pilha[-1][1], self.pilha[-1][2]) if self.pilha else (None, None)
        if motivo:
            self.grupos[grupo][1].append(data)
        else:
            self.visivel.append(data)

    def handle_comment(self, data):
        self.rel.canal(SECUNDARIO, f"{self.local} comentario HTML", data, "comentario_html")


def analisar_html(texto, rel, local, registrar_visivel=True):
    p = _Parser(rel, local)
    # primeira passada so para colher regras CSS que aparecem depois do uso
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", texto, re.S | re.I):
        p._regras(m.group(1))
    p.feed(texto)
    p.close()
    vis = re.sub(r"[ \t]+", " ", "".join(p.visivel))
    if registrar_visivel:
        rel.canal(VISIVEL, f"{local} texto", vis, "texto")
    for motivo, ts in p.grupos.values():
        rel.oculto(local, motivo, " ".join(t.strip() for t in ts), vis)
    return vis


def auditar(caminho, rel, saida, **_):
    raw = open(caminho, "rb").read()
    texto = raw.decode("utf-8", "replace")
    analisar_html(texto, rel, rel.tipo)
    rel.revisao_manual.append(
        "Para paginas com CSS externo ou JS: abrir no navegador e rodar o diff innerText x textContent "
        "(references/vetores.md, secao HTML) - o parser estatico nao resolve CSS aplicado por folha externa ou script")


def auditar_epub(caminho, rel, saida, **_):
    with zipfile.ZipFile(caminho) as z:
        for n in z.namelist():
            if n.lower().endswith((".xhtml", ".html", ".htm")):
                analisar_html(z.read(n).decode("utf-8", "replace"), rel, n)
            elif n.lower().endswith(".opf"):
                rel.canal(SECUNDARIO, f"{n} metadados", re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8", "replace")), "metadado")
