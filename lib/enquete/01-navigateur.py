# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — navigateur d'enquête, tableau de bord, modèles
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- navigateur
def binaire_firefox():
    for b in ("firefox-esr", "firefox"):
        if shutil.which(b):
            return b
    return None


def utiliser_firejail():
    v = CFG.get("firejail", "auto")
    if v == "auto":
        return shutil.which("firejail") is not None
    return bool(v)


def md_vers_html(texte):
    """Conversion minimale du markdown des guides (titres, listes, cases à cocher)."""
    out, liste, table = [], False, []

    def vider_table():
        if not table:
            return
        rangs = [r for r in table if not re.match(r"^\|[\s:|-]+\|$", r)]
        out.append("<table>")
        for i, r in enumerate(rangs):
            cellules = [html.escape(c.strip()) for c in r.strip("|").split("|")]
            balise = "th" if i == 0 else "td"
            out.append("<tr>" + "".join(f"<{balise}>{c}</{balise}>" for c in cellules) + "</tr>")
        out.append("</table>")
        table.clear()

    for ligne in texte.splitlines():
        l = ligne.rstrip()
        if l.startswith("|"):
            table.append(l)
            continue
        vider_table()
        m_case = re.match(r"^\s*- \[ \]\s*(.*)", l)
        m_li = re.match(r"^\s*(?:- |\d+\. )(.*)", l)
        if m_case or m_li:
            if not liste:
                out.append("<ul>")
                liste = True
            contenu = html.escape((m_case or m_li).group(1))
            contenu = re.sub(r"`([^`]+)`", r"<code>\1</code>", contenu)
            out.append(f"<li><label><input type='checkbox'> {contenu}</label></li>" if m_case else f"<li>{contenu}</li>")
            continue
        if liste:
            out.append("</ul>")
            liste = False
        if l.startswith("# "):
            out.append(f"<h2>{html.escape(l[2:])}</h2>")
        elif l.startswith("## "):
            out.append(f"<h3>{html.escape(l[3:])}</h3>")
        elif l.startswith("> "):
            out.append(f"<blockquote>{html.escape(l[2:])}</blockquote>")
        elif l.strip():
            p = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(l))
            p = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", p)
            out.append(f"<p>{p}</p>")
    vider_table()
    if liste:
        out.append("</ul>")
    return "\n".join(out)


def charger_json(chemin, defaut):
    try:
        return json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return defaut


def logo_html(taille=34):
    """Logo Kitsune intégré (data URI) s'il est présent dans branding/."""
    f = WS_HOME / "branding" / "logo-96.png"
    if not f.is_file():
        return ""
    b64 = base64.b64encode(f.read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b64}" alt="" style="height:{taille}px;vertical-align:middle;margin-right:10px">'


def comptes_persona_html(meta):
    try:
        if not meta.get("persona_id") or personas_verrouille():
            return "—"
        p = trouver_persona(charger_personas(), meta["persona_id"])
    except (ErreurPersona, OSError, json.JSONDecodeError):
        return "—"
    if not p or not p["comptes"]:
        return "aucun enregistré"
    return "<br>".join(html.escape(f"{c['plateforme']} : {c.get('identifiant') or '?'}"
                                   + (f" ({STATUTS_COMPTE.get(c['statut'], c['statut'])})" if c["statut"] != "actif" else ""))
                       for c in p["comptes"] if c["statut"] != "grille") + "<br><small>Mots de passe : KeePassXC</small>"


