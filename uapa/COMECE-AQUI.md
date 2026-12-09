# Comece aqui | UAPA v0.9.0

| Onde você usa IA | Arquivo e próximo passo | O que foi verificado |
| --- | --- | --- |
| ChatGPT Work ou ChatGPT Chat | ZIP OPENAI. Use o mecanismo privado de criação de plugin, caso sua conta o disponibilize. Após a homologação, o UAPA pode ser cadastrado via Plugin Creator disponível neste ambiente. | ZIP validado localmente. Cadastro e execução na conta pendentes. |
| Claude Chat ou Cowork | ZIP CLAUDE. Na área de Plugins, use Add → Upload plugin se a opção aparecer para sua conta. Confira a política de Skills e execução de código. | Formato e procedimento documentados. Upload, descoberta e execução na conta pendentes. |
| Claude Code | Instale pelo catálogo GitHub abaixo. Use o ZIP CLAUDE com `claude --plugin-dir .` como alternativa. | Manifesto e caminhos conferidos. Instalação no Claude Code pendente. |
| Codex CLI | Instale pelo catálogo GitHub abaixo. O ZIP CODEX é a alternativa offline. | Instalação local e descoberta da skill testadas em checkout de teste. |
| Host compatível com Agent Plugins 1.0 | ZIP PORTABLE, sem metadados de apresentação OpenAI. Confira suporte nativo antes de importar. | Manifesto correspondente ao padrão, ZIP validado localmente. |
| Equipe técnica | ZIP SOURCE para editar, testar e reconstruir. | Integridade e reconstrução verificadas. |

## Instalação pelo TL Marketplace

Use uma conta GitHub com acesso ao repositório privado `temperini/tl-mktplace` e autenticação Git configurada no dispositivo.

**Codex CLI**

```sh
codex plugin marketplace add temperini/tl-mktplace
codex plugin add uapa-techlemonade@tl-mktplace
```

**Claude Code**

```text
/plugin marketplace add temperini/tl-mktplace
/plugin install uapa-techlemonade@tl-mktplace
```

Confirme a instalação no painel se o Claude Code solicitar. Para usar o marketplace do ZIP CODEX sem GitHub, extraia o pacote e rode nessa pasta `codex plugin marketplace add .` seguido de `codex plugin add uapa-techlemonade@uapa-local`.

**Primeiro uso**

1. Abra uma sessão nova e selecione a skill ou plugin quando o host oferecer essa opção.
2. Use “UAPA, quero criar um plugin para revisar um relatório mensal com base em exemplos fictícios.” O UAPA identifica entradas, formato, critérios e limites de autonomia.
3. Ao reaproveitar uma conversa, use “UAPA, transforme esta conversa em um plugin reutilizável, preservando as ações efetivas que eu aprovar.”
4. Aprove ações, sequência, arquitetura e candidata separadamente. Confira as decisões em linguagem natural antes de autorizar instalação, compartilhamento ou efeitos externos.

Se o plugin não aparecer, confirme se a conta permite plugins/skills, se a distribuição corresponde ao destino e se a sessão carrega plugins instalados. Se o host não puder executar Python ou gravar arquivos, o UAPA pode conduzir a conversa e exportar a especificação, com a etapa de build pendente para execução em host compatível.

Referências de instalação: [OpenAI](https://developers.openai.com/plugins/build/plugins), [Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude), [Claude Code](https://code.claude.com/docs/en/plugins/manifest-reference).
