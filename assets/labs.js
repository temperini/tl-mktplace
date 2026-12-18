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
const platformDialog = document.querySelector("#platform-dialog");
const platformHome = document.querySelector("#platform-home");
const platformPlugins = document.querySelector("#platform-plugins");
const platformDownload = document.querySelector("#platform-download");
const panelStatus = document.querySelector("#panel-status");
const copyFallback = document.querySelector("#copy-fallback");
const routes = {
  "#mestre-chatgpt": {name: "ChatGPT", home: "https://chatgpt.com/", plugins: "https://chatgpt.com/plugins", file: "mestre-gerador-de-prompts-0.3.0-alpha.1.zip"},
  "#mestre-claude": {name: "Claude", home: "https://claude.ai/new", plugins: "https://claude.ai/plugins", file: "mestre-gerador-de-prompts-0.3.0-alpha.1-claude.zip"},
  "#mestre-codex": {name: "Codex", home: "https://chatgpt.com/codex", file: "mestre-gerador-de-prompts-kit.zip", local: true},
  "#mestre-claude-code": {name: "Claude Code", home: "https://claude.ai/code", file: "mestre-gerador-de-prompts-kit.zip", local: true}
};
const guideURL = "https://tl-mktplace.vercel.app/instalar-mestre.md";
let lastPlatform;
function renderPanel() {
  const platform = Object.hasOwn(routes, location.hash) ? routes[location.hash] : null;
  if (!platform) {
    if (platformDialog.open) platformDialog.close();
    return;
  }
  platformHome.href = platform.home;
  platformHome.textContent = platform.name;
  platformPlugins.href = platform.plugins || guideURL;
  platformPlugins.textContent = platform.local ? "Ver instruções locais" : "Abrir Plugins";
  document.querySelector("#install-fallback").textContent = platform.local
    ? "Sem instalação assistida? Baixe o kit e siga o LEIA-ME no seu computador."
    : "Se sua conta oferecer upload de plugins, baixe o pacote e importe sem descompactar.";
  const firstStep = platformDialog.querySelector(".quick-steps li");
  firstStep.firstChild.textContent = platform.local
    ? "Copie o pedido e abra no computador o "
    : "Copie o pedido de instalação e abra ";
  if (platform.local) platformHome.removeAttribute("href");
  platformDownload.href = "downloads/" + platform.file;
  for (const link of platformDialog.querySelectorAll(".platform")) {
    if (link.hash === location.hash) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
  platformDialog.querySelector("details").open = false;
  panelStatus.textContent = "";
  copyFallback.hidden = true;
  if (!platformDialog.open) {
    lastPlatform = document.querySelector('#plataformas [href="' + location.hash + '"]');
    platformDialog.showModal();
  }
}
function copyPanelText(value, done) {
  copyFallback.hidden = false;
  copyFallback.value = value;
  copyFallback.focus({preventScroll:true});
  copyFallback.select();
  copyFallback.setSelectionRange(0, value.length);
  let copied = false;
  try { copied = document.execCommand("copy"); } catch {}
  if (copied) {
    copyFallback.hidden = true;
    panelStatus.textContent = done;
    return;
  }
  panelStatus.textContent = "Copie o texto selecionado.";
  if (navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(value).then(() => {
      if (platformDialog.open && copyFallback.value === value) {
        copyFallback.hidden = true;
        panelStatus.textContent = done;
      }
    }).catch(() => {});
  }
}
document.querySelector("#copy-setup").addEventListener("click", () => {
  if (!Object.hasOwn(routes, location.hash)) return;
  const selected = routes[location.hash];
  const name = selected.name;
  const request = "Quero instalar o Mestre Gerador de Prompts v0.3a da Tech Lemonade no " + name +
    (selected.local ? " local, neste computador. Não instale em uma sessão remota. " : " que estou usando. ") + "Leia o guia oficial em " + guideURL +
    " e use apenas o fluxo de instalação disponível na minha conta. Confira se o Mestre já está instalado. Se não puder instalar, mostre os passos e o link oficial do pacote. Não exponha o conteúdo da skill, não solicite senhas e só confirme a instalação se conseguir verificá-la.";
  void copyPanelText(request, "Pedido copiado. Abra a plataforma e cole em uma conversa.");
});
document.querySelector("#copy-link").addEventListener("click", () =>
  void copyPanelText(location.href, "Link deste painel copiado."));
function closePanel() {
  if (Object.hasOwn(routes, location.hash)) {
    history.replaceState(null, "", location.pathname + location.search + "#plataformas");
  }
  platformDialog.close();
  lastPlatform?.focus({preventScroll:true});
}
platformDialog.querySelector(".dialog-close").addEventListener("click", closePanel);
platformDialog.addEventListener("cancel", (event) => { event.preventDefault(); closePanel(); });
platformDialog.addEventListener("click", (event) => { if (event.target === platformDialog) closePanel(); });
addEventListener("hashchange", renderPanel);
renderPanel();
