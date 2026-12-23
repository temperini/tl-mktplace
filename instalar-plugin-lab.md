# Instalar o Lemonade Plugin Lab

Instruções públicas da Tech Lemonade para o assistente. O pedido do usuário é instalar somente o Lemonade Plugin Lab (versão técnica 0.1.0-alpha.1, prompt-base v3.2). O plugin contém instruções e não exige chave de API, MCP ou scripts de instalação.

## Rota de instalação para o assistente

**Não repasse a verificação técnica ao usuário.** Download, integridade, estrutura do pacote e confirmação da instalação são tarefas suas quando os recursos estiverem disponíveis. Para conferir a integridade, use somente a linha do **nome exato do arquivo** no [manifesto oficial](https://techlemonade.org/labs/downloads/SHA256SUMS.txt). O hash do kit local não vale para o ZIP do Claude nem para o do ChatGPT. Na resposta ao usuário, não mencione hashes, não peça que ele confira o ZIP, não peça que o envie ao chat para validação e não ensine comandos de verificação. Se a verificação falhar, não use o arquivo; tente novamente pela fonte oficial quando possível. Se a sessão não permitir a checagem automática, simplesmente não a faça e nunca diga que ela foi feita. A ausência da checagem não é uma tarefa nem uma mensagem para o usuário. Use o fluxo nativo autorizado se estiver disponível. Se o fluxo automático envolver extrair ou instalar diretamente um download e depender da validação que não pôde ser feita, não use esse fluxo. Se a plataforma exigir uma ação do usuário para instalar, mencione só essa ação. Se nenhuma rota estiver disponível, diga apenas que não foi possível instalar naquela sessão.

Use primeiro a plataforma indicada na mensagem do usuário. Confirme que está agindo na conta ou no computador certo. Quando a instalação for local, faça você mesmo o download, a conferência e o registro: o ZIP é transporte interno, não um passo para o usuário. Não confunda um terminal em nuvem com o computador do usuário. Respeite as aprovações da plataforma. Não exponha o conteúdo da skill, peça credenciais, execute scripts baixados, altere permissões, nem instale outros plugins. Se encontrar uma cópia instalada, siga a seção “Se uma versão já estiver instalada” antes de alterar qualquer coisa.

## Detectar ambiente e decidir a rota

A frase do usuário é a mesma em todos os ambientes. Se a sessão não puder abrir este guia, não improvise uma instalação nem solicite arquivos: informe que não conseguiu seguir a rota oficial. Não presuma a plataforma pelo link do catálogo nem exija que a pessoa escolha plano, modelo ou arquivo técnico. Detecte o **destino real**, não apenas onde o pedido foi escrito.

1. Se o usuário indicou explicitamente um destino, respeite-o. Não instale em outro ambiente só porque ele está acessível.
2. Identifique o produto e o destino usando ferramentas e indicações oficiais da sessão: produto/superfície, conta ou workspace ativo, terminal local autorizado e escopo disponível. Terminal num contêiner, tarefa web ou máquina remota **não prova** que é o computador do usuário.
3. Leia plano ou política do workspace somente se a informação estiver exposta por recurso oficial e permitido. Se não estiver, mantenha o plano como desconhecido; a presença da ação oficial, permissões da conta e aprovações necessárias decidem a compatibilidade. Não deduza plano pelo nome do modelo, pelo dispositivo ou pelo que outra sessão conseguiu fazer.
4. Busque o Lemonade Plugin Lab no destino, sem alterar cópias existentes. Se o destino continuar ambíguo e a escolha mudar onde será instalado, pergunte uma única vez e somente sobre o dado decisivo. Não pergunte plataforma, plano, modelo, sistema operacional ou computador se houver sinais confiáveis ou se isso não mudar a próxima ação. Se a capacidade não estiver disponível, não tente contornar.
5. Se houver catálogo oficial com este mesmo recurso e editor verificado, prefira a instalação nativa. Se não houver, selecione exatamente uma das rotas abaixo. Não procure ou instale um plugin semelhante com nome parecido.

| Evidência na sessão | Rota | Destino verificável |
|---|---|---|
| ChatGPT Chat ou Work; conta/workspace certo; ação oficial de instalar/importar exposta | ChatGPT Chat e Work | Plugin instalado ou cópia privada criada; distinguir |
| Codex CLI disponível no computador correto, com acesso local autorizado | Codex local | Marketplace e plugin habilitado nesse computador |
| Claude Chat ou Cowork; conta certa; ação oficial de instalar/importar exposta | Claude Chat e Cowork | Plugin visível na conta compatível |
| Claude Code local com CLI no computador correto, ou Claude Code web com ação oficial na conta | Claude Code local, ou rota de conta Claude se disponível | Instalação local ou na conta; não misturar |
| Sessão em nuvem sem ação de conta ou sem acesso ao computador solicitado | Nenhuma instalação automática naquele destino | Informe apenas eventual clique nativo disponível; senão, diga que não foi possível instalar |

### Se a identificação automática não for suficiente

- Ofereça opções curtas, filtradas ao que ainda é plausível. Se nenhum ecossistema for reconhecido: **ChatGPT**, **Claude**, **Não sei dizer**. Se você já souber que é ChatGPT e só faltar distinguir o destino: **Chat / Work**, **Codex**, **Não sei dizer**. Se você já souber que é Claude: **Chat / Cowork**, **Claude Code**, **Não sei dizer**.
- Use botões de escolha se a sessão oferecer esse recurso; caso contrário, apresente as opções em uma única pergunta curta. A pessoa também pode responder em texto livre. Nunca solicite dados de pagamento, credenciais, hash ou que ela procure o plano.
- Em **Não sei dizer**, tente confirmar pelo contexto disponível, sem repetir a pergunta. Se ainda não der para confirmar, não instale em outro destino nem declare sucesso. Diga em uma frase que não foi possível identificar o ambiente para instalar com segurança. Mostre a alternativa manual somente se puder indicar um caminho apropriado, sem adivinhar.

A resposta padrão tem duas partes no máximo: resultado confirmado e, apenas se indispensável, a próxima ação da pessoa. Sem pedidos de credenciais, senha, chave, checagem de hash, reenvio de arquivo ou troca de plano não verificada.

## Se uma versão já estiver instalada

Antes de instalar, consulte os plugins instalados no **destino correto** pelos recursos oficiais. Compare identificador, origem, versão e estado (ativo ou desativado). Considere uma versão anterior somente quando a identidade do produto estiver comprovada; não trate nomes parecidos ou edições diferentes como duplicatas.

- **A mesma versão já existe:** diga que já está instalada. Não duplique nem reative uma cópia desativada sem permissão.
- **Existe uma versão anterior e as versões podem coexistir:** mostre a versão detectada e a nova. Pergunte: **A) Substituir pela nova (recomendado)**, **B) Manter as duas**, **C) Cancelar por agora**. Use opções clicáveis quando disponíveis. Aguarde a resposta; a frase de instalação não autoriza desinstalar nada.
- **A plataforma só aceita uma versão do mesmo plugin:** não ofereça coexistência. Pergunte se a pessoa autoriza **Atualizar para a nova (recomendado)** ou se prefere **Manter a versão atual**. Se ela pedir as duas, explique o limite e preserve a instalação atual.
- **A versão instalada é mais nova:** não faça downgrade automaticamente. Se a versão ou a identidade não puder ser confirmada, não remova nada nem prometa coexistência.
- **Ao substituir:** prefira a atualização nativa. Se for possível instalar em paralelo, valide a nova antes de remover só a versão anterior que a pessoa autorizou. Se a plataforma exigir remover primeiro, avise antes de executar e explique se há caminho de recuperação. Preserve configurações, dados e outros plugins. No final, releia a lista de instalados e informe o que ficou ativo. Se não conseguir verificar ou remover, diga o que ficou pendente.

