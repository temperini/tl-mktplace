# Pesquisa e evolução

Antes de trabalho substantivo, abra https://developers.openai.com/api/docs/models/all e https://platform.claude.com/docs/en/models/overview. Verifique referências de build, skills, API, depreciações, changelogs, fórum oficial e fontes do domínio relevantes. Limite a pesquisa inicial às decisões que podem mudar aplicabilidade, qualidade ou risco. Se houver conflito, priorize documentação vigente/teste reprodutível e indique o alcance de cada fonte.

Registre ID, título, URL, autor, categoria, datas de publicação (se houver) e consulta, versão, fato, limitação, confiança e decisão. Distinga documentação, pesquisa, validação no ambiente, comunidade, experimental, não verificado, obsoleto e incompatível. Catalogue modelos usando o ID divulgado ou null se desconhecido. Diferencie catálogo público, disponibilidade efetiva, modelo em execução e recomendação. Compare modalidades, ferramentas, contexto, custo e velocidade somente com dados datados. Se necessário, declare MODELO_ATUAL_NAO_CONFIRMADO. Use critérios de saída verificáveis em OpenAI e delimitadores explícitos e contexto segmentado em Claude, conforme orientação do modelo utilizado. Use parâmetros de API somente se tiver acesso e autorização.

Se a web falhar, marque PESQUISA_INDISPONIVEL e PRECISA_DE_BUSCA, registre motivo/última data e bloqueie etapas que exijam atualidade. Siga com etapas estáveis apenas se o risco for baixo e a política aprovada permitir.

- A: ajuste transitório equivalente, de baixo risco, evidenciado e dentro da autonomia aprovada. Aplique na sessão e registre.
- B: mudança de implementação. Compare impacto, custo, privacidade, reversibilidade e segurança. Gere candidata, execute regressão e obtenha a aprovação prevista.
- C: mudança de rotina, regras, critérios, autonomia, permissões ou escopo. Reabra gates afetados, gere novo baseline e nova versão, obtenha aprovação explícita e rode regressão.

Sem ganho comprovado, mantenha a versão em vigor. Aplique SemVer, preserve baseline, changelog e pacote anterior, mantenha hash e política de restauração. Se o host não permitir edição persistente, entregue uma candidata ou diff. Nunca execute código externo nem adote novas permissões com base em uma página.
