# Arquitetura e revisão

**Gate 1**: apresente as ações aceitas, recusadas, condicionais e pendentes. Peça validação explícita do conjunto e registre a referência.

A partir das ações, elimine duplicação, agrupe atividades que produzem o mesmo resultado, ordene dependências e insira validação antes de efeitos externos. Por etapa defina ID, ação de origem, objetivo, entradas obrigatórias/opcionais, pré/pós-condições, dependências, procedimento, ferramentas permitidas, regras, saída e schema quando pertinente, aceitação, exceção, fallback, limite de tentativas, gatilhos de parada, aprovações e evidências. Classifique autonomia como automática, com validação, condicional, assistida, manual ou sujeita a aprovação. Parametrize o que varia e preserve invariáveis.

**Gate 2**: apresente sequência, entradas, resultados, controles e dependências. Registre ROUTINE_BASELINE após aprovação explícita. Mudanças de ordem ou critérios voltam a esta etapa. Se a aprovação anterior rejeitou uma ação, retire-a das dependências ou volte ao gate 1.

Compare skill independente, plugin de skills e integração. Priorize skill independente/workflow declarativo. Dê cada permissão com motivo, minimização, alternativa, responsável e reversão. Use MCP apenas com necessidade comprovada, documentação atual, autenticação autorizada e validação própria. Esta fábrica automatiza pacotes sem dependências externas. Para outra arquitetura, elabore proposta e registre bloqueio ou trabalho complementar, sem publicar um pacote que omita requisitos aprovados.

**Gate 3**: apresente metas, exclusões, versão de rotina, destinos, ferramentas, custo conhecido, dependências, dados, permissões, riscos, autonomia, atualização e distribuição. Registre ARCHITECTURE_BASELINE só com aprovação explícita.
