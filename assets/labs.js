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

const filters = document.querySelector("#lab-filters");
if (filters) {
  const controls = [...filters.querySelectorAll("button[data-filter]")];
  const cards = [...document.querySelectorAll(".discovery-card[data-category]")];
  const count = document.querySelector("#lab-count");
  filters.hidden = false;
  for (const control of controls) control.addEventListener("click", () => {
    const wanted = control.dataset.filter;
    let visible = 0;
    for (const card of cards) {
      card.hidden = wanted !== "all" && card.dataset.category !== wanted;
      if (!card.hidden) visible++;
    }
    for (const button of controls) button.setAttribute("aria-pressed", String(button === control));
    if (count) count.textContent = visible === 1 ? "1 recurso disponível" : visible + " recursos disponíveis";
  });
}

// Same direct contact flow and public business destination as techlemonade.org.
const contactWhatsApp = document.querySelector("#tl-contact-whatsapp");
if (contactWhatsApp) {
  contactWhatsApp.hidden = false;
  contactWhatsApp.addEventListener("click", () => {
    const number = [32,36,38,32,32,34,38,46,46,34,47,34,34].map(n => String.fromCharCode(n ^ 23)).reverse().join("");
    const message = "Olá! Vim pelo Lemonade Labs e quero conversar sobre IA na minha empresa.";
    const tab = window.open("https://wa.me/" + number + "?text=" + encodeURIComponent(message), "_blank", "noopener,noreferrer");
    if (tab) tab.opener = null;
  });
}

const labCopy = document.querySelector("[data-lab-copy]");
const labPrompt = document.querySelector(".lab-install-prompt");
const labStatus = document.querySelector(".lab-install-status");
if (labCopy && labPrompt && labStatus) {
  labPrompt.hidden = true;
  labCopy.hidden = false;
  labCopy.addEventListener("click", async () => {
    const prompt = labPrompt.value.trim();
    try {
      await navigator.clipboard.writeText(prompt);
      labPrompt.hidden = true;
      labStatus.textContent = "Copiado. Cole na sessão em que quer usar o Lemonade Plugin Lab.";
    } catch {
      labPrompt.hidden = false;
      labPrompt.focus();
      labPrompt.select();
      try {
        if (document.execCommand("copy")) {
          labPrompt.hidden = true;
          labCopy.focus();
          labStatus.textContent = "Copiado.";
          return;
        }
      } catch {}
      labStatus.textContent = "Copie o texto selecionado.";
    }
  });
}
const labManual = document.getElementById("instalar-plugin-lab");
function openLabManual() { if (labManual && location.hash === "#instalar-plugin-lab") labManual.open = true; }
addEventListener("hashchange", openLabManual);
openLabManual();

for (const trigger of document.querySelectorAll("[data-copy]")) {
  const source = document.getElementById(trigger.dataset.copy);
  const feedback = trigger.nextElementSibling;
  if (!source || !navigator.clipboard?.writeText) continue;
  trigger.hidden = false;
  trigger.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(source.textContent);
      feedback.textContent = "Copiado.";
    } catch {
      feedback.textContent = "Selecione o texto acima para copiar.";
    }
  });
}

// Comparações lado a lado: sem JavaScript, os dois lados ficam visíveis.
for (const box of document.querySelectorAll("[data-flip]")) {
  const seg = box.querySelector(".seg");
  const show = side => {
    box.dataset.state = side;
    for (const b of seg.children) b.setAttribute("aria-pressed", String(b.dataset.to === side));
    for (const part of box.querySelectorAll("[data-side]")) {
      if (part.classList.contains("ghost")) part.setAttribute("aria-hidden", String(side !== "b"));
      else part.hidden = part.dataset.side !== side;
    }
  };
  seg.hidden = false;
  seg.addEventListener("click", event => {
    const target = event.target.closest("button");
    if (target) show(target.dataset.to);
  });
  show("a");
}

const finder = document.querySelector("#finder");
if (finder) {
  const search = document.querySelector("#tool-search");
  const result = document.querySelector("#tool-status");
  const chips = [...finder.querySelectorAll("button[data-cat]")];
  const tiles = [...document.querySelectorAll("#tiles .tile[data-cat]")];
  const plain = text => text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const labels = new Map(chips.map(chip => [chip.dataset.cat, chip.textContent]));
  let wanted = "all";
  const clearPick = () => tiles.forEach(tile => tile.classList.remove("picked"));
  const apply = () => {
    const words = plain(search.value).split(/\s+/).filter(Boolean);
    let visible = 0;
    clearPick();
    for (const tile of tiles) {
      const text = plain(tile.textContent + " " + labels.get(tile.dataset.cat));
      tile.hidden = (wanted !== "all" && tile.dataset.cat !== wanted) || !words.every(word => text.includes(word));
      if (!tile.hidden) visible++;
    }
    for (const chip of chips) chip.setAttribute("aria-pressed", String(chip.dataset.cat === wanted));
    result.textContent = visible === 0 ? "Nada por aqui com esse filtro. Tente outra palavra ou veja todas."
      : wanted === "all" && !words.length ? "" : visible === 1 ? "1 resultado" : visible + " resultados";
  };
  finder.hidden = false;
  search.addEventListener("input", apply);
  for (const chip of chips) chip.addEventListener("click", () => { wanted = chip.dataset.cat; apply(); });
  let last;
  document.querySelector("#tool-draw").addEventListener("click", () => {
    let pool = tiles.filter(tile => !tile.hidden);
    if (pool.length > 1) pool = pool.filter(tile => tile !== last);
    if (!pool.length) return;
    last = pool[Math.floor(Math.random() * pool.length)];
    clearPick();
    last.classList.add("picked");
    last.scrollIntoView({block:"nearest"});
    result.textContent = "Que tal conhecer: " + last.querySelector("strong").textContent + "?";
  });
}

// Destaca no menu a área que está na tela.
const menu = document.querySelector("header nav");
if (menu && "IntersectionObserver" in window) {
  const links = new Map([...menu.querySelectorAll("a")].map(link => [link.hash.slice(1), link]));
  const owner = {"ferramenta":"catalogo", "lemonade-plugin-lab":"catalogo", "auditoria":"catalogo"};
  const mark = id => {
    const current = links.get(owner[id] || id);
    for (const link of links.values()) {
      if (link === current) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
    if (current && menu.scrollWidth > menu.clientWidth) menu.scrollTo({left: current.offsetLeft - menu.clientWidth / 2 + current.offsetWidth / 2});
  };
  const watcher = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) mark(entry.target.id);
  }, {rootMargin: "-35% 0px -60% 0px"});
  for (const section of document.querySelectorAll("main > section")) watcher.observe(section);
}