def tableau_de_bord(d, meta, attendu=None):
    c = meta["couleur_hex"]
    attendu_js = json.dumps(attendu or {}, ensure_ascii=False).replace("</", "<\\/")
    ressources = charger_json(WS_HOME / "firefox" / "ressources.json", {})
    recherches = charger_json(WS_HOME / "firefox" / "recherches.json", {})
    pistes = [{"type": s["type"], "valeur": s["valeur"], "statut": s["statut"]} for s in selecteurs(d)
              if s["statut"] != "ecarte"]
    donnees = json.dumps({"recherches": recherches, "pistes": pistes, "type": meta["type"]},
                         ensure_ascii=False).replace("</", "<\\/")
    blocs = []
    for cat, liens in ressources.items():
        items = "".join(f"<li><a href='{html.escape(u)}'>{html.escape(n)}</a></li>" for n, u in liens)
        blocs.append(f"<div class='carte'><h4>{html.escape(cat)}</h4><ul>{items}</ul></div>")
    guide = WS_HOME / "guides" / f"{meta['type']}.md"
    guide_html = md_vers_html(guide.read_text(encoding="utf-8")) if guide.is_file() else ""
    e = html.escape
    rappels = "".join(f"<li>{e(r)}</li>" for r in CHECKLIST_SESSION)
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Enquête {e(meta['nom'])}</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;background:#0b0c10;color:#e9e6e3;
  background-image:radial-gradient(ellipse at 85% -10%,rgba(224,38,58,.18),transparent 55%)}}
