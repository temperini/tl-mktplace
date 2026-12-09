<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-horizontal-dark.png">
  <img alt="Tech Lemonade. O puro suco do futuro!" src="assets/logo-horizontal-light.png" width="325">
</picture>

# UAPA | Universal Adaptive Plugin Architect

**Tech Lemonade · People, Data & AI-First**  
**v0.9.0 · Candidata à homologação · Especificação de referência 3.0.0**

Fábrica de plugins para transformar ideias, conversas e processos profissionais em rotinas repetíveis. O host de IA conduz descoberta, pesquisa e desenho da rotina. A CLI local valida contratos, controla as aprovações, gera plugins de skill única com múltiplos destinos e mantém os registros de continuidade.

- [Identidade visual](DESIGN.md)
- [Comece aqui](COMECE-AQUI.md)
- [Guia técnico e reconstrução](docs/GUIA-TECNICO.md)
- [Relatório de testes e cobertura](docs/RELATORIO-TECNICO.md)
- [Política de segurança](SECURITY.md)
- [Atualização e recuperação](docs/MANUTENCAO.md)
- [Changelog](CHANGELOG.md)
- [Pesquisa e evidências](research/FONTES.md)
- [Especificação original](docs/especificacao-3.0.0.md)

## Instalação pelo GitHub

No Codex CLI, execute:

```sh
codex plugin marketplace add temperini/tl-mktplace
codex plugin add uapa-techlemonade@tl-mktplace
```

No Claude Code, execute na sessão:

```text
/plugin marketplace add temperini/tl-mktplace
/plugin install uapa-techlemonade@tl-mktplace
```

O repositório é privado. A instalação pelo GitHub usa as credenciais Git de uma conta com acesso ao TL Marketplace. Após instalar, abra uma sessão nova e solicite: “UAPA, ajude-me a transformar uma rotina em um plugin.” Veja o [guia por plataforma](COMECE-AQUI.md).

## Pacotes de instalação

- [ChatGPT Work e ChatGPT Chat](downloads/UAPA-TechLemonade-v0.9.0-OPENAI.zip)
- [Claude Chat, Cowork e Code](downloads/UAPA-TechLemonade-v0.9.0-CLAUDE.zip)
- [Codex CLI](downloads/UAPA-TechLemonade-v0.9.0-CODEX.zip)
- [Hosts com Agent Plugins 1.0](downloads/UAPA-TechLemonade-v0.9.0-PORTABLE.zip)
- [Código-fonte para uso offline](downloads/UAPA-TechLemonade-v0.9.0-SOURCE.zip)
- [Guia visual](downloads/Guia-UAPA.html) e [manifesto SHA-256](downloads/Manifesto-UAPA.json)

Fora do GitHub, gere os pacotes seguindo o guia técnico e abra a cópia do guia visual na mesma pasta dos ZIPs. A tipografia web usa Montserrat e Inter quando disponíveis e recorre às fontes do sistema no modo offline.

A camada determinística usa Python 3.10+ e biblioteca padrão. O fluxo conversacional usa o modelo e as ferramentas autorizadas do host. A CLI funciona localmente e sem rede. Pesquisa ao vivo é responsabilidade do host. A fábrica não provisiona servidor, serviços externos ou chaves.
