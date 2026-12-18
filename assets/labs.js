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
const setupButton = document.querySelector("#copy-setup");
const setupStatus = document.querySelector("#setup-status");
const setupPrompt = document.querySelector("#setup-prompt");
const manual = document.querySelector("#instalar");
if (setupButton && setupPrompt && setupStatus) {
  setupButton.hidden = false;
  setupPrompt.hidden = true;
  setupButton.addEventListener("click", async () => {
    const phrase = setupPrompt.value.trim();
    try {
      if (!navigator.clipboard?.writeText) throw Error("Área de transferência indisponível");
      await navigator.clipboard.writeText(phrase);
      setupPrompt.hidden = true;
      setupStatus.textContent = "Copiado. Cole na sessão em que quer usar o Mestre.";
      return;
    } catch {}
    setupPrompt.hidden = false;
    setupPrompt.focus({preventScroll:true});
    setupPrompt.select();
    setupPrompt.setSelectionRange(0, phrase.length);
    let copied = false;
    try { copied = document.execCommand("copy"); } catch {}
    if (copied) {
      setupPrompt.hidden = true;
      setupButton.focus({preventScroll:true});
    }
    setupStatus.textContent = copied ? "Copiado. Cole na sessão em que quer usar o Mestre." : "Copie o texto selecionado.";
  });
}
const oldLinks = new Map([
  ["#mestre-chatgpt","plataformas"], ["#mestre-claude","plataformas"],
  ["#mestre-chatgpt-chat","pacote-chatgpt"], ["#mestre-claude-chat","pacote-claude"],
  ["#mestre-codex","pacote-local"], ["#mestre-claude-code","pacote-local"]
]);
function resolveSharedLink() {
  const id = oldLinks.get(location.hash) || location.hash.slice(1);
  if (!["plataformas","instalar","pacote-chatgpt","pacote-claude","pacote-local"].includes(id)) return;
  if (id !== "plataformas" && manual) manual.open = true;
  if (oldLinks.has(location.hash) || id.startsWith("pacote-")) {
    requestAnimationFrame(() => document.getElementById(id)?.scrollIntoView({block:"center"}));
  }
}
addEventListener("hashchange", resolveSharedLink);
resolveSharedLink();
