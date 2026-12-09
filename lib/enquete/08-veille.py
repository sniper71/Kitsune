# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — extraction des pistes, surveillance du VPN, graphe
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- extraction des pistes
PLATEFORMES = {
    "github.com", "gitlab.com", "twitter.com", "x.com", "instagram.com", "facebook.com", "tiktok.com", "reddit.com",
    "youtube.com", "linkedin.com", "t.me", "telegram.me", "twitch.tv", "medium.com", "pinterest.com", "vk.com",
    "soundcloud.com", "keybase.io", "mastodon.social", "threads.net", "snapchat.com", "discord.com", "steamcommunity.com",
    "bsky.app",
}
BRUIT_DOMAINES = ("w3.org", "schema.org", "googleapis.com", "gstatic.com", "google.com", "googletagmanager.com",
                  "google-analytics.com", "doubleclick.net", "cloudflare.com", "cloudflareinsights.com", "jsdelivr.net",
                  "unpkg.com", "gravatar.com", "fontawesome.com", "fonts.net", "bootstrapcdn.com", "jquery.com",
                  "example.com", "example.org", "example.net", "mozilla.org", "archive.org", "wikipedia.org",
                  "wikimedia.org", "apple.com", "microsoft.com", "akamaihd.net", "fbcdn.net", "cdninstagram.com",
                  "twimg.com", "ytimg.com", "ggpht.com", "githubusercontent.com", "githubassets.com")
WEBMAILS = {"gmail.com", "googlemail.com", "yahoo.com", "yahoo.fr", "outlook.com", "outlook.fr", "hotmail.com",
            "hotmail.fr", "live.com", "live.fr", "msn.com", "icloud.com", "me.com", "proton.me", "protonmail.com",
            "pm.me", "gmx.com", "gmx.fr", "orange.fr", "wanadoo.fr", "free.fr", "sfr.fr", "laposte.net", "aol.com",
            "yandex.ru", "mail.ru", "tutanota.com", "bbox.fr", "neuf.fr"}
PSEUDOS_URL = {
    "github.com": r"^/([A-Za-z0-9-]{1,39})/?$", "gitlab.com": r"^/([A-Za-z0-9._-]{2,40})/?$",
    "twitter.com": r"^/([A-Za-z0-9_]{2,15})/?$", "x.com": r"^/([A-Za-z0-9_]{2,15})/?$",
    "instagram.com": r"^/([A-Za-z0-9._]{2,30})/?$", "tiktok.com": r"^/@([A-Za-z0-9._]{2,24})/?$",
    "reddit.com": r"^/u(?:ser)?/([A-Za-z0-9_-]{3,20})/?$", "t.me": r"^/([A-Za-z0-9_]{5,32})/?$",
    "youtube.com": r"^/@([A-Za-z0-9._-]{3,30})/?$", "twitch.tv": r"^/([A-Za-z0-9_]{4,25})/?$",
    "medium.com": r"^/@([A-Za-z0-9._-]{2,40})/?$", "keybase.io": r"^/([A-Za-z0-9_]{2,16})/?$",
    "pinterest.com": r"^/([A-Za-z0-9_]{3,30})/?$", "soundcloud.com": r"^/([A-Za-z0-9_-]{3,25})/?$",
    "vk.com": r"^/([A-Za-z0-9_.]{5,32})/?$", "threads.net": r"^/@([A-Za-z0-9._]{2,30})/?$",
    "linkedin.com": r"^/in/([A-Za-z0-9-]{3,100})/?$", "facebook.com": r"^/([A-Za-z0-9.]{5,50})/?$",
    "bsky.app": r"^/profile/([A-Za-z0-9.-]{3,253})/?$",
}
CHEMINS_RESERVES = {"login", "signup", "search", "explore", "about", "home", "settings", "help", "privacy", "terms",
                    "share", "intent", "i", "hashtag", "p", "watch", "results", "feed", "notifications", "messages",
                    "features", "pricing", "topics", "orgs", "sponsors", "marketplace", "apps", "site", "legal",
                    "policies", "accounts", "web", "channel", "c", "user", "users", "r", "join", "download",
                    "contact", "blog", "status", "security", "enterprise", "team", "docs", "api", "embed", "tags"}
