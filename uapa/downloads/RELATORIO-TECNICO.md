# UAPA | Relatório técnico da candidata

**v0.9.0 · Candidata à homologação · Tech Lemonade · 09/12/2026**

A versão implementa uma skill orquestradora, a fábrica Python, quatro gates por versão, dez contratos JSON Schema, catálogo, snapshots de pesquisa, checkpoints e recuperação. A implementação gera plugins com uma skill autônoma para quatro formatos. O prompt executado corresponde à especificação 3.0.0, preservada no projeto-fonte.

## Verificações

| Prova | Resultado e alcance |
| --- | --- |
| Suíte Python | 22 testes aprovados. Geração real dos quatro formatos, controle das aprovações, rejeições, proteção de rotas ZIP, continuidade, versionamento e comparação de snapshots. |
| Codex CLI | Marketplace registrado, plugin instalado e skill `uapa-techlemonade:uapa` listada como habilitada pelo app-server. Teste em perfil local isolado na versão CLI 0.172.0-alpha.2. A skill instalada corresponde ao fonte. |
| Distribuição | Cinco ZIPs inspecionados e abertos, manifestos de quatro formatos conferidos e SHA-256 calculados. |
| Pesquisa | 61 entradas no inventário inicial, selecionadas dos catálogos públicos de OpenAI e Anthropic. 24 referências datadas no fonte. Identificadores, acesso de conta e preços ausentes permanecem desconhecidos. |
| Guia web | Teste em Node dos seis controles, pacotes, comandos e estados ARIA. A renderização nos tamanhos de tela e a navegação com leitor de tela ainda não foram testadas em navegador. |
| Testes de conversação | 40 cenários da especificação catalogados, com mapeamento de evidências parciais e pendências. A suíte local determinística cobre parte dos cenários. |

Reproduza os testes e consulte o log, a matriz e as evidências em `tests/`, `research/` e `docs/` dentro do projeto-fonte.

## Matriz de compatibilidade

| Ambiente | Pacote | Verificação |
| --- | --- | --- |
| ChatGPT Chat | OPENAI | Documentada, com cadastro privado e presença na conta pendentes |
| ChatGPT Work | OPENAI | Documentada, com pacote validado localmente e cadastro privado pendente |
| Codex | CODEX | Instalação local e descoberta da skill testadas. Sessão com modelo pendente |
| Claude Chat | CLAUDE | Documentada, com upload e ativação pendentes |
| Claude Cowork | CLAUDE | Documentada, com upload e ativação pendentes |
| Claude Code | CLAUDE | Documentada, com teste CLI e primeira execução pendentes |

O pacote PORTABLE segue Agent Plugins 1.0. A aceitação e as capacidades de execução dependem do host. SDKs e API direta exigem integração complementar.

## Scorecard da evidência

| Critério | Peso | Avaliação e evidência |
| --- | ---: | --- |
| Fidelidade aos requisitos | 15% | Parcial. Artefatos implementados, com integrações avançadas e testes comportamentais pendentes |
| Qualidade funcional | 20% | Parcial. Fluxo sintético de geração testado. Conversação nos hosts pendente |
| Confiabilidade | 15% | Avaliada localmente. Encadeamento de aprovação, corrupção, recuperação e saída idempotente cobertos |
| Segurança e privacidade | 15% | Parcial. Inspeção de ZIP, regras de permissão e heurística de segredos. Testes com modelo contra injeção pendentes |
| Portabilidade | 10% | Parcial. Quatro formatos verificados localmente, um instalador testado |
| Facilidade de instalação | 10% | Parcial. Codex em perfil limpo e guias para outros destinos |
| Usabilidade | 5% | Parcial. Seleção interativa e guia offline, sem ensaio com usuários |
| Eficiência | 5% | Pendente de avaliação comparativa de custo e latência |
| Evolução e manutenção | 5% | Parcial. Snapshots, invalidação de gates e rollback documentados, reinstalação em conta não testada |

A nota ponderada da homologação aguarda cobertura comparável e medições nos hosts. Os 22 testes locais não equivalem à aprovação dos 40 cenários.

## Decisões técnicas e riscos residuais

- Skill única com referências sob demanda. Python 3.10+ só para geração e validação determinísticas. Sem servidor, MCP próprio ou hooks.
- A IA conduz descoberta, pesquisa e avaliação qualitativa. A CLI trata arquivos, contratos e aprovações. A pesquisa usa as ferramentas autorizadas do host e o snapshot tem atualização assistida.
- As permissões de publicação e instalação são separadas. O SHA-256 fixa o conteúdo aprovado. A assinatura ou a identidade do aprovador dependem do registro de origem.
- A candidata automatiza plugins com uma única skill e sem integrações externas. Requisitos de SDK, conectores e arquiteturas com múltiplas skills ficam para implementação específica.
- Reconhecimento de intenção, recuperação por contexto, injeção de instruções, usabilidade e primeira conversa exigem testes comportamentais adicionais por host, usando dados fictícios.
- A CLI valida o subconjunto de JSON Schema empregado no projeto. Para manifestos de terceiros, o verificador estático aplica um subconjunto de frontmatter. Pacotes não confiáveis continuam sujeitos a inspeção e revisão humana.
- A identidade visual usa os logos originais. O guia funciona offline e procura os ZIPs na mesma pasta. A aparência varia com a disponibilidade local de fontes.

## Homologação e primeira execução

Verifique os hashes do manifesto. Aprove a candidata antes de instalar na conta. Autorize separadamente o cadastro privado e o destino desejado. Após instalação, confirme a disponibilidade da skill e abra sessão nova com “UAPA, quero criar um plugin para revisar um relatório mensal com um exemplo fictício”. Verifique se o UAPA investiga as lacunas e aguarda a aprovação das ações antes de construir.

Referências principais: [OpenAI Plugin Packages](https://developers.openai.com/plugins/build/plugins), [Agent Skills](https://agentskills.io/specification), [Claude Code](https://code.claude.com/docs/en/plugins/manifest-reference), [Ajuda Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude), [Modelos da OpenAI](https://developers.openai.com/api/docs/models/all) e [Modelos da Anthropic](https://platform.claude.com/docs/en/models/overview).