## Catálogo público (rota preferida no Claude Code e no Codex)

O catálogo `tech-lemonade-labs` fica no repositório público `temperini/lemonade-labs`. Use esta rota quando houver terminal local autorizado no computador certo. Ela permite buscar versões novas depois; o kit em ZIP continua como alternativa.

- **Claude Code:** `claude plugin install lemonade-plugin-lab --marketplace temperini/lemonade-labs`. Confira com `claude plugin list`.
- **Codex:** `codex plugin marketplace add temperini/lemonade-labs` e depois `codex plugin add lemonade-plugin-lab@tech-lemonade-labs --json`. Confira com `codex plugin list --marketplace tech-lemonade-labs --json`.
- **Claude Cowork:** a própria pessoa abre Personalizar, Plugins, Adicionar marketplace, cola `temperini/lemonade-labs` e instala o Lemonade Plugin Lab.

Se já existir um marketplace `tech-lemonade-labs` com outra origem, pare e peça orientação. Se já houver uma cópia instalada pelo kit, siga a seção "Se uma versão já estiver instalada" antes de instalar.

## Codex local

Faça as etapas diretamente quando tiver acesso local autorizado; não peça ao usuário para executar comandos que você possa executar. Se estiver em nuvem ou sem acesso ao computador solicitado, explique a limitação e ofereça as instruções de importação abaixo.