RE_EMAIL = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,24}\b")
RE_URL = re.compile(r"https?://[^\s\"'<>()\[\]{}|\\^`]+", re.I)
RE_TEL = re.compile(r"(?<![\w+])(?:\+\d{1,3}[ .-]?(?:\(0\)[ .-]?)?\d(?:[ .-]?\d){6,13}|0[1-9](?:[ .-]?\d{2}){4})(?![\w])")
EXT_FICHIERS = {"png", "jpg", "jpeg", "gif", "svg", "webp", "js", "css", "ico", "woff", "woff2", "json", "xml"}


def _domaine_bruit(hote):
    return any(hote == b or hote.endswith("." + b) for b in BRUIT_DOMAINES)


def _plateforme(hote):
    h = hote[4:] if hote.startswith("www.") else hote
    h = h[2:] if h.startswith("m.") else h
    return h if h in PLATEFORMES else None


def extraire_entites(dossier, contexte=None, cible=None):
    """Repère e-mails, URL, pseudos (depuis les URL de profils), téléphones et domaines dans les fichiers texte."""
    trouves = {}

    def noter(type_, valeur):
        cle = (type_, valeur.lower())
        if cle in trouves:
            trouves[cle]["occurrences"] += 1
        else:
            trouves[cle] = {"type": type_, "valeur": valeur, "occurrences": 1}

    cible = (cible or "").lower()
    for f in sorted(Path(dossier).rglob("*")):
        if not f.is_file() or f.name == "entites.json" or f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip"):
            continue
        try:
            brut = f.read_bytes()[:5_000_000].decode("utf-8", "replace")
        except OSError:
            continue
        texte = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", brut)
        texte = re.sub(r"(?s)<[^>]+>", " ", texte)
        for m in RE_EMAIL.finditer(brut):
            e = m.group(0).strip(".")
            dom = e.split("@")[1].lower()
            if dom.rsplit(".", 1)[-1] in EXT_FICHIERS or _domaine_bruit(dom) or "noreply" in e.lower():
                continue
            noter("email", e)
            if dom not in WEBMAILS and dom != cible:
                noter("domaine", dom)
        for m in RE_URL.finditer(brut):
            u = m.group(0).rstrip(".,;:!?)]}'\"")[:300]
            try:
                p = urllib.parse.urlsplit(u)
            except ValueError:
                continue
            hote = (p.hostname or "").lower()
            if not hote or _domaine_bruit(hote) or "." not in hote:
                continue
            if p.path.rsplit(".", 1)[-1].lower() in EXT_FICHIERS:
                continue
            plat = _plateforme(hote)
            mf = re.match(r"^/@([A-Za-z0-9_]{1,30})/?$", p.path)
            if mf and not plat and hote not in ("medium.com", "youtube.com", "tiktok.com"):
                noter("pseudo", f"{mf.group(1)}@{hote}")          # compte du fediverse (Mastodon…)
                noter("url", f"https://{hote}/@{mf.group(1)}")
                continue
            if plat:
                mp = re.match(PSEUDOS_URL.get(plat, r"^$"), p.path)
                if mp and mp.group(1).lower() not in CHEMINS_RESERVES:
                    noter("pseudo", mp.group(1))
                    noter("url", f"https://{plat}{p.path.rstrip('/')}")
                continue
            if contexte in ("capture", "domaine", "eml"):
                noter("url", u)
                if contexte in ("capture", "eml") or (cible and (hote == cible or hote.endswith("." + cible))):
                    noter("domaine", hote[4:] if hote.startswith("www.") else hote)
            elif contexte in ("pseudo", "email") and p.path not in ("", "/"):
                noter("url", u)
        if contexte == "domaine" and cible:
            for m in re.finditer(r"\b(?:[a-z0-9-]+\.)+" + re.escape(cible) + r"\b", texte.lower()):
                noter("domaine", m.group(0))
        for adr in adresses_crypto(texte):
            noter("crypto", adr)
        if contexte in ("capture", "domaine", None):
            for t_, v in identifiants_legaux(texte):
                noter(t_, v)
        if contexte == "eml":
            for ip in RE_IP.findall(texte):
                if _ip_publique(ip):
                    noter("ip", ip)
        if contexte in ("telephone", "capture", "eml", "media", None):
            for m in RE_TEL.finditer(texte):
                chiffres = re.sub(r"\D", "", m.group(0))
                if 9 <= len(chiffres) <= 15 and len(set(chiffres)) > 2:
                    noter("telephone", m.group(0).strip())
    return sorted(trouves.values(), key=lambda x: (x["type"], -x["occurrences"], x["valeur"].lower()))[:400]


