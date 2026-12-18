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
const routes = Object.freeze({
  "#mestre-chatgpt": {family:"chatgpt"},
  "#mestre-claude": {family:"claude"},
  "#mestre-chatgpt-chat": {family:"chatgpt", name:"ChatGPT", home:"https://chatgpt.com/", plugins:"https://chatgpt.com/plugins", file:"mestre-gerador-de-prompts-0.3.0-alpha.1.zip"},
  "#mestre-claude-chat": {family:"claude", name:"Claude", home:"https://claude.ai/new", plugins:"https://claude.ai/plugins", file:"mestre-gerador-de-prompts-0.3.0-alpha.1-claude.zip"},
  "#mestre-codex": {family:"chatgpt", name:"Codex no computador", file:"mestre-gerador-de-prompts-kit.zip", local:true},
  "#mestre-claude-code": {family:"claude", name:"Claude Code no computador", file:"mestre-gerador-de-prompts-kit.zip", local:true}
});
const guideURL = "https://tl-mktplace.vercel.app/instalar-mestre.md";
const universalRequest = "Instale o Mestre Gerador de Prompts neste ambiente seguindo o guia oficial: https://tl-mktplace.vercel.app/instalar-mestre.md";
const quickSteps = platformDialog.querySelector(".quick-steps");
const advanced = platformDialog.querySelector(".more-install");
let lastPlatform;
function renderPanel() {
  const route = Object.hasOwn(routes, location.hash) ? routes[location.hash] : null;
  if (!route) {
    if (platformDialog.open) platformDialog.close();
    return;
  }
  const familyHash = "#mestre-" + route.family;
  for (const link of platformDialog.querySelectorAll(".platform")) {
    const active = link.hash === familyHash || link.hash === location.hash;
    if (active) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
  for (const set of platformDialog.querySelectorAll(".env-choices")) set.hidden = set.dataset.family !== route.family;
  quickSteps.hidden = !route.name;
  advanced.hidden = !route.name;
  document.querySelector("#env-hint").hidden = Boolean(route.name);
  if (route.name) {
    platformHome.textContent = route.name;
    if (route.home) platformHome.href = route.home;
    else platformHome.removeAttribute("href");
    document.querySelector("#platform-step").textContent = "Abra";
    platformPlugins.href = route.plugins || guideURL;
    platformPlugins.textContent = route.local ? "Ver instruções locais" : "Abrir Plugins";
    document.querySelector("#install-fallback").textContent = route.local
      ? "Use o kit apenas se a instalação assistida não estiver disponível."
      : "Se sua conta oferecer upload de plugins, use o pacote oficial sem descompactar.";
    platformDownload.href = "downloads/" + route.file;
  } else {
    platformHome.removeAttribute("href");
    platformDownload.removeAttribute("href");
  }
  advanced.open = false;
  panelStatus.textContent = "";
  copyFallback.hidden = true;
  if (!platformDialog.open) {
    lastPlatform = document.querySelector('#plataformas [href="' + familyHash + '"]');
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
document.querySelector("#copy-setup").addEventListener("click", () =>
  void copyPanelText(universalRequest, "Copiado. Cole na sessão em que quer usar o Mestre."));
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
