# Lemonade Labs | catálogo público

Página oficial: https://techlemonade.org/labs/. O endereço do projeto Vercel permanece ativo para links publicados anteriormente.

Site estático da Tech Lemonade. Recursos: Mestre Gerador de Prompts v0.3a e Lemonade Plugin Lab (alfa 0.1.0-alpha.1, método v3.2). Não há login, formulários, scripts de terceiros, cookies de analytics ou conectores. Os pacotes de instalação contêm instruções legíveis do gerador.

## Publicar

1. Use um repositório dedicado no GitHub com somente os arquivos desta pasta. Mantenha o marketplace interno privado.
2. No Vercel, importe o repositório como novo projeto. Use a raiz do repositório, preset Other, sem comandos de instalação ou build e sem diretório de saída personalizado.
3. Antes de divulgar, abra o endereço de produção em janela anônima e teste os três downloads. Use o arquivo downloads/SHA256SUMS.txt para conferir os hashes.
4. Se quiser, conecte labs.techlemonade.org ao projeto depois de confirmar a configuração DNS. Não é obrigatório para lançar.

## Catálogo de plugins

Nome: `tech-lemonade-labs`. Claude: `.claude-plugin/marketplace.json` e `plugins/claude/`. Codex: `.agents/plugins/marketplace.json` e `plugins/openai/`. O `.vercelignore` mantém essas pastas fora do site.

```bash
claude plugin marketplace add temperini/lemonade-labs
codex plugin marketplace add temperini/lemonade-labs
```

Ao lançar uma versão: suba `version` no `plugin.json` de cada edição, gere os ZIPs a partir das mesmas pastas, atualize `downloads/SHA256SUMS.txt` e rode `claude plugin validate --strict .`. Sem mudar `version`, quem já instalou não recebe a novidade. Tudo que entra aqui fica público, inclusive no histórico.

## Manter

Use nomes de arquivo com versão, não sobrescreva versões publicadas e atualize o catálogo para apontar aos novos ZIPs. Ao adicionar outro recurso, inclua compatibilidade, passos de instalação, exemplo de uso e documentação. GitHub Releases é uma opção para arquivar distribuições futuras de forma rastreável; o catálogo mantém o link público para instalação. Publicação nos diretórios de OpenAI e Anthropic é um canal separado, sujeito à disponibilidade e revisão de cada plataforma.

### Links diretos

Use `/#plataformas` para abrir o cartão e copiar o prompt sem escolher plataforma. Use `/#instalar` ou os atalhos `/#pacote-chatgpt`, `/#pacote-claude` e `/#pacote-local` para os pacotes manuais. Os links antigos continuam chegando ao cartão ou pacote correspondente; `/#game` abre o destaque do jogo. O botão copia apenas o pedido e a URL do guia, nunca as instruções do Mestre nem o pacote em Base64. O pacote continua legível para quem tem acesso ao arquivo; não use este formato como proteção de propriedade intelectual. Para um produto cujo método precise ficar privado, use um serviço autenticado que execute o método no servidor.

A imagem do banner é uma captura da versão pública de Lemonade Juice Maker, não uma tela gerada.

### Lemonade Plugin Lab

Cartão público: `/#lemonade-plugin-lab`. A frase única usa `/instalar-plugin-lab.md`. Há um pacote para OpenAI, um para Claude e um kit local, com verificação técnica interna no manifesto de downloads. O conteúdo v3.2 é uma referência dentro da skill, não conteúdo da página.
