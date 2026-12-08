// Kitsune — capture automatique des pages visitées pendant une session d'enquête.
// Chaque page chargée est envoyée, sous forme d'un fichier JSON (adresse, titre, date, HTML affiché,
// capture PNG de la zone visible), dans Downloads/kitsune-auto/ ; Kitsune la verse ensuite aux preuves.
// Capture défilante (Alt+Maj+D) : toutes les vues d'une page longue, assemblées par Kitsune en une image.
"use strict";
const DOSSIER = "kitsune-auto";
const DELAI_MS = 2500;          // laisse la page finir de s'afficher
let actif = true;
const vus = new Set();          // empreintes déjà enregistrées (pas de doublon)
const minuteries = new Map();

function badge() {
  browser.browserAction.setBadgeText({ text: actif ? "REC" : "II" });
  browser.browserAction.setBadgeBackgroundColor({ color: actif ? "#c0392b" : "#566573" });
  browser.browserAction.setTitle({ title: actif
    ? "Kitsune : capture automatique ACTIVE — cliquer pour suspendre (Alt+Maj+K : capturer maintenant)"
    : "Kitsune : capture automatique SUSPENDUE — cliquer pour reprendre" });
}

function eligible(url) {
  return /^https?:\/\//i.test(url || "") && !/^https?:\/\/(127\.0\.0\.1|localhost)([:\/]|$)/i.test(url);
}

async function empreinte(texte) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(texte));
  return Array.from(new Uint8Array(b), x => x.toString(16).padStart(2, "0")).join("");
}

async function capturer(tabId, force) {
  if (!actif && !force) return;
  let tab;
  try { tab = await browser.tabs.get(tabId); } catch (e) { return; }
  if (!eligible(tab.url)) return;
  let res;
  try {
    res = await browser.tabs.executeScript(tabId, {
      code: "[document.documentElement ? document.documentElement.outerHTML : '', document.title, location.href]",
      runAt: "document_idle" });
  } catch (e) { return; }
  const [html, titre, url] = (res && res[0]) || [];
  if (!html || !eligible(url)) return;
  const h = await empreinte(url + "\n" + html);
  if (vus.has(h)) return;
  vus.add(h);
  let image = "";
  if (tab.active) {
    try { image = await browser.tabs.captureVisibleTab(tab.windowId, { format: "png" }); } catch (e) { image = ""; }
  }
  const donnees = { version: 1, url, titre, date: new Date().toISOString(), declenchement: force ? "manuel" : "automatique", html, image };
  await enregistrer(donnees, tabId);
}

async function enregistrer(donnees, tabId) {
  const lien = URL.createObjectURL(new Blob([JSON.stringify(donnees)], { type: "application/json" }));
  try {
    const id = await browser.downloads.download({ url: lien, filename: `${DOSSIER}/${Date.now()}_${tabId}.json`,
                                                  saveAs: false, conflictAction: "uniquify" });
    const fin = d => {
      if (d.id !== id || !d.state || d.state.current === "in_progress") return;
      browser.downloads.onChanged.removeListener(fin);
      URL.revokeObjectURL(lien);
      browser.downloads.erase({ id });          // n'encombre pas la liste des téléchargements
    };
    browser.downloads.onChanged.addListener(fin);
  } catch (e) { URL.revokeObjectURL(lien); }
}

// Capture défilante (Alt+Maj+D ou clic droit) : fait défiler la page écran par écran et enregistre chaque vue ;
// Kitsune les assemble en une image longue. Un second appui arrête le défilement (fils sans fin des réseaux sociaux).
const MAX_ECRANS = 40, PAUSE_MS = 1500;
let defilementEnCours = null;
const attendre = ms => new Promise(r => setTimeout(r, ms));
async function executer(tabId, code) {
  const r = await browser.tabs.executeScript(tabId, { code });
  return r && r[0];
}
async function defiler(tabId) {
  if (defilementEnCours !== null) { defilementEnCours = null; return; }   // second appui : arrêt
  let tab;
  try { tab = await browser.tabs.get(tabId); } catch (e) { return; }
  if (!eligible(tab.url)) return;
  defilementEnCours = tabId;
  const vues = [];
  let dernierY = -1, immobile = 0;
  try {
    await executer(tabId, "window.scrollTo(0, 0)");
    await attendre(PAUSE_MS);
    for (let i = 0; i < MAX_ECRANS && defilementEnCours === tabId; i++) {
      browser.browserAction.setBadgeText({ text: String(i + 1) });
      const [y, vh, ratio] = await executer(tabId, "[window.scrollY, window.innerHeight, window.devicePixelRatio || 1]");
      if (y === dernierY) { if (++immobile >= 2) break; } else { immobile = 0; dernierY = y;
        const image = await browser.tabs.captureVisibleTab(tab.windowId, { format: "png" });
        vues.push({ image, y, ratio }); }
      await executer(tabId, `window.scrollBy(0, ${0.85} * window.innerHeight)`);
      await attendre(PAUSE_MS);                        // laisse charger la suite du fil
    }
    const [html, titre, url, texte] = await executer(tabId,
      "[document.documentElement.outerHTML, document.title, location.href, document.body ? document.body.innerText : '']");
    if (vues.length) await enregistrer({ version: 2, url, titre, date: new Date().toISOString(), declenchement: "defilement",
                                         html, texte, image: "", vues }, tabId);
  } catch (e) { /* page protégée ou fermée pendant le défilement */ }
  defilementEnCours = null;
  badge();
}
browser.menus.create({ id: "kitsune-defiler", title: "Kitsune : capture défilante de la page (Alt+Maj+D)", contexts: ["page"] });
browser.menus.onClicked.addListener((info, tab) => { if (info.menuItemId === "kitsune-defiler" && tab) defiler(tab.id); });

function programmer(tabId) {
  clearTimeout(minuteries.get(tabId));
  minuteries.set(tabId, setTimeout(() => { minuteries.delete(tabId); capturer(tabId, false); }, DELAI_MS));
}

// Mode flou (si l'enquête l'a activé) : Alt+Maj+F révèle ou refloute les images de toutes les pages.
let net = false;
function appliquerFlou(tabId) {
  browser.tabs.executeScript(tabId, { code: `document.documentElement.toggleAttribute("data-kitsune-net", ${net})`,
                                      runAt: "document_start" }).catch(() => {});
}
browser.tabs.onUpdated.addListener((tabId, info, tab) => {
  if (net && (info.status === "loading" || info.status === "complete")) appliquerFlou(tabId);
  // chargement terminé, ou changement d'adresse dans une application d'une seule page (réseaux sociaux)
  if (info.status === "complete" || (info.url && tab.status === "complete")) programmer(tabId);
});
browser.tabs.onRemoved.addListener(tabId => { clearTimeout(minuteries.get(tabId)); minuteries.delete(tabId); });
browser.browserAction.onClicked.addListener(() => { actif = !actif; badge(); });
browser.commands.onCommand.addListener(async cmd => {
  if (cmd === "flou") {
    net = !net;
    for (const t of await browser.tabs.query({})) appliquerFlou(t.id);
    return;
  }
  const [tab] = await browser.tabs.query({ active: true, currentWindow: true });
  if (!tab) return;
  if (cmd === "defiler") return defiler(tab.id);
  if (cmd === "capturer") capturer(tab.id, true);
});
badge();