header{{background:#111318;padding:18px 28px;border-bottom:4px solid {c};display:flex;justify-content:space-between;align-items:center}}
header h1{{margin:0;font-size:22px;color:#fff}} header p{{margin:4px 0 0;color:#b9b4b0}}
.marque{{display:flex;align-items:center;white-space:nowrap;font-weight:700;letter-spacing:.35em;color:#e0263a;font-size:13px;text-shadow:0 0 12px rgba(224,38,58,.6)}}
.pastille{{display:inline-block;width:11px;height:11px;border-radius:50%;background:{c};margin-right:8px;box-shadow:0 0 8px {c}}}
main{{display:grid;grid-template-columns:minmax(320px,1fr) 2fr;gap:20px;padding:20px 28px}}
section{{background:#15171d;border:1px solid #23262e;border-radius:10px;padding:16px 20px}}
.alerte{{border-left:4px solid #e0263a;background:linear-gradient(90deg,rgba(224,38,58,.10),#15171d 40%)}}
.grille{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}}
.carte h4{{margin:0 0 6px;color:#ff5a6a;font-size:13px;text-transform:uppercase;letter-spacing:.06em}} .carte ul{{margin:0;padding-left:18px}}
a{{color:#f1ece8;text-decoration:none;border-bottom:1px dotted #6b3a40}} a:hover{{color:#ff5a6a;border-bottom-color:#ff5a6a}}
code{{background:#22252d;color:#ffb3ba;padding:1px 5px;border-radius:3px}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;margin:0}} dt{{font-weight:600;color:#b9b4b0}}
li{{margin:3px 0}} h2{{font-size:18px;color:#fff}} h3{{font-size:14px;color:#e0263a;text-transform:uppercase;letter-spacing:.08em;margin-top:0}}
table{{border-collapse:collapse;font-size:13px}} td,th{{border:1px solid #2b2e36;padding:3px 6px}}
input[type=checkbox]{{accent-color:#e0263a}}
form{{display:flex;gap:8px;flex-wrap:wrap}}
select,input[type=text]{{padding:8px;font-size:14px;background:#0f1115;color:#fff;border:1px solid #2f323b;border-radius:6px}}
input[type=text]:focus{{outline:none;border-color:#e0263a;box-shadow:0 0 0 2px rgba(224,38,58,.25)}}
input[type=text]{{flex:1;min-width:220px}}
button{{padding:8px 16px;background:#e0263a;color:#fff;border:0;border-radius:6px;font-weight:600;cursor:pointer;box-shadow:0 0 14px rgba(224,38,58,.4)}}
#resultats{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:6px;margin-top:12px}}
#resultats a{{display:block;padding:7px 10px;background:#1c1f26;border:1px solid #2b2e36;border-radius:6px}}
#resultats a:hover{{border-color:#e0263a}}
.puce{{display:inline-block;margin:3px;padding:2px 9px;border-radius:10px;background:#22252d;border:1px solid #33363f;cursor:pointer;font-size:13px}}
.puce.explore{{border-color:#2e7d4f;color:#9fe0b8}} .puce.a_explorer{{border-color:#e0263a;color:#ffb3ba}}
footer{{color:#6f6a66!important}}
</style></head><body>
<header><div><h1><span class="pastille"></span>Enquête : {e(meta['nom'])}</h1>
<p>{e(TYPES.get(meta['type'], meta['type']))} — persona : <b>{e(meta.get('persona') or 'aucune')}</b>
— sortie prévue : <b>{e(meta.get('pays') or 'non contrôlée')}</b></p></div><div class="marque">{logo_html(44)}KITSUNE</div></header>
<main>
<div>
<section id="empreinte" class="alerte"><h3>Contrôle d'empreinte</h3><div id="emp">Vérification…</div></section>
<section class="alerte"><h3>Avant chaque recherche</h3><ul>{rappels}</ul></section>
<section><h3>Fiche</h3><dl>
<dt>Créée le</dt><dd>{e(meta['cree_le'])}</dd>
<dt>Empreinte</dt><dd>{e(meta['empreinte'])}</dd>
<dt>VPN dédié</dt><dd>{e(meta.get('vpn') or 'quelconque')}</dd>
<dt>Comptes persona</dt><dd>{comptes_persona_html(meta)}</dd>
<dt>Objet</dt><dd>{e(meta.get('description') or '—')}</dd>
</dl><p>Téléchargements → dossier <code>navigateur/Downloads</code> de l'enquête.
Puis : <code>enquete preuve FICHIER --source URL</code></p></section>
<section>{guide_html}</section>
</div>
<div>
<section><h3>Lanceur de recherches</h3>
<form id="f"><select id="t"></select><input type="text" id="q" placeholder="Valeur à rechercher (pseudo, e-mail, domaine…)">
<button>Générer</button></form>
<div id="pistes"></div><div id="resultats"></div>
<p style="font-size:12.5px;color:#d9d4cf;background:#2a1215;border-left:3px solid #c8102e;padding:6px 10px">Ces liens servent aux recherches <b>à la main</b>.
Pour lancer <b>automatiquement</b> les outils installés (Sherlock, Maigret, Blackbird, Holehe, h8mail…) : interface Kitsune → onglet <b>Pistes</b> → bouton
<b>Scanner</b> sur la piste (ou <code>enquete scan pseudo VALEUR</code>). Les résultats sont versés aux preuves.</p>
<p style="font-size:12px;color:#8a8580">Les liens s'ouvrent dans CE profil d'enquête. Rien n'est envoyé tant que vous ne cliquez pas.
Liste éditable : <code>/opt/kitsune/firefox/recherches.json</code></p></section>
<section style="margin-top:20px"><h3>Ressources</h3><div class="grille">{''.join(blocs)}</div></section>
</div>
</main>
<footer style="padding:0 28px 20px;color:#888;font-size:12px">Kitsune — outil enquete {VERSION}</footer>
<script>
/* Contrôle d'empreinte : ce que ce navigateur montre réellement aux sites, comparé à ce que l'enquête prévoit. */
(function () {{
  const A = {attendu_js}, z = document.getElementById('emp');
  if (!A.fuseau) {{ document.getElementById('empreinte').remove(); return; }}
  const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '?', lang = navigator.language || '?';
  const utc = ['UTC', 'Etc/UTC', 'Etc/GMT', 'GMT', 'Atlantic/Reykjavik'];
  const rtc = typeof RTCPeerConnection !== 'undefined' || typeof webkitRTCPeerConnection !== 'undefined';
  let decal = null;
  try {{ const d0 = new Date(), loc = new Date(d0.toLocaleString('en-US', {{ timeZone: tz }})), u = new Date(d0.toLocaleString('en-US', {{ timeZone: 'UTC' }}));
        decal = Math.round((u - loc) / 60000) === d0.getTimezoneOffset(); }} catch (e) {{}}
  const L = [
    ['Fuseau horaire', tz, A.fuseau, tz === A.fuseau || (A.fuseau === 'UTC' && utc.includes(tz))],
    ['Langue', lang, A.langue, lang.toLowerCase() === A.langue.toLowerCase() || lang.toLowerCase().split('-')[0] === A.langue.toLowerCase() ],
    ['WebRTC (peut révéler la vraie adresse IP)', rtc ? 'actif' : 'désactivé', 'désactivé', !rtc],
    ['Heure de la page cohérente avec le fuseau', decal === null ? '?' : (decal ? 'oui' : 'non'), 'oui', decal !== false],
  ];
  const ko = L.filter(x => !x[3]);
  z.innerHTML = (ko.length ? '<p style="color:#ff8a8a;font-weight:700">Incohérence : un site peut voir que ce navigateur ne correspond pas à la persona ou au pays de sortie. Fermez la session et vérifiez les réglages de l’enquête.</p>'
                           : '<p style="color:#7fe0a5;font-weight:700">Cohérent avec les réglages de l’enquête (' + A.mode + ').</p>')
    + '<table>' + L.map(x => '<tr><td>' + x[0] + '</td><td><b>' + x[1] + '</b></td><td style="color:' + (x[3] ? '#7fe0a5' : '#ff8a8a') + '">' + (x[3] ? '✓' : '✗ attendu : ' + x[2]) + '</td></tr>').join('') + '</table>'
    + '<p style="font-size:12px;color:#8a8580">Vu aussi par les sites : ' + navigator.userAgent.replace(/[<>]/g, '') + ' · écran ' + screen.width + '×' + screen.height
    + '. Test approfondi (ouvre un site externe) : <a href="https://coveryourtracks.eff.org/" target="_blank" rel="noreferrer">Cover Your Tracks</a>, <a href="https://browserleaks.com/" target="_blank" rel="noreferrer">BrowserLeaks</a>.</p>';
}})();
const D = {donnees};
const t = document.getElementById('t'), q = document.getElementById('q'), r = document.getElementById('resultats');
Object.keys(D.recherches).forEach(k => {{ const o = document.createElement('option'); o.value = o.textContent = k; t.appendChild(o); }});
if (D.recherches[D.type]) t.value = D.type;
function generer() {{
  r.innerHTML = '';
  const v = q.value.trim(); if (!v) return;
  (D.recherches[t.value] || []).forEach(([nom, modele]) => {{
    const a = document.createElement('a');
    a.href = modele.split('{{q}}').join(encodeURIComponent(v));
    a.textContent = nom; a.target = '_blank'; a.rel = 'noreferrer';
    r.appendChild(a);
  }});
}}
document.getElementById('f').addEventListener('submit', ev => {{ ev.preventDefault(); generer(); }});
const p = document.getElementById('pistes');
if (D.pistes.length) p.append('Pistes de l\\'enquête : ');
D.pistes.forEach(s => {{
  const b = document.createElement('span'); b.className = 'puce ' + s.statut;
  b.textContent = s.type + ' : ' + s.valeur; b.title = s.statut;
  b.onclick = () => {{ if (D.recherches[s.type]) t.value = s.type; q.value = s.valeur; generer(); }};
  p.appendChild(b);
}});
</script>
</body></html>
"""


# Langue et fuseau « naturels » par pays de sortie (empreinte « pays ») : (fuseau, langues acceptées)
PAYS_LOCALE = {
    "FR": ("Europe/Paris", "fr-FR, fr"), "BE": ("Europe/Brussels", "fr-BE, fr, nl"), "CH": ("Europe/Zurich", "de-CH, de, fr"),
    "LU": ("Europe/Luxembourg", "fr-LU, fr, de"), "MC": ("Europe/Monaco", "fr-MC, fr"), "DE": ("Europe/Berlin", "de-DE, de"),
    "AT": ("Europe/Vienna", "de-AT, de"), "NL": ("Europe/Amsterdam", "nl-NL, nl"), "GB": ("Europe/London", "en-GB, en"),
    "IE": ("Europe/Dublin", "en-IE, en"), "ES": ("Europe/Madrid", "es-ES, es"), "PT": ("Europe/Lisbon", "pt-PT, pt"),
    "IT": ("Europe/Rome", "it-IT, it"), "DK": ("Europe/Copenhagen", "da-DK, da"), "SE": ("Europe/Stockholm", "sv-SE, sv"),
    "NO": ("Europe/Oslo", "nb-NO, nb, no"), "FI": ("Europe/Helsinki", "fi-FI, fi"), "IS": ("Atlantic/Reykjavik", "is-IS, is"),
    "PL": ("Europe/Warsaw", "pl-PL, pl"), "CZ": ("Europe/Prague", "cs-CZ, cs"), "SK": ("Europe/Bratislava", "sk-SK, sk"),
    "HU": ("Europe/Budapest", "hu-HU, hu"), "RO": ("Europe/Bucharest", "ro-RO, ro"), "BG": ("Europe/Sofia", "bg-BG, bg"),
    "GR": ("Europe/Athens", "el-GR, el"), "HR": ("Europe/Zagreb", "hr-HR, hr"), "SI": ("Europe/Ljubljana", "sl-SI, sl"),
    "RS": ("Europe/Belgrade", "sr-RS, sr"), "EE": ("Europe/Tallinn", "et-EE, et"), "LV": ("Europe/Riga", "lv-LV, lv"),
    "LT": ("Europe/Vilnius", "lt-LT, lt"), "UA": ("Europe/Kyiv", "uk-UA, uk"), "MD": ("Europe/Chisinau", "ro-MD, ro"),
    "TR": ("Europe/Istanbul", "tr-TR, tr"), "CY": ("Asia/Nicosia", "el-CY, el"), "MT": ("Europe/Malta", "en-MT, mt, en"),
    "IL": ("Asia/Jerusalem", "he-IL, he"), "AE": ("Asia/Dubai", "ar-AE, ar"), "SA": ("Asia/Riyadh", "ar-SA, ar"),
    "EG": ("Africa/Cairo", "ar-EG, ar"), "MA": ("Africa/Casablanca", "fr-MA, fr, ar"), "TN": ("Africa/Tunis", "fr-TN, fr, ar"),
    "DZ": ("Africa/Algiers", "fr-DZ, fr, ar"), "SN": ("Africa/Dakar", "fr-SN, fr"), "CI": ("Africa/Abidjan", "fr-CI, fr"),
    "ZA": ("Africa/Johannesburg", "en-ZA, en"), "NG": ("Africa/Lagos", "en-NG, en"), "KE": ("Africa/Nairobi", "en-KE, en, sw"),
    "US": ("America/New_York", "en-US, en"), "CA": ("America/Toronto", "en-CA, en, fr-CA"), "MX": ("America/Mexico_City", "es-MX, es"),
    "BR": ("America/Sao_Paulo", "pt-BR, pt"), "AR": ("America/Argentina/Buenos_Aires", "es-AR, es"), "CL": ("America/Santiago", "es-CL, es"),
    "CO": ("America/Bogota", "es-CO, es"), "PE": ("America/Lima", "es-PE, es"), "JP": ("Asia/Tokyo", "ja-JP, ja"),
    "KR": ("Asia/Seoul", "ko-KR, ko"), "TW": ("Asia/Taipei", "zh-TW, zh"), "HK": ("Asia/Hong_Kong", "zh-HK, zh, en"),
    "SG": ("Asia/Singapore", "en-SG, en"), "IN": ("Asia/Kolkata", "en-IN, en, hi"), "TH": ("Asia/Bangkok", "th-TH, th"),
    "VN": ("Asia/Ho_Chi_Minh", "vi-VN, vi"), "ID": ("Asia/Jakarta", "id-ID, id"), "MY": ("Asia/Kuala_Lumpur", "ms-MY, ms, en"),
    "PH": ("Asia/Manila", "en-PH, en"), "AU": ("Australia/Sydney", "en-AU, en"), "NZ": ("Pacific/Auckland", "en-NZ, en"),
}


def locale_navigateur(meta, reseau=None):
    """(fuseau, langues acceptées, explication) selon le mode d'empreinte de l'enquête."""
    mode = meta.get("empreinte") or "uniforme"
    if meta.get("sortie") == "tor":
        return "UTC", "en-US, en", "uniforme (sortie Tor : ne pas se distinguer des autres utilisateurs de Tor)"
    if mode == "persona":
        return meta.get("fuseau") or "UTC", meta.get("langue") or "en-US", "langue et fuseau de la persona"
    if mode == "pays":
        pays = ((reseau or {}).get("pays") or meta.get("pays") or "").upper()
        fuseau_pays, langues = PAYS_LOCALE.get(pays, (None, None))
        fuseau = (reseau or {}).get("fuseau") or fuseau_pays
        if fuseau and langues:
            if not langues.endswith("en") and "en" not in [x.strip() for x in langues.split(",")]:
                langues += ", en-US, en"
            return fuseau, langues, f"aligné sur le pays de sortie {pays}"
        if fuseau:  # pays absent du tableau : fuseau de l'IP, anglais par défaut
            return fuseau, "en-US, en", f"fuseau de l'IP de sortie ({pays or '?'}), langue anglaise"
        return "UTC", "en-US, en", "pays de sortie inconnu : UTC et anglais"
    return "UTC", "en-US, en", "uniforme (protection anti-pistage maximale)"


EXT_CAPTURE_ID = "capture@kitsune.local"
DOSSIER_AUTO = "kitsune-auto"


def installer_extension_capture(profil, active_):
    """Extension de capture automatique, installée dans le seul profil de l'enquête (jamais ailleurs)."""
    ext = profil / "extensions"
    xpi = ext / f"{EXT_CAPTURE_ID}.xpi"
    src = WS_HOME / "firefox" / "capture"
    if not active_ or not (src / "manifest.json").is_file():
        xpi.unlink(missing_ok=True)
        return False
    import zipfile
    ext.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.iterdir()):
            if f.is_file():
                z.write(f, f.name)
    return True


PORT_TOR = 9050

# Mode flou : images et vidéos floutées (contenus choquants), révélées au survol de la souris.
# Alt+Maj+F (extension de capture) lève ou remet le flou pour toutes les pages.
CSS_FLOU = """/* Kitsune — mode flou (généré, ne pas modifier) */
:root:not([data-kitsune-net]) img, :root:not([data-kitsune-net]) video, :root:not([data-kitsune-net]) picture,
:root:not([data-kitsune-net]) canvas, :root:not([data-kitsune-net]) svg image,
:root:not([data-kitsune-net]) [style*="background-image"] {
  filter: blur(22px) grayscale(60%) !important; transition: filter .25s ease !important;
}
:root:not([data-kitsune-net]) img:hover, :root:not([data-kitsune-net]) video:hover, :root:not([data-kitsune-net]) picture:hover,
:root:not([data-kitsune-net]) canvas:hover, :root:not([data-kitsune-net]) [style*="background-image"]:hover {
  filter: none !important;
}
"""


def tor_pret(attente=0):
    """Vrai si le proxy SOCKS de Tor répond sur 127.0.0.1 (attend jusqu'à « attente » secondes)."""
    import socket
    fin = time.time() + attente
    while True:
        try:
            with socket.create_connection(("127.0.0.1", PORT_TOR), timeout=2):
                return True
        except OSError:
            if time.time() >= fin:
                return False
            time.sleep(1)


def demarrer_tor():
    if tor_pret():
        return True
    if not shutil.which("tor") and not Path("/usr/sbin/tor").exists():
        raise RuntimeError("Tor n'est pas installé (relancez sudo bash install.sh)")
    subprocess.run(["sudo", "-n", "/usr/bin/systemctl", "start", "tor"], capture_output=True, timeout=30)
    if not tor_pret(attente=30):
        raise RuntimeError("Tor ne répond pas sur 127.0.0.1:9050 (sudo systemctl status tor)")
    return True


def arreter_tor():
    subprocess.run(["sudo", "-n", "/usr/bin/systemctl", "stop", "tor"], capture_output=True, timeout=30)


def verifier_tor():
    """Interroge check.torproject.org à travers Tor : (sortie par Tor ?, IP de sortie Tor)."""
    try:
        r = subprocess.run(["curl", "-s", "--max-time", "40", "--socks5-hostname", f"127.0.0.1:{PORT_TOR}",
                            "https://check.torproject.org/api/ip"], capture_output=True, text=True, timeout=50)
        j = json.loads(r.stdout or "{}")
        return bool(j.get("IsTor")), j.get("IP")
    except (OSError, ValueError, subprocess.SubprocessError):
        return False, None


def preparer_profil(d, meta, sandbox, reseau=None, capture=False):
    nav = d / "navigateur"
    profil = nav / PROFILE_REL
    (profil / "chrome").mkdir(parents=True, exist_ok=True)
    (nav / "Downloads").mkdir(parents=True, exist_ok=True)
    # Chemins tels que Firefox les verra (dans le bac à sable, $HOME = navigateur/)
    home_vu = Path.home() if sandbox else nav
    profil_vu = home_vu / PROFILE_REL

    base = WS_HOME / "firefox" / "user.js"
    lignes = [base.read_text(encoding="utf-8") if base.is_file() else "",
              "", "// ---- Réglages propres à l'enquête (régénérés à chaque ouverture) ----"]

    def pref(k, v):
        lignes.append(f'user_pref("{k}", {json.dumps(v, ensure_ascii=False)});')

    pref("browser.startup.homepage", (profil_vu / "tableau-de-bord.html").as_uri())
    pref("browser.startup.page", 1)
    pref("browser.download.dir", str(home_vu / "Downloads"))
    pref("browser.download.folderList", 2)
    pref("browser.download.useDownloadDir", True)
    fuseau, langues, _expl = locale_navigateur(meta, reseau)
    if meta.get("sortie") == "tor":
        # Navigation par Tor (lui-même derrière le VPN) : proxy SOCKS local, résolution DNS par Tor, pas de WebRTC.
        for k, v in (("network.proxy.type", 1), ("network.proxy.socks", "127.0.0.1"), ("network.proxy.socks_port", PORT_TOR),
                     ("network.proxy.socks_version", 5), ("network.proxy.socks_remote_dns", True),
                     ("network.proxy.no_proxies_on", ""), ("network.proxy.allow_hijacking_localhost", True),
                     ("network.dns.disablePrefetch", True), ("media.peerconnection.enabled", False)):
            pref(k, v)
    if meta.get("empreinte") in ("persona", "pays") and meta.get("sortie") != "tor":
        # Pas de « resistFingerprinting » (qui impose UTC et l'anglais), mais la protection anti-empreinte
        # de Firefox reste active pour tout le reste : seuls le fuseau et la langue sont laissés « naturels ».
        pref("privacy.resistFingerprinting", False)
        pref("privacy.fingerprintingProtection", True)
        pref("privacy.fingerprintingProtection.overrides", "+AllTargets,-JSDateTimeUTC,-JSLocale")
        pref("intl.accept_languages", langues)
        pref("intl.regional_prefs.use_os_locales", False)
    else:
        pref("privacy.resistFingerprinting", True)
    if installer_extension_capture(profil, capture):
        pref("xpinstall.signatures.required", False)   # extension locale de Kitsune, non publiée
        pref("extensions.autoDisableScopes", 0)
        pref("extensions.enabledScopes", 5)   # profil + application uniquement
        pref("browser.download.alwaysOpenPanel", False)
        pref("browser.download.panel.shown", True)
    (profil / "user.js").write_text("\n".join(lignes) + "\n", encoding="utf-8")

    css = WS_HOME / "firefox" / "userChrome.css.modele"
    if css.is_file():
        t = css.read_text(encoding="utf-8")
        for k, v in {"__NOM__": meta["nom"], "__PERSONA__": meta.get("persona") or "aucune",
                     "__PAYS__": meta.get("pays") or "non contrôlée", "__COULEUR__": meta["couleur_hex"]}.items():
            t = t.replace(k, v.replace('"', "'"))
        (profil / "chrome" / "userChrome.css").write_text(t, encoding="utf-8")
    contenu = profil / "chrome" / "userContent.css"
    if meta.get("flou"):
        contenu.write_text(CSS_FLOU, encoding="utf-8")
    else:
        contenu.unlink(missing_ok=True)
    attendu = {"fuseau": fuseau, "langue": langues.split(",")[0].strip(), "mode": _expl}
    if meta.get("empreinte") not in ("persona", "pays") or meta.get("sortie") == "tor":
        attendu["langue"] = "en-US"   # resistFingerprinting impose l'anglais américain
    (profil / "tableau-de-bord.html").write_text(tableau_de_bord(d, meta, attendu), encoding="utf-8")
    return profil_vu


# --------------------------------------------------------------------------- modèles
def ecrire_modeles(d, meta):
    (d / "notes" / "notes.md").write_text(f"""# Enquête : {meta['nom']}

**Type :** {TYPES[meta['type']]}  ·  **Ouverte le :** {meta['cree_le']}

## Cadre
- Demandeur / finalité :
- Base légale / légitimité :
- Périmètre (ce qu'on cherche) :
- Hors périmètre (ce qu'on ne fait pas) :

## Point de départ (éléments connus)
-

## Pistes à explorer
- [ ]

## Hypothèses (non confirmées)
-

## Éléments confirmés
| Élément | Source (preuve) | Fiabilité (A-F / 1-6) | Date |
|---|---|---|---|
|  |  |  |  |

## Pistes abandonnées (et pourquoi)
-
""", encoding="utf-8")
    (d / "identite" / "persona.md").write_text(f"""# Persona : {meta.get('persona') or 'aucune'}

> La fiche de référence est dans le répertoire des personas (enquete persona voir, ou bouton Personas de l'interface).
> Ici : notes propres à cette enquête. Identité fictive dédiée à CETTE enquête : ne jamais la réutiliser ailleurs,
> ne jamais la relier à votre identité réelle. Mots de passe → KeePassXC, jamais ici.

| Champ | Valeur |
|---|---|
| Nom affiché | |
| Date de naissance (fictive) | |
| Ville / pays déclarés | |
| Adresse e-mail | |
| Numéro de téléphone | |
| Photo de profil (source, générée ?) | |
| Créée le | |

## Comptes
| Plateforme | Identifiant | Créé le | Statut | Remarques |
|---|---|---|---|---|
|  |  |  |  |  |

## Récit de couverture
-

## Règles
- Uniquement via `enquete ouvrir {meta['slug']}` (profil + sortie VPN prévus).
- Aucune interaction avec la cible.
""", encoding="utf-8")
    with open(d / "preuves" / "registre.csv", "w", newline="", encoding="utf-8") as h:
        csv.writer(h).writerow(REGISTRE_CHAMPS)
    ecrire_csv(d / "selecteurs.csv", SEL_CHAMPS, [])
    ecrire_csv(d / "chronologie.csv", CHRONO_CHAMPS, [])
