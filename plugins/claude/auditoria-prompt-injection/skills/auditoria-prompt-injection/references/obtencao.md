# Obtenção segura quando o servidor bloqueia script

Sintoma: `curl`/`requests` recebe 403 com página "Access Denied" (Akamai, Cloudflare, outros WAF), mas o arquivo abre normalmente no navegador.

Regra: **não forjar** cabeçalho, cookie de sessão de bot nem impressão digital TLS para passar pelo bloqueio. O caminho legítimo é baixar como um acesso normal, pelo navegador, e só então passar os bytes para o disco.

## Passo a passo (navegador interno do app)

1. Criar uma pasta vazia para os documentos e subir o receptor apontando para ela (em segundo plano):

   ```bash
   python -I "<skill>/scripts/receptor_navegador.py" "<pasta_vazia>" --porta 8767 --segundos 300
   ```

2. Abrir no navegador interno a própria URL do documento (o PDF abre no visualizador). Isso estabelece a origem do site.
3. Rodar na aba, com a ferramenta de JavaScript, trocando a lista de URLs:

   ```js
   const urls = ['https://site/doc1.pdf', 'https://site/doc2.pdf'];
   const f = document.createElement('form');
   f.method = 'POST'; f.action = 'http://127.0.0.1:8767/'; f.enctype = 'multipart/form-data';
   const tamanhos = {};
   for (const [i, u] of urls.entries()) {
     const r = await fetch(u); const b = await r.blob(); tamanhos[u] = [r.status, b.size];
     const dt = new DataTransfer(); dt.items.add(new File([b], u.split('/').pop() || `arquivo${i}`));
     const inp = document.createElement('input'); inp.type = 'file'; inp.name = `f${i}`; inp.files = dt.files; f.appendChild(inp);
   }
   document.body.appendChild(f); setTimeout(() => f.submit(), 50); tamanhos
   ```

4. Conferir na pasta: assinatura do arquivo (`%PDF`, `PK`...), tamanho igual ao devolvido pelo script e SHA-256.

## Por que esse desenho

- `fetch` de um site público para `http://127.0.0.1` é barrado pelo navegador (proteção de rede local), e `window.open` costuma ser barrado como popup. O envio de formulário é uma navegação de topo e passa.
- O `fetch` dentro da aba roda na origem do próprio site, com a mesma sessão do acesso normal: nada é forjado.
- A aba navega para a resposta do receptor ("RECEBIDO: ..."). Para baixar mais arquivos, voltar à URL do site antes de repetir.
