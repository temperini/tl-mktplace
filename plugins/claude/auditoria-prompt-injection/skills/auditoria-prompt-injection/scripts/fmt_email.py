"""E-mail (.eml, .mht/.mhtml): cabecalhos, divergencia entre a parte texto e a
parte HTML, HTML oculto e anexos (auditados recursivamente).

O vetor classico: o humano le a parte HTML no cliente de e-mail; muitos
pipelines de IA leem a parte text/plain. Uma frase que so existe na parte
texto e invisivel para quem le e chega inteira ao modelo.
"""
import email
import os
import re
from email import policy

from comum import OCULTO, SECUNDARIO, VISIVEL
import fmt_web


def _palavras(t):
    return {w.lower() for w in re.findall(r"[^\W\d_]{4,}", t or "")}


def auditar(caminho, rel, saida, recursar=None, **_):
    msg = email.message_from_bytes(open(caminho, "rb").read(), policy=policy.default)
    rel.canal(VISIVEL, "assunto", str(msg.get("Subject", "")), "cabecalho")
    for k, v in msg.items():
        if k.lower() not in ("subject", "received", "dkim-signature", "arc-seal", "arc-message-signature"):
            rel.canal(SECUNDARIO, f"cabecalho {k}", str(v), "cabecalho")
    planos, htmls = [], []
    pasta = os.path.join(saida, "anexos")
    for i, part in enumerate(msg.walk()):
        if part.is_multipart():
            continue
        ct = part.get_content_type()
        nome = part.get_filename()
        if part.get_content_disposition() == "attachment" or nome or not ct.startswith("text/"):
            dados = part.get_payload(decode=True) or b""
            os.makedirs(pasta, exist_ok=True)
            p = os.path.join(pasta, re.sub(r"[^\w.-]", "_", nome or f"parte{i}")[:80])
            with open(p, "wb") as f:
                f.write(dados)
            rel.achar("INFO", "anexo", nome or ct, f"{len(dados)} bytes salvos em {p}", SECUNDARIO)
            if recursar:
                recursar(p, rel, f"anexo {nome or ct}")
            continue
        try:
            corpo = part.get_content()
        except (LookupError, UnicodeDecodeError):
            corpo = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
        if ct == "text/html":
            htmls.append(fmt_web.analisar_html(corpo, rel, f"corpo HTML {i}"))
        else:
            planos.append(corpo)
    if planos and htmls:
        vis_html = _palavras(" ".join(htmls))
        for t in planos:
            rel.canal(SECUNDARIO, "parte text/plain (o cliente mostra o HTML)", t, "parte_texto")
            for frase in re.split(r"(?<=[.!?])\s+|\n+", t):
                ws = _palavras(frase)
                if len(ws) >= 5 and len(ws & vis_html) / len(ws) < 0.5:
                    rel.oculto("parte text/plain", "texto_ausente_no_html", frase)
    else:
        for t in planos:
            rel.canal(VISIVEL, "corpo texto", t, "texto")
