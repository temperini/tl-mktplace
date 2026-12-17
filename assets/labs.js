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
      await navigator.clipboard.writeText(document.querySelector("#pedido-instalacao").textContent.trim());
      installStatus.textContent = "Prompt copiado. Cole no seu assistente.";
    } catch {
      installStatus.textContent = "Selecione o pedido acima para copiar manualmente.";
    }
  });
}
