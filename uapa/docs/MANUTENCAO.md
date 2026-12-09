# Atualização e recuperação

1. Registre a versão instalada, ambiente, último snapshot oficial e pacote/hash que funciona.
2. Antes de cada execução substantiva, use o preflight de pesquisa da skill. Confronte novidades com evidências e compare custos/riscos.
3. Classifique o ajuste como A (transitório e equivalente), B (implementação e regressão) ou C (rotina, permissões ou escopo e novas aprovações). Ajustes A autorizados vivem na sessão. B/C passam por candidata e controle de versão conforme a política aprovada.
4. Edite o fonte ou recrie as propostas alteradas. Rode a suíte, gere a candidata, confira o manifesto e preserve o pacote estável. Mantenha o changelog com justificativa, evidência, impacto e versões.
5. Instale somente quando autorizado. Repita o teste inicial com fixture e confirme permissões.

## Recuperação

- Falha na sessão: use `status` e retome pelo primeiro gate pendente. Se a interrupção deixou `.uapa-lock`, verifique que nenhum processo escreve no projeto antes de remover a trava vazia.
- Falha no pacote: verifique o ZIP e o SHA-256 do estável. Reative o pacote anterior pelo mecanismo do host. Execute o teste inicial antes de usar dados reais.
- Projeto perdido: `restore ARQUIVO.zip NOVO_DIRETORIO`; compare estado, hashes e origem das aprovações. Checkpoints contêm material de trabalho, trate-os como privados.
- Corrupto ou sem pesquisa atual: bloqueie etapas que dependam dessa informação e cumpra as etapas de baixo risco que a política aprovada autorizar.

Consulte a [política de evolução](../skills/uapa/references/evolucao.md) e [SemVer](https://semver.org/).
