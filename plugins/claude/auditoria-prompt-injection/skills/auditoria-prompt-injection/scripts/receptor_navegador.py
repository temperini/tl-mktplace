"""Receptor local para a fase 1 (obtencao segura) quando o servidor bloqueia
download por script. O navegador baixa como acesso normal e envia os bytes
por formulario multipart para este receptor, que grava na pasta indicada.

Uso: python -I receptor_navegador.py PASTA_VAZIA [--porta 8767] [--segundos 300]
Escuta so em 127.0.0.1 e encerra sozinho. O trecho de JavaScript que envia
o arquivo esta em references/obtencao.md.
"""
import argparse
import email
import os
import re
import threading
from email import policy
from http.server import BaseHTTPRequestHandler, HTTPServer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--porta", type=int, default=8767)
    ap.add_argument("--segundos", type=int, default=300)
    a = ap.parse_args()
    os.makedirs(a.pasta, exist_ok=True)

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            corpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            msg = email.message_from_bytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + corpo,
                                           policy=policy.HTTP)
            salvos = []
            for parte in msg.iter_parts():
                nome = parte.get_filename() or parte.get_param("name", header="content-disposition") or "arquivo"
                nome = re.sub(r"[^\w.-]", "_", os.path.basename(nome))[:120]
                dados = parte.get_payload(decode=True)
                if dados:
                    with open(os.path.join(a.pasta, nome), "wb") as f:
                        f.write(dados)
                    salvos.append(f"{nome} ({len(dados)} bytes)")
            print("salvos:", salvos, flush=True)
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(("RECEBIDO: " + ", ".join(salvos)).encode())

        def log_message(self, *args):
            pass

    srv = HTTPServer(("127.0.0.1", a.porta), H)
    threading.Timer(a.segundos, srv.shutdown).start()
    print(f"Receptor em http://127.0.0.1:{a.porta}/ gravando em {a.pasta} (encerra em {a.segundos}s)", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
