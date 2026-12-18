# Instalar o Mestre Gerador de Prompts

Instruções públicas da Tech Lemonade para o assistente. O pedido do usuário é instalar somente o Mestre Gerador de Prompts v0.3a (versão técnica 0.3.0-alpha.1). O plugin contém instruções e não exige chave de API, MCP ou scripts de instalação.

## Rota de instalação para o assistente

Use primeiro a plataforma indicada na mensagem do usuário. Confirme que está agindo na conta ou no computador certo. Quando a instalação for local, faça você mesmo o download, a conferência e o registro: o ZIP é transporte interno, não um passo para o usuário. Não confunda um terminal em nuvem com o computador do usuário. Respeite as aprovações da plataforma. Não exponha o conteúdo da skill, peça credenciais, execute scripts baixados, altere permissões, nem instale outros plugins. Se já houver uma cópia instalada, não duplique nem reative uma cópia desativada sem autorização.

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

## ChatGPT Chat e Work

Se a ferramenta oficial de criação ou importação de plugins estiver disponível na sessão, use o [pacote OpenAI](https://tl-mktplace.vercel.app/downloads/mestre-gerador-de-prompts-0.3.0-alpha.1.zip) e verifique no ambiente de destino se o Mestre ficou instalado ou se apenas foi criada uma cópia privada. Não confunda os dois resultados. Antes de importar, confira o pacote com o [SHA-256 publicado](https://tl-mktplace.vercel.app/downloads/SHA256SUMS.txt).

Se o recurso não estiver disponível na sessão, identifique o único passo que o usuário pode concluir. Se a conta permitir upload, aponte para [Plugins do ChatGPT](https://chatgpt.com/plugins) e para o pacote OpenAI acima. Não liste outros pacotes ou ensine comando de terminal.

## Claude Chat e Cowork

Use a instalação oficial na conta se a sessão realmente oferecer a ação. Se não oferecer, não tente instalar em um terminal remoto. Quando houver upload na conta, indique somente [Plugins no Claude](https://claude.ai/plugins) e o [pacote Claude](https://tl-mktplace.vercel.app/downloads/mestre-gerador-de-prompts-0.3.0-alpha.1-claude.zip). Confira a integridade com o [SHA-256 publicado](https://tl-mktplace.vercel.app/downloads/SHA256SUMS.txt) ao preparar o pacote. Se a conta bloquear upload, informe o limite: não há instalação naquela sessão por meio do prompt.

## Confirmar o resultado

Só declare instalado depois de verificar no destino. Se faltar aprovação, informe exclusivamente o clique que falta. Depois da instalação, abra uma nova conversa ou tarefa e selecione o Mestre. A cópia instalada a partir do kit ou do ZIP não recebe atualizações automáticas do catálogo.

## Teste de uso

Peça: “Ajude-me a criar um prompt para transformar notas de reunião em uma pauta de 30 minutos, com objetivo, tópicos e decisões esperadas.”
