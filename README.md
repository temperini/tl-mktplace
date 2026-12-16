# Lemonade Labs | catálogo público

Site estático da Tech Lemonade. Primeiro recurso: Mestre Gerador de Prompts v0.3a (versão dos pacotes: 0.3.0-alpha.1). Não há login, formulários, scripts de terceiros, cookies de analytics ou conectores. Os pacotes de instalação contêm instruções legíveis do gerador.

## Publicar

1. Use um repositório dedicado no GitHub com somente os arquivos desta pasta. Mantenha o marketplace interno privado.
2. No Vercel, importe o repositório como novo projeto. Use a raiz do repositório, preset Other, sem comandos de instalação ou build e sem diretório de saída personalizado.
3. Antes de divulgar, abra o endereço de produção em janela anônima e teste os três downloads. Use o arquivo downloads/SHA256SUMS.txt para conferir os hashes.
4. Se quiser, conecte labs.techlemonade.org ao projeto depois de confirmar a configuração DNS. Não é obrigatório para lançar.

## Manter

Use nomes de arquivo com versão, não sobrescreva versões publicadas e atualize o catálogo para apontar aos novos ZIPs. Ao adicionar outro recurso, inclua compatibilidade, passos de instalação, exemplo de uso e documentação. GitHub Releases é uma opção para arquivar distribuições futuras de forma rastreável; o catálogo mantém o link público para instalação. Publicação nos diretórios de OpenAI e Anthropic é um canal separado, sujeito à disponibilidade e revisão de cada plataforma.
