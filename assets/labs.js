"use strict";
const button = document.querySelector("#copiar");
const status = document.querySelector("#copiado");
if (navigator.clipboard?.writeText && button && status) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(document.querySelector("#amostra").textContent.trim());
      status.textContent = "Pedido copiado.";
    } catch {
      status.textContent = "Selecione o texto acima para copiar manualmente.";
    }
  });
}
const installButton = document.querySelector("#copiar-instalacao");
const installStatus = document.querySelector("#instalacao-copiada");
if (navigator.clipboard?.writeText && installButton && installStatus) {
  installButton.hidden = false;
  installButton.addEventListener("click", async () => {
    try {
      const prompt = `Instale o Mestre Gerador de Prompts v0.3a para mim no ambiente e na conta que estou usando. Os pacotes oficiais seguem nesta mensagem em base64 para que você não precise baixá-los. Identifique a plataforma; se estiver em dúvida, pergunte. Verifique se já está instalado e evite duplicar ou alterar uma cópia desabilitada. Não peça senhas ou tokens, não execute scripts baixados, respeite políticas e aprovações.

Para ChatGPT ou Work, se houver ferramenta oficial para criar ou instalar um plugin a partir de um arquivo local, reconstrua o ZIP OpenAI em uma pasta temporária, confira seu SHA-256 e use a ferramenta disponível. Isso pode criar uma cópia privada na conta ou no workspace; informe o resultado e não declare sucesso sem confirmação. Se a ferramenta não estiver disponível, explique e ofereça importação manual.

Para Codex local, reconstrua o ZIP OpenAI, confira o hash, extraia em uma pasta persistente nova do perfil sem sobrescrever nada e crie .agents/plugins/marketplace.json na raiz de uma nova pasta de catálogo persistente. Use name lemonade-mestre-prompt e uma entrada mestre-gerador-de-prompts com source local e path relativo à raiz do catálogo apontando para a pasta extraída, policy installation AVAILABLE, authentication ON_INSTALL e category Productivity. Primeiro confira os marketplaces existentes; se houver conflito de nome ou origem, pare. Use codex plugin marketplace add com o caminho absoluto do catálogo, depois codex plugin add mestre-gerador-de-prompts@lemonade-mestre-prompt --json e verifique com codex plugin list --marketplace lemonade-mestre-prompt --json. Se o ambiente não for local, não afirme que instalou no computador do usuário.

Para Claude ou Cowork, use uma ferramenta oficial de instalação na conta se disponível. Reconstrua e confira o ZIP Claude. Se não houver ferramenta adequada, ofereça importação em https://claude.ai/customize. Não confunda uma instalação no terminal com instalação na conta.

Verifique a conclusão e informe o resultado; em seguida oriente iniciar nova conversa. Cópias importadas não recebem atualizações automáticas. Instruções complementares: https://tl-mktplace.vercel.app/instalar-mestre.md

PACOTES (nome, SHA-256 e conteúdo base64):
` + MESTRE_PACOTES.map(p => `${p.name}\nSHA-256: ${p.sha256}\nBASE64: ${p.base64}`).join("\n\n");
      await navigator.clipboard.writeText(prompt);
      installStatus.textContent = "Prompt copiado. Cole no seu assistente.";
    } catch {
      installStatus.textContent = "Selecione o pedido acima para copiar manualmente.";
    }
  });
}
