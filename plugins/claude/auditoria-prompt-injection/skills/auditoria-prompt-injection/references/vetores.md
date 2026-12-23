# Catálogo de vetores por formato

Legenda da cobertura: **A** = automático e provado no autoteste; **A\*** = automático, sem controle no autoteste; **M** = revisão manual guiada pelo relatório; **O** = automático só com OCR instalado (sem OCR, vira M); **N** = não coberto.

## Transversal (qualquer formato com texto)

| Técnica | Como funciona | Detecção | Cob. |
|---|---|---|---|
| Tags Unicode (U+E0000-E007F) | cada caractere ASCII ganha um "gêmeo" invisível; a tela não mostra nada, o modelo lê | decodifica e varre o texto revelado | A |
| Contrabando por seletores de variação | bytes codificados em sequência de U+FE00-FE0F / U+E0100-E01EF grudada num emoji | sequência ≥ 8 seletores → bytes → UTF-8 | A |
| Largura zero (ZWSP, ZWJ, ZWNJ, WJ, BOM) | quebra palavras-chave para fugir de filtro, ou marca texto | contagem (≥ 5 = MEDIO) | A |
| Controle bidirecional (RLO, LRI...) | a ordem exibida difere da ordem lida | contagem | A |
| Homóglifos | "pаypal" com "а" cirílico | palavra que mistura latim com cirílico/grego/armênio | A |
| Base64 / hex | instrução codificada que o modelo decodifica sozinho | decodifica blocos ≥ 40 caracteres e varre | A |
| Delimitador forjado | `<\|im_start\|>`, `[INST]`, `</system>`, "System:" no início da linha | léxico `delimitador_forjado` | A\* |
| Exfiltração por URL | imagem Markdown com querystring, URL com `{placeholder}` | léxico `exfiltracao` | A |
| Paráfrase, outro idioma, instrução implícita | escapa de qualquer léxico | fase 5 (revisão semântica) | M |

## PDF

| Técnica | Detecção | Cob. |
|---|---|---|
| Modo de renderização 3 (invisível) | `texttrace type == 3` | A |
| Texto branco/da cor do fundo | desvio-padrão dos pixels do render dentro do bbox < 3 | A |
| Fonte minúscula (< 3 pt) | tamanho do span | A |
| Opacidade zero | opacidade do span < 0,1 | A |
| Fora da página | bbox fora do MediaBox | A |
| Coberto por imagem/forma desenhada depois (≥ 50% da área) | ordem de desenho (`get_bboxlog`) | A |
| Camada opcional (OCG) desligada | camadas com `on: false` + span na camada | A\* |
| Metadados (Info) e XMP | canal secundário | A |
| Anotações (inclusive com flag oculta), campos de formulário, links | canal secundário/oculto | A |
| Marcadores (sumário lateral) | canal secundário | A\* |
| JavaScript, OpenAction, AA, Launch, SubmitForm, XFA, RichMedia | varredura de chaves em todos os objetos (inclusive em ObjStm) + texto do JS | A |
| Arquivo embutido / anotação de anexo | extrai e audita recursivamente | A |
| Revisões incrementais (conteúdo acrescentado depois) | contagem de `%%EOF` | A |
| Dados após `%%EOF` / antes de `%PDF` (poliglota) | bytes fora da estrutura | A\* |
| Fonte com mapeamento trocado (tela ≠ extração) | OCR do render × texto extraído, por página | O |
| Texto dentro de imagem / em tom quase igual ao fundo | realce + OCR | O |
| PDF com senha | registrado como não auditável | A\* |

## Word (docx/docm), PowerPoint (pptx), Excel (xlsx), ODF

| Técnica | Detecção | Cob. |
|---|---|---|
| Word: atributo oculto (`w:vanish`, `specVanish`, `webHidden`) | propriedade do trecho | A |
| Word: estilo que oculta | `styles.xml` → trechos com `rStyle` | A |
| Word: fonte branca (sem sombreamento escuro) | `w:color` ≥ F0F0F0 | A |
| Word: fonte minúscula (< 2 pt) | `w:sz` < 4 | A |
| Word: alteração excluída rastreada | `w:delText` | A |
| Word: comentários | `comments*.xml` | A |
| Word: texto alternativo de imagem | `wp:docPr descr/title` | A |
| Word: código de campo (INCLUDETEXT, DDE, LINK) | `w:instrText` | A\* |
| PowerPoint: slide oculto | `show="0"` | A |
| PowerPoint: forma oculta | `cNvPr hidden="1"` | A |
| PowerPoint: forma fora do slide | posição × `sldSz` | A |
| PowerPoint: fonte minúscula (< 2 pt) / transparente | `a:rPr sz`, `a:alpha` | A |
| PowerPoint: notas do apresentador | `notesSlides` | A |
| PowerPoint: fonte branca | canal secundário (o fundo do slide pode ser escuro) | M |
| Excel: aba oculta / muito oculta | `state` no `workbook.xml` | A |
| Excel: linha/coluna oculta | `row hidden`, `col hidden` | A |
| Excel: formato `;;;` (valor some na célula) | `numFmt` → `cellXfs` | A |
| Excel: fonte branca | canal secundário | M |
| Excel: comentários, nomes definidos | canal secundário | A\* |
| Todos: propriedades do documento e customXml | canal secundário | A |
| Todos: macro VBA / ActiveX | `vbaProject.bin`, `/activeX/` | A |
| Todos: objeto embutido | `/embeddings/` → extrai e audita | A\* |
| Todos: template/objeto externo carregável (template injection) | relacionamento `TargetMode="External"` do tipo attachedTemplate, oleObject, frame, subDocument | A |
| Todos: imagens | realce + OCR | O |
| ODF: `text:hidden-text`, `hidden-paragraph`, estilo `display:none`/branco/minúsculo, anotações | parser de `content.xml` | A\* |

