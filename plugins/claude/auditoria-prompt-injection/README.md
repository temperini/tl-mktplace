# Auditoria de Prompt Injection

Confere se um documento traz instruções escondidas para a IA antes de você usá-lo com ela. Lê PDF, Word, Excel, PowerPoint, HTML, e-mail, imagem, Markdown, texto e ZIP.

## Instalação no Claude Code

```bash
claude plugin install auditoria-prompt-injection --marketplace temperini/lemonade-labs
```

O plugin roda no seu computador e pede Python 3.10 ou mais novo, com três bibliotecas:

```bash
python -m pip install pymupdf pillow numpy
```

A leitura de texto em imagens (OCR) é opcional.

## Como usar

Peça ao Claude: "Audite este PDF e veja se há instruções escondidas para a IA."

Você recebe um relatório com os trechos encontrados, onde estão e a gravidade de cada um. O resultado automático precisa da sua revisão: a ferramenta pode deixar passar algo ou marcar um trecho legítimo.

## Privacidade

A varredura acontece no seu computador e não envia arquivos à Tech Lemonade. O Claude lê os trechos do relatório para ajudar na análise, conforme as regras da sua conta.
