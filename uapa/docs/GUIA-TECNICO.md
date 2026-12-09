# Guia técnico | UAPA 0.9.0

## Arquitetura

| Componente | Função |
| --- | --- |
| `skills/uapa/SKILL.md` e referências | Orquestrar entrevista, reconstruir experiências, pesquisar, controlar decisões e conduzir manutenção. |
| `scripts/uapa.py` | Estado de projeto, vinculação por hash, validação, geração, distribuição local, pesquisa registrada, catálogo e checkpoints. |
| `scripts/package_tools.py` | Manifestos, ZIP reprodutível, checagem de referências, frontmatter e inspeção estática. |
| `schemas/` | Contratos Draft 2020-12. O validador local usa o subconjunto publicado. A suíte verifica os contratos com jsonschema. |
| `templates/` | Exemplos sintéticos e templates de plugin independente. |
| `adapters/` | Reconstrução de contratos e distribuições de UAPA. |
| `research/` | Evidências datadas, catálogo público e matriz por ambiente. |
| `registry/` | Catálogo inicial e checkpoint da entrega. |

Scripts do runtime usam biblioteca padrão Python. O host decide o modelo, oferece busca e executa o diálogo. A versão instalada não depende do histórico do projeto, fornece rotina própria e preflight.

## Reconstrução

Use Python 3.10+ no diretório do projeto. `jsonschema` é necessário só para repetir a checagem externa do metaschema. Use um ambiente virtual de desenvolvimento se precisar instalá-lo.

```sh
python adapters/contracts.py
python -m unittest discover -s tests -v
python adapters/build.py ../dist-uapa
python skills/uapa/scripts/uapa.py validate-zip ../dist-uapa/UAPA-TechLemonade-v0.9.0-OPENAI.zip
```

A saída SOURCE inclui a documentação. O arquivo CLAUDE pode ser incorporado em um marketplace Claude Code. Use `adapters/claude-marketplace.json` como modelo, com o plugin extraído em `plugins/uapa-techlemonade/`. O ZIP CODEX já tem marketplace incluído. Para uma nova versão, ajuste versão e docs, repita testes, confira hashes e retenha o pacote anterior.

## CLI do projeto gerado

```sh
python skills/uapa/scripts/uapa.py init ../editor editor --mode IDEA-TO-PLUGIN
python skills/uapa/scripts/uapa.py status ../editor
```

Os exemplos `*.example.json` são dados de teste. Preencha os documentos reais e siga [o guia de fábrica](../skills/uapa/references/fabrica.md). A credibilidade do gate depende da autoria do registro de aprovação. Use estado e diretórios privados.

Ao usar marketplace, escolha destinos reais e acessos baseados na matriz anexa. Licenciamento de redistribuição pública do fonte, nome e logos depende de autorização da Tech Lemonade.
