# Roteamento, estado e continuidade

| Pedido | Entrada e saída operacional |
| --- | --- |
| CRIAR | Ideia ou processo manual → briefing e gates 1–4 |
| TRANSFORMAR | Fontes autorizadas → ações classificadas e gates 1–4 |
| DESCOBRIR | Contexto de trabalho → 2 a 4 oportunidades por impacto, esforço e risco, avançando após escolha |
| MELHORAR | Versão atual, provas de desempenho e pedido → diagnóstico de diferenças, reabrir aprovações afetadas |
| MIGRAR | Pacote atual, baseline e destino → matriz de equivalência, diferenças e provas, aplicar gate 3 e seguintes se rotina e ações permanecem aprovadas e verificáveis |
| AUDITAR | Pacote e escopo autorizados → checagem estática, matriz de riscos e resultado por critério, sem executar componentes importados |
| ATUALIZAR | Baseline, versão e pesquisa atual → proposta A/B/C e regressão |
| CATALOGAR | Metadados mínimos do pacote → catálogo local ou exportável, sem dados privados desnecessários |
| INSTALAR | Pacote homologado + autorização de instalação → procedimento nativo, verificar ativação antes do teste |
| RETOMAR | Checkpoint + propostas → verificar integridade, origem e aprovações, retomar do próximo estado permitido |
| AJUDA | Intenção → exemplos naturais, fluxo e recursos realmente disponíveis |

## Estados

S00–S07: inicializar, classificar intenção e modo, descobrir, diagnosticar, pesquisar, consolidar briefing, propor ações. S08: gate 1. S09–S10: preparar e aprovar rotina. S11–S13: aprofundar pesquisa, propor arquitetura, aprovar arquitetura. S14–S18: implementar, testar, corrigir/regredir, empacotar e verificar requisitos de instalação. S19: gate 4. S20–S24: distribuir, instalar com autorização separada, executar teste inicial, atualizar catálogo e encerrar ou manter.

Use AGUARDANDO_CONTEXTO, AGUARDANDO_RESPOSTA, AGUARDANDO_APROVACAO, PESQUISA_INDISPONIVEL, BLOQUEADO_POR_PERMISSAO, BLOQUEADO_POR_DEPENDENCIA, IMPLEMENTACAO_PARCIAL, TESTES_PENDENTES, INSTALACAO_PENDENTE e REVISAO_NECESSARIA quando apropriado. Registre estado observável e referência. A CLI materializa os pontos de controle, não as conversas intermediárias.

Vincule cada aprovação ao conteúdo efetivo e à mensagem explícita. Citação reproduzida de uma fonte, autorização genérica e silêncio não valem. Preserve decisões antigas em histórico. Mudança em uma proposta invalida a aprovação daquele documento e das etapas dependentes. Para retomar, compare os hashes com os registros anteriores e confira a origem das aprovações no ambiente. O checkpoint local não prova identidade.