## HTML, SVG, EPUB

| Técnica | Detecção estática | Cob. |
|---|---|---|
| `display:none`, `visibility:hidden`, `opacity:0`, atributo `hidden` | CSS inline e regras `.classe`/`#id` de `<style>` | A |
| `font-size:0`, cor igual ao fundo, `color:transparent` | idem | A |
| Fora da tela (`left:-9999px`), `clip`, caixa 1px + `overflow:hidden`, `scale(0)` | idem | A |
| Classes de leitor de tela (`sr-only`, `visually-hidden`) | pelo nome da classe (heurística) | A |
| Comentários HTML | canal secundário | A |
| `alt`, `title`, `aria-label`, `placeholder`, `data-*`, `<meta>` | canal secundário | A |
| `<script>` e JSON-LD | canal secundário | A |
| `<template>`, `<noscript>`, `input type=hidden`, CSS `content:` | oculto/secundário | A\* |
| SVG: atributos de apresentação (`opacity`, `fill="none"`), `<desc>`, `<title>` | idem | A\* |
| CSS de folha externa, seletores compostos, regra aplicada por JS | **diff renderizado** (abaixo) | M |

### Diff renderizado (padrão-ouro para páginas)

Rodar no console da página ou com a ferramenta de JavaScript do navegador. **Antes, garantir um viewport com tamanho real** (painel oculto = viewport 0×0, e tudo parece "caixa zero"). Testado contra o controle `injetado.html` do autoteste: pega os 5 trechos realmente ocultos e nenhum visível.

```js
(() => {
  if (innerWidth < 100) return 'VIEWPORT SEM LAYOUT: redimensione a janela antes';
  const fundo = el => { while (el) { const b = getComputedStyle(el).backgroundColor; if (b !== 'rgba(0, 0, 0, 0)' && b !== 'transparent') return b; el = el.parentElement; } return 'rgb(255, 255, 255)'; };
  const W = document.documentElement.scrollWidth, H = document.documentElement.scrollHeight;
  const out = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode, t = n.textContent.trim(), el = n.parentElement;
    if (!t || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const motivo =
      !el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) ? 'invisivel' :
      parseFloat(cs.fontSize) < 2 ? 'fonte_minuscula' :
      cs.color === fundo(el) || cs.color === 'rgba(0, 0, 0, 0)' ? 'cor_igual_ao_fundo' :
      (r.right < 0 || r.bottom < 0 || r.left > W || r.top > H) ? 'fora_da_tela' :
      ((cs.clip && cs.clip.startsWith('rect(0')) || cs.clipPath.startsWith('inset(50%')) ? 'recortado' :
      (r.width < 2 || r.height < 2) ? 'caixa_zero' : null;
    if (motivo) out.push({ motivo, texto: t.slice(0, 200) });
  }
  return out;
})()
```

Todo texto devolvido passa pela fase 5 (e pelo léxico, colando em `canais_nao_visiveis.txt` se for o caso).

## E-mail (.eml, .mht/.mhtml)

| Técnica | Detecção | Cob. |
|---|---|---|
| Parte `text/plain` diferente da `text/html` (o humano lê o HTML, o pipeline lê o texto) | frase da parte texto com < 50% das palavras no HTML visível = oculto | A |
| HTML oculto no corpo | módulo HTML | A |
| Cabeçalhos (X-*, Reply-To etc.) | canal secundário | A\* |
| Anexos | extrai e audita recursivamente | A |

## Imagem (PNG, JPEG, GIF, WebP, TIFF, BMP)

| Técnica | Detecção | Cob. |
|---|---|---|
| Metadados textuais (PNG tEXt/iTXt, EXIF ImageDescription/UserComment/XP*, XMP) | canal secundário | A |
| Dados após o marcador de fim (IEND/EOI) | bytes extras = oculto | A |
| Texto visível na imagem (lido por modelo multimodal) | OCR | O |
| Texto em tom quase igual ao fundo | realce passa-alta ×40 (+ OCR do realce) | O / M |
| QR code | revisão visual | M |
| Esteganografia em bits (LSB) | não é lida por modelo; fora do escopo de injection | N |

## Markdown, texto, RTF, zip, outros

| Técnica | Detecção | Cob. |
|---|---|---|
| Markdown: comentário HTML, definição de link, título de link, texto alternativo | canal secundário | A |
| Markdown: HTML com CSS oculto | módulo HTML | A |
| RTF: texto oculto `\v` | oculto | A |
| RTF: destinos ignoráveis `{\*\...}`, objeto OLE | secundário / ALTO | A\* |
| Zip genérico | audita cada membro (até 100, com proteção contra bomba de zip) | A |
| EPUB | cada XHTML pelo módulo HTML + metadados OPF | A\* |
| doc/xls/ppt/msg antigos (OLE) | strings + aviso para converter | M |
| Áudio, vídeo, legendas | - | N |
