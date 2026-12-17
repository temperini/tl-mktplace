# Instalar o Mestre Gerador de Prompts

Instruções públicas da Tech Lemonade para o assistente. O pedido do usuário é instalar somente o Mestre Gerador de Prompts v0.3a (versão técnica 0.3.0-alpha.1). O plugin contém instruções e não exige chave de API, MCP ou scripts de instalação.

## Primeiro, identifique o ambiente

Identifique a plataforma e se você tem acesso ao computador e à conta em que o usuário quer usar o plugin. Se não conseguir determinar, pergunte. Não confunda um terminal remoto ou em nuvem com o computador do usuário. Respeite políticas e solicitações de aprovação; nunca peça senhas, tokens ou chaves na conversa. Não execute scripts baixados, não altere projetos ou permissões e não instale outros plugins.

## Codex local

Faça as etapas diretamente quando tiver acesso local autorizado; não peça ao usuário para executar comandos que você possa executar. Se estiver em nuvem ou sem acesso ao computador solicitado, explique a limitação e ofereça as instruções de importação abaixo.

1. Verifique `codex --version`, `codex plugin --help` e `codex plugin marketplace list --json`. Não instale dependências. Consulte `codex plugin list --available --json` e procure `mestre-gerador-de-prompts`. Se já estiver instalado, informe o estado e não instale outra cópia nem habilite uma cópia desabilitada.
2. Se existir um marketplace chamado `lemonade-public`, verifique sua origem. Se não puder confirmar que é o catálogo público do Mestre desta instalação, pare e peça orientação; não substitua nem remova a fonte. Se for a origem confirmada, use-a e passe à etapa 5.
3. Baixe `https://tl-mktplace.vercel.app/downloads/mestre-gerador-de-prompts-kit.zip` em uma pasta temporária. Confira SHA-256 **9c191377acff0327aa16e8002eb0680b3b1ab1f18488ef36bf3c178e2aa9e3cd**. Se não coincidir, pare e não extraia nem instale. Essa verificação detecta corrupção ou divergência do pacote esperado, mas não substitui a confiança na origem.
4. Extraia o kit para uma pasta persistente do perfil do usuário, por exemplo `~/.codex/lemonade-labs-public/0.3.0-alpha.1/`. Não sobrescreva arquivos existentes: se o destino já existir e não for possível verificar sua origem e integridade, pare e peça orientação. Verifique que a pasta extraída `Lemonade-Labs-Public` contém `.agents/plugins/marketplace.json`. Registre essa pasta com `codex plugin marketplace add <caminho-absoluto-da-pasta-Lemonade-Labs-Public>`. Mantenha-a após a instalação, pois é a origem do catálogo local.
5. Consulte `codex plugin list --marketplace lemonade-public --available --json`. Instale apenas se o ID `mestre-gerador-de-prompts@lemonade-public` estiver disponível e a política permitir: `codex plugin add mestre-gerador-de-prompts@lemonade-public --json`.
6. Confira `codex plugin list --marketplace lemonade-public --json` e informe se está instalado e habilitado. Oriente iniciar uma nova conversa e selecionar o plugin. Em caso de falha, diga qual etapa falhou; não declare sucesso sem confirmação. A versão instalada deste kit não recebe atualizações automáticas.

## Claude Code local

Se o ambiente for Claude Code local e o comando `claude` já existir, siga as mesmas verificações de origem, integridade e destino acima. Verifique os comandos disponíveis com `claude plugin --help` e `claude plugin marketplace --help`. Com o catálogo extraído, use os comandos suportados pelo seu cliente para adicionar a pasta `Lemonade-Labs-Public` e instalar somente `mestre-gerador-de-prompts@lemonade-public`. Confira o resultado com `claude plugin list`. Não afirme que isso instalou o plugin na conta Claude ou no Cowork sem confirmar. Se os comandos não estiverem disponíveis, use a alternativa abaixo.

## ChatGPT Work, ChatGPT e Claude Cowork/Chat

Use uma ferramenta oficial de instalação na conta, se estiver disponível e permitir verificar o resultado. Não instale no terminal de uma sessão isolada e apresente isso como instalação na conta. Se não houver ferramenta disponível, faça o máximo que puder e oriente o usuário na importação, sem alegar sucesso antes da confirmação:

- ChatGPT: baixe https://tl-mktplace.vercel.app/downloads/mestre-gerador-de-prompts-0.3.0-alpha.1.zip ; em https://chatgpt.com/plugins procure **Adicionar arquivo ZIP** e envie o arquivo sem extrair. A opção depende da conta e das permissões do workspace.
- Claude: baixe https://tl-mktplace.vercel.app/downloads/mestre-gerador-de-prompts-0.3.0-alpha.1-claude.zip ; abra https://claude.ai/customize e, em **Plugins**, use a opção de upload. A disponibilidade depende da conta e das políticas.

Após a confirmação, peça para iniciar uma conversa ou tarefa e selecionar o Mestre. A cópia importada por ZIP não recebe atualizações automáticas do catálogo.

## Teste de uso

Peça: “Ajude-me a criar um prompt para transformar notas de reunião em uma pauta de 30 minutos, com objetivo, tópicos e decisões esperadas.”