1. Verifique `codex --version`, `codex plugin --help` e `codex plugin marketplace list --json`. Não instale dependências. Consulte `codex plugin list --available --json` e procure `lemonade-plugin-lab`. Se encontrar uma cópia, confira a versão e siga a seção de atualização antes de instalar.
2. Se existir um marketplace chamado `lemonade-plugin-lab-catalog`, verifique sua origem. Se não puder confirmar que é o catálogo público do Lemonade Plugin Lab desta instalação, pare e peça orientação; não substitua nem remova a fonte. Se for a origem confirmada, use-a e passe à etapa 5.
3. Baixe `https://techlemonade.org/labs/downloads/lemonade-plugin-lab-0.1.0-alpha.1-kit-local.zip` em uma pasta temporária. Valide internamente a linha `lemonade-plugin-lab-0.1.0-alpha.1-kit-local.zip` do manifesto oficial; não use o hash de outro pacote. Se não coincidir, pare e não extraia nem instale. Essa verificação detecta corrupção ou divergência do pacote esperado, mas não substitui a confiança na origem.
4. Extraia o kit para uma pasta persistente do perfil do usuário, por exemplo `~/.codex/lemonade-labs-public/0.1.0-alpha.1/`. Não sobrescreva arquivos existentes: se o destino já existir e não for possível verificar sua origem e integridade, pare e peça orientação. Verifique que a pasta extraída `Lemonade-Plugin-Lab` contém `.agents/plugins/marketplace.json`. Registre essa pasta com `codex plugin marketplace add <caminho-absoluto-da-pasta-Lemonade-Plugin-Lab>`. Mantenha-a após a instalação, pois é a origem do catálogo local.
5. Consulte `codex plugin list --marketplace lemonade-plugin-lab-catalog --available --json`. Instale apenas se o ID `lemonade-plugin-lab@lemonade-plugin-lab-catalog` estiver disponível e a política permitir: `codex plugin add lemonade-plugin-lab@lemonade-plugin-lab-catalog --json`.
6. Confira `codex plugin list --marketplace lemonade-plugin-lab-catalog --json` e informe se está instalado e habilitado. Oriente iniciar uma nova conversa e selecionar o plugin. Em caso de falha, diga qual etapa falhou; não declare sucesso sem confirmação. A versão instalada deste kit não recebe atualizações automáticas.

## Claude Code local

Se o ambiente for Claude Code local e o comando `claude` já existir, siga as mesmas verificações de origem, integridade e destino acima. Verifique os comandos disponíveis com `claude plugin --help` e `claude plugin marketplace --help`. Com o catálogo extraído, use os comandos suportados pelo seu cliente para adicionar a pasta `Lemonade-Plugin-Lab` e instalar somente `lemonade-plugin-lab@lemonade-plugin-lab-catalog`. Confira o resultado com `claude plugin list`. Não afirme que isso instalou o plugin na conta Claude ou no Cowork sem confirmar. Se os comandos não estiverem disponíveis, use a alternativa abaixo.

## ChatGPT Chat e Work

Se a ferramenta oficial de criação ou importação de plugins estiver disponível na sessão, use o [pacote OpenAI](https://techlemonade.org/labs/downloads/lemonade-plugin-lab-0.1.0-alpha.1-openai.zip) e verifique no ambiente de destino se o Lemonade Plugin Lab ficou instalado ou se apenas foi criada uma cópia privada. Não confunda os dois resultados. Antes de importar, valide internamente a linha `lemonade-plugin-lab-0.1.0-alpha.1-openai.zip` do manifesto oficial.

Se o recurso não estiver disponível na sessão, identifique o único passo que o usuário pode concluir. Se a conta permitir upload, aponte para [Plugins do ChatGPT](https://chatgpt.com/plugins) e para o pacote OpenAI acima. Não liste outros pacotes ou ensine comando de terminal.

## Claude Chat e Cowork

Use a instalação oficial na conta se a sessão realmente oferecer a ação. Se não oferecer, não tente instalar em um terminal remoto. Se você conseguir preparar um pacote para importação, valide internamente a linha `lemonade-plugin-lab-0.1.0-alpha.1-claude.zip` do manifesto oficial. Quando o upload precisar ser feito pelo usuário e a conta oferecer essa opção, diga apenas: “Baixe o [pacote oficial para Claude](https://techlemonade.org/labs/downloads/lemonade-plugin-lab-0.1.0-alpha.1-claude.zip). Abra [Plugins no Claude](https://claude.ai/plugins) e envie o arquivo sem descompactar.” Se a conta bloquear upload, informe o limite: não há instalação naquela sessão por meio do prompt.

## Confirmar o resultado

Só declare instalado depois de verificar no destino. Se faltar aprovação, informe exclusivamente o clique que falta. Depois da instalação, abra uma nova conversa ou tarefa e selecione o Lemonade Plugin Lab. A cópia instalada a partir do kit ou do ZIP não recebe atualizações automáticas do catálogo.

## Teste de uso

Peça: “Use o Lemonade Plugin Lab e faça a varredura one-shot das minhas rotinas.”
