# Fábrica e comandos

Use Python 3.10+ e os exemplos em templates. A CLI aceita JSON com os contratos da pasta schemas. Os comandos imprimem JSON ou retornam erro e código 2.

1. `python uapa.py init PROJETO nome-do-plugin --mode IDEA-TO-PLUGIN`
2. Preencha BRIEFING.json e ACTION_REGISTER.json com `propose PROJETO 1 briefing-validado.json acoes.json`. Mostre a proposta. Depois de resposta explícita, registre `approve PROJETO 1 --ref "referência verificável" --human`.
3. `propose PROJETO 2 rotina.json`, revisão e `approve PROJETO 2 --ref "..." --human`.
4. `propose PROJETO 3 arquitetura.json`, revisão e `approve PROJETO 3 --ref "..." --human`.
5. `build PROJETO` cria o artefato candidato, verifica o conteúdo e prepara relatório. Verifique com `validate-zip ARQUIVO`. Gate 4 também depende da revisão dos resultados funcionais e da autorização específica para instalar ou compartilhar.
6. `approve PROJETO 4 --ref "..." --human`. `release PROJETO DIST` confere os hashes e copia a distribuição. Os parâmetros começam após `python uapa.py`.
7. `catalog add CATALOGO PROJETO`, `catalog list CATALOGO` e `catalog export CATALOGO COPIA`; `checkpoint PROJETO ZIP`; `restore ZIP NOVO_DIRETORIO`.

`status PROJETO` verifica aprovações atuais e informa o próximo estado. `validate-json SCHEMA ARQUIVO` verifica os contratos publicados pela skill. `compare VERSAO_ANTIGA VERSAO_NOVA` classifica a mudança. `validate-zip` faz checagem estática, sem executar arquivos importados.

Cada plugin incorpora instruções independentes, rotina sanitizada e pré-verificação de atualização. Nunca inclua arquivos importados nem credenciais na distribuição. Se Python não estiver disponível, a revisão humana, o trabalho baseado em regras e a saída estruturada em Markdown podem continuar. Exporte plano/checkpoint ou encaminhe o build a um workspace com execução autorizada. Não declare pacote criado por simulação.

Registre pesquisa e mudanças do inventário com `research-record PROJETO PESQUISA.json --models MODELOS.json`. A skill faz a consulta com o navegador de pesquisa autorizado do host. O comando valida, compara e persiste snapshots fornecidos, sem chamadas de rede. Consulte o schema research-log. Exemplos concretos de briefing, ações, rotina e arquitetura estão em templates.
