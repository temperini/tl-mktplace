const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const {join} = require("node:path");

const html = fs.readFileSync(join(__dirname, "../docs/Guia-UAPA.html"), "utf8");
const buttons = [...html.matchAll(/data-platform="([^"]+)"/g)].map(match => ({
  dataset: {platform:match[1]}, attributes:{}, listeners:{},
  addEventListener(type, action) { this.listeners[type]=action; },
  setAttribute(key,value) { this.attributes[key]=value; }
}));
const elements = {};
const document = {
  querySelectorAll() { return buttons; },
  querySelector(selector) { return elements[selector] ??= {}; }
};
vm.runInNewContext(html.match(/<script>([\s\S]+)<\/script>/)[1],{document});
assert.equal(buttons.length,6);
const destinations = {
  work:"OPENAI", chatgpt:"OPENAI",codex:"CODEX",
  claude:"CLAUDE",cowork:"CLAUDE","claude-code":"CLAUDE"
};
for (const button of buttons) {
  button.listeners.click();
  const id=button.dataset.platform;
  const suffix=destinations[id];
  assert.ok(elements["#package"].href.endsWith(`-${suffix}.zip`));
  assert.equal(elements["#command-box"].hidden,!["codex","claude-code"].includes(id));
  assert.equal(button.attributes["aria-pressed"],"true");
  assert.equal(buttons.filter(item=>item.attributes["aria-pressed"]==="true").length,1);
}
assert.match(html, /data:image\/png;base64,[A-Za-z0-9+/=]+/);
assert.match(html, /aria-live="polite"/);
assert.match(html, /name="viewport"/);
assert.match(html, /@media\(max-width:650px\)/);
console.log("6 seleções de plataforma, mapeamento de links, comandos e atributos de acessibilidade verificados em Node.");