def contexte_dossier(d, dossier):
    """Type et valeur d'un dossier de scan (exports/scans/AAAAMMJJTHHMMSSZ_type_valeur) ou de capture."""
    dossier = Path(dossier)
    if dossier.parent.name == "captures" or dossier.name in ("captures", "materiel", "preuves"):
        return "capture", None, None   # pages et documents enregistrés : tous les liens et domaines comptent
    m = re.match(r"^\d{8}T\d{6}Z_([a-z]+)_(.+)$", dossier.name)
    if not m:
        return None, None, None
    type_, sl = m.group(1), m.group(2)
    for s in selecteurs(d):
        if slug(s["valeur"])[:40] == sl:
            return type_, s["valeur"], s["id"]
    return type_, None, None


def entites_nouvelles(d, dossier):
    contexte, valeur, lien = contexte_dossier(d, dossier)
    cible = valeur if contexte == "domaine" else None
    connus = {(s["type"], s["valeur"].strip().lower()) for s in selecteurs(d)}
    ents = [e for e in extraire_entites(dossier, contexte, cible)
            if (e["type"], e["valeur"].lower()) not in connus and e["valeur"].lower() != (valeur or "").lower()]
    return ents, lien


def annoncer_entites(d, dossier):
    try:
        ents, lien = entites_nouvelles(d, dossier)
    except Exception as e:  # noqa: BLE001 — l'extraction ne doit jamais faire échouer un scan
        avert(f"Extraction des pistes impossible : {e}")
        return
    (Path(dossier) / "entites.json").write_text(json.dumps({"lien": lien, "entites": ents}, ensure_ascii=False, indent=1),
                                               encoding="utf-8")
    if not ents:
        print("  Aucune nouvelle piste détectée automatiquement.")
        return
    par_type = {}
    for e in ents:
        par_type[e["type"]] = par_type.get(e["type"], 0) + 1
    info(f"{len(ents)} piste(s) potentielle(s) détectée(s) : "
         + ", ".join(f"{n} {t}" for t, n in sorted(par_type.items())))
    rel = Path(dossier).relative_to(d)
    print(f"  Les examiner : enquete extraire {rel}   (ou onglet Scans/Preuves de l'interface)")


def cmd_extraire(a):
    d, meta = resoudre(a.enquete)
    if a.chemin:
        dossier = (d / a.chemin) if not Path(a.chemin).is_absolute() else Path(a.chemin)
    else:
        scans = sorted((d / "exports" / "scans").glob("*/")) if (d / "exports" / "scans").is_dir() else []
        if not scans:
            erreur("Aucun scan dans cette enquête.")
        dossier = scans[-1]
    dossier = dossier.resolve()
    if d.resolve() not in dossier.parents or not dossier.is_dir():
        erreur("Le dossier doit être un scan ou une capture de l'enquête.")
    ents, lien = entites_nouvelles(d, dossier)
    lien = (a.lien or lien or "").upper()
    if not ents:
        info("Aucune nouvelle piste détectée.")
        return
    tetes = ("TYPE", "VALEUR", "VU")
    rangs = [(e["type"], e["valeur"], str(e["occurrences"])) for e in ents]
    larg = [max(len(x[i]) for x in rangs + [tetes]) for i in range(3)]
    for r in [tetes] + rangs:
        print("  " + "  ".join(v.ljust(larg[i]) for i, v in enumerate(r)))
    if a.ajouter:
        types = set(a.types.split(",")) if a.types else None
        n = 0
        for e in ents:
            if types and e["type"] not in types:
                continue
            _, nouveau = ajouter_selecteur(d, e["type"] if e["type"] in SEL_TYPES else "autre", e["valeur"],
                                           source=f"extraction auto : {dossier.relative_to(d)}", lie_a=lien)
            n += nouveau
        ok(f"{n} piste(s) ajoutée(s)" + (f", liées à {lien}" if lien else "") + ".")
    else:
        print(f"\n  Tout ajouter : enquete extraire {dossier.relative_to(d)} --ajouter [--types email,pseudo]"
              + (f"  (liées à {lien})" if lien else ""))


# --------------------------------------------------------------------------- surveillance du VPN
def notifier(titre, message, urgent=False):
    if shutil.which("notify-send"):
        try:
            subprocess.run(["notify-send", "-a", "Kitsune", "-i", "kitsune", "-u", "critical" if urgent else "normal",
                            titre, message], timeout=5, capture_output=True)
        except (OSError, subprocess.SubprocessError):
            pass


FICHIER_PAUSE = STATE_DIR / "pause.json"


def verifier_pause(notifier_=True):
    """Sessions ouvertes depuis plus que le rappel de pause ; notifie une fois par palier (90, 180 min…)."""
    periode = int(CFG.get("rappel_pause_min") or 0)
    if periode <= 0:
        return []
    sessions = dict(sessions_isolees())
    act = active()
    if act:
        sessions[act["slug"]] = act
    deja = charger_json(FICHIER_PAUSE, {})
    dus, change = [], False
    for s_, x in sessions.items():
        minutes = int((time.time() - float(x.get("debut_epoch") or time.time())) // 60)
        palier = minutes // periode
        if palier < 1:
            continue
        cle = f"{s_}:{x.get('debut_epoch')}"
        dus.append({"enquete": s_, "minutes": minutes})
        if deja.get(cle, 0) < palier:
            deja[cle], change = palier, True
            if notifier_:
                notifier("Kitsune : faites une pause",
                         f"Session « {s_} » ouverte depuis {minutes // 60} h {minutes % 60:02d}. "
                         "Quelques minutes loin de l'écran : yeux, dos, et recul sur ce que vous voyez.")
    if change:
        FICHIER_PAUSE.parent.mkdir(parents=True, exist_ok=True)
        FICHIER_PAUSE.write_text(json.dumps({k: v for k, v in deja.items() if k.split(":")[0] in sessions}), encoding="utf-8")
    return dus


def cmd_pause(a):
    if a.minutes is None:
        p_ = int(CFG.get("rappel_pause_min") or 0)
        print(f"Rappel de pause : {'toutes les ' + str(p_) + ' min de session' if p_ else 'désactivé'}")
        for x in verifier_pause(notifier_=False):
            print(f"  · {x['enquete']} : session ouverte depuis {x['minutes']} min")
        return
    if a.minutes < 0 or a.minutes > 600:
        erreur("Durée entre 0 (désactivé) et 600 minutes.")
    cfg = charger_json(FICHIER_CONFIG_UTIL, {})
    cfg["rappel_pause_min"] = a.minutes
    FICHIER_CONFIG_UTIL.parent.mkdir(parents=True, exist_ok=True)
    FICHIER_CONFIG_UTIL.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    CFG["rappel_pause_min"] = a.minutes
    ok(f"Rappel de pause : {'toutes les ' + str(a.minutes) + ' min' if a.minutes else 'désactivé'}.")


def fermer_navigateur(slug_):
    if shutil.which("firejail"):
        subprocess.run(["firejail", f"--shutdown=kitsune-{slug_}"], capture_output=True, timeout=15)
    subprocess.run(["pkill", "-f", "--", f"--class kitsune-{slug_}"], capture_output=True)


def cmd_veille(_a):
    """Tourne en arrière-plan pendant une session : ferme le navigateur de l'enquête si le VPN tombe."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    pidf = STATE_DIR / "veille.pid"
    try:
        os.kill(int(pidf.read_text()), 0)
        return  # déjà en cours
    except (OSError, ValueError):
        pass
    pidf.write_text(str(os.getpid()))
    alerte = False
    dernier_versement = 0.0
    try:
        while True:
            act = active()
            if not act or not act.get("surveillance_vpn"):
                break
            f = racine() / act["slug"] / "enquete.json"
            if not f.is_file():
                break
            meta = json.loads(f.read_text(encoding="utf-8"))
            if time.time() - dernier_versement > 30:
                dernier_versement = time.time()
                verifier_pause()
                try:
                    verser_captures_auto(f.parent)
                    ocr_en_attente(f.parent, limite=3)     # texte des captures, pour la recherche
                except Exception as exc_:  # noqa: BLE001 — la surveillance du VPN ne doit jamais s'arrêter
                    noter_erreur("veille : versement des captures", exc_)
            vpns = interfaces_vpn()
            vpn_ok = (meta["vpn"] in vpns) if meta.get("vpn") else bool(vpns)
            if not vpn_ok and not alerte:
                fermer_navigateur(meta["slug"])
                journal(f.parent, "ALERTE : VPN perdu pendant la session — navigateur de l'enquête fermé automatiquement.")
                notifier("Kitsune : VPN coupé", f"Le navigateur de l'enquête « {meta['nom']} » a été fermé par sécurité. "
                         "Rétablissez le VPN, puis rouvrez la session.", urgent=True)
                alerte = True
            elif vpn_ok and alerte:
                notifier("Kitsune : VPN rétabli", f"Vous pouvez rouvrir la session « {meta['nom']} ».")
                alerte = False
            time.sleep(3)
    finally:
        pidf.unlink(missing_ok=True)


# --------------------------------------------------------------------------- graphe
def generer_dot(d, meta, chemin=None):
    couleurs = {"a_explorer": "#fdebd0", "en_cours": "#d6eaf8", "explore": "#d5f5e3", "ecarte": "#e5e7e9"}

    def esc(t):
        return str(t).replace("\\", "\\\\").replace('"', '\\"')

    l = ['digraph enquete {', '  rankdir=LR; bgcolor="transparent";',
         '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11];',
         '  edge [color="#888888"];',
         f'  cible [label="{esc(meta["nom"])}", fillcolor="{meta["couleur_hex"]}", fontcolor="white", shape=ellipse];']
    for s in selecteurs(d):
        style = ', style="rounded,filled,dashed"' if s["statut"] == "ecarte" else ""
        sur_chemin = bool(chemin) and s["id"] in chemin
        l.append(f'  {s["id"]} [label="{esc(s["type"])}\\n{esc(s["valeur"])}", '
                 f'fillcolor="{couleurs.get(s["statut"], "#ffffff")}"{style}'
                 + (', penwidth=3, color="#c8102e"' if sur_chemin else "") + '];')
        parent = s["lie_a"] or "cible"
        arete = bool(chemin) and s["id"] in chemin and parent in chemin and abs(chemin.index(s["id"]) - chemin.index(parent)) == 1
        l.append(f'  {parent} -> {s["id"]}' + (' [color="#c8102e", penwidth=3]' if arete else "") + ";")
    l.append("}")
    return "\n".join(l) + "\n"


def dot_vers_svg(dot):
    if not shutil.which("dot"):
        return None
    r = subprocess.run(["dot", "-Tsvg"], input=dot, capture_output=True, text=True, errors="replace", timeout=60)
    if r.returncode != 0:
        return None
    return r.stdout[r.stdout.find("<svg"):]


def cmd_graphe(a):
    d, meta = resoudre(a.enquete)
    dot = generer_dot(d, meta)
    (d / "exports" / "graphe.dot").write_text(dot, encoding="utf-8")
    svg = dot_vers_svg(dot)
    if svg:
        (d / "exports" / "graphe.svg").write_text(svg, encoding="utf-8")
        ok(f"Graphe : {d / 'exports/graphe.svg'}")
    else:
        avert("Graphviz (dot) absent : seul le fichier .dot est produit.")
        ok(f"Graphe : {d / 'exports/graphe.dot'}")


# --------------------------------------------------------------------------- rapport
def section_fiches(d, e):
    fiches = [f for f in fiches_cibles(d) if f["total"] > 1]
    if not fiches:
        return ""
    noms = {"pseudo": "Pseudos", "email": "E-mails", "telephone": "Téléphones", "url": "Comptes et pages",
            "domaine": "Domaines", "ip": "Adresses IP", "personne": "Personnes", "organisation": "Organisations",
            "image": "Images", "adresse": "Adresses", "coordonnees": "Coordonnées", "autre": "Autres"}
    out = ["<h2>Fiches cibles</h2>"]
    for f in fiches:
        r = f["racine"]
        out.append(f"<h3>{e(r['type'])} : {e(r['valeur'])}</h3><table>")
        for t, ms in f["groupes"].items():
            out.append(f"<tr><th style='width:22%'>{e(noms.get(t, t))}</th><td>"
                       + "<br>".join(f"{e(m['valeur'])} <span class='meta'>({e(STATUTS.get(m['statut'], m['statut']))})</span>"
                                     for m in ms) + "</td></tr>")
        out.append(f"<tr><th>Chronologie liée</th><td>{len(f['chronologie'])} événement(s)</td></tr>"
                   f"<tr><th>Preuves liées</th><td>{len(f['preuves'])} élément(s)</td></tr></table>")
    return "\n".join(out)
