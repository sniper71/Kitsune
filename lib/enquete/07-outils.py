# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — bac à sable, santé des outils, outils personnels, fiches, version sûre, navigateur jetable
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- bac à sable des outils de scan
def bac_a_sable(dossier, fichier=None):
    """Préfixe firejail : l'outil ne voit de votre dossier personnel que ses propres fichiers et le dossier du scan."""
    mode = CFG.get("bac_a_sable_outils", "auto")
    if mode in (False, "non") or not shutil.which("firejail"):
        return []
    h = Path.home()
    opts = ["firejail", "--quiet", "--noprofile", "--caps.drop=all", "--nonewprivs", "--noroot", "--seccomp",
            "--nogroups", "--nosound", "--no3d", "--private-tmp", "--private-dev", "--disable-mnt"]
    for rel in (".local/bin", ".local/share/pipx", ".local/pipx", ".local/share/uv", ".malfrats", ".config/h8mail",
                ".maigret", ".config/gallery-dl", ".config/instaloader", ".shodan", ".config/censys"):
        if (h / rel).exists():
            opts.append(f"--whitelist={h / rel}")
    (h / ".cache/huggingface").mkdir(parents=True, exist_ok=True)     # modèles de transcription
    opts.append(f"--whitelist={h / '.cache/huggingface'}")
    if (h / ".local").exists():
        opts.append(f"--read-only={h / '.local'}")
    opts.append(f"--whitelist={dossier}")
    if fichier:
        opts.append(f"--whitelist={fichier}")
    return opts


# --------------------------------------------------------------------------- santé des outils
SANTE = [
    ("Pseudos", "sherlock", ["sherlock", "--version"]), ("Pseudos", "maigret", ["maigret", "--version"]),
    ("Pseudos", "socialscan", ["socialscan", "--help"]), ("Pseudos", "social-analyzer", ["social-analyzer", "--help"]),
    ("E-mails", "holehe", ["holehe", "--help"]), ("E-mails", "h8mail", ["h8mail", "--help"]),
    ("E-mails", "ghunt", ["ghunt", "--help"]),
    ("Téléphones", "phoneinfoga", ["phoneinfoga", "version"]), ("Téléphones", "ignorant", ["ignorant", "--help"]),
    ("Réseaux sociaux", "instaloader", ["instaloader", "--version"]), ("Réseaux sociaux", "toutatis", ["toutatis", "--help"]),
    ("Réseaux sociaux", "gallery-dl", ["gallery-dl", "--version"]), ("Réseaux sociaux", "yt-dlp", ["yt-dlp", "--version"]),
    ("Domaines", "theHarvester", ["theHarvester", "--help"]), ("Domaines", "subfinder", ["subfinder", "-version"]),
    ("Domaines", "amass", ["amass", "-version"]), ("Domaines", "dnstwist", ["dnstwist", "--help"]),
    ("Domaines", "dnsrecon", ["dnsrecon", "--help"]), ("Domaines", "whatweb", ["whatweb", "--version"]),
    ("Domaines", "recon-ng", ["recon-ng", "--version"]), ("Domaines", "spiderfoot", ["spiderfoot", "--help"]),
    ("Domaines", "shodan", ["shodan", "--help"]), ("Domaines", "censys", ["censys", "--help"]),
    ("Domaines", "whois", ["whois", "--version"]), ("Domaines", "dig", ["dig", "-v"]),
    ("Archives", "waybackpy", ["waybackpy", "--version"]), ("Archives", "waymore", ["waymore", "--help"]),
    ("Archives", "gau", ["gau", "--version"]), ("Archives", "waybackurls", ["waybackurls", "-h"]),
    ("Médias", "exiftool", ["exiftool", "-ver"]), ("Médias", "tesseract", ["tesseract", "--version"]),
    ("Médias", "ffmpeg", ["ffmpeg", "-version"]), ("Médias", "flameshot", ["flameshot", "--version"]),
    ("Pseudos", "blackbird", ["blackbird", "--help"]), ("Organisations", "crosslinked", ["crosslinked", "-h"]),
    ("Domaines", "metagoofil", ["metagoofil", "-h"]), ("Médias", "whisper", ["whisper-ctranslate2", "--help"]),
    ("Médias", "mediainfo", ["mediainfo", "--version"]), ("Preuves", "wget (WARC)", ["wget", "--version"]),
    ("Preuves", "weasyprint (PDF)", ["weasyprint", "--version"]),
    ("Sécurité", "dangerzone", ["dangerzone-cli", "--help"]), ("Sécurité", "img2pdf", ["img2pdf", "--version"]),
    ("Confort", "zenity", ["zenity", "--version"]),
    ("Domaines", "httpx", ["httpx", "-version"]), ("Domaines", "dnsx", ["dnsx", "-version"]),
    ("E-mails", "mosint (option Go)", ["mosint", "-h"]),
    ("Analyse", "gephi", ["@fichier", "/opt/kitsune/outils/gephi/bin/gephi"]),
    ("Analyse", "openrefine", ["@fichier", "/opt/kitsune/outils/openrefine/refine"]),
    ("Analyse", "qgis (option)", ["@fichier", "/usr/bin/qgis"]),
    ("Traduction", "argos-translate", ["argos-translate", "--help"]), ("IA locale", "ollama (option IA)", ["ollama", "--version"]),
    ("Preuves", "openssl (horodatage)", ["openssl", "version"]), ("Preuves", "gpg (signature)", ["gpg", "--version"]),
    ("Sécurité", "firejail", ["firejail", "--version"]), ("Sécurité", "gocryptfs", ["gocryptfs", "-version"]),
    ("Sécurité", "keepassxc", ["keepassxc-cli", "--version"]),
]
# --------------------------------------------------------------------------- outils personnalisés (extensibilité)
FICHIERS_OUTILS_PERSO = (WS_HOME / "outils-perso.json", Path.home() / ".config/kitsune/outils-perso.json")


def charger_outils_perso():
    """Ajoute aux scans les outils déclarés par l'utilisateur ; renvoie (outils chargés, erreurs)."""
    charges, erreurs = [], []
    for f in FICHIERS_OUTILS_PERSO:
        if not f.is_file():
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            erreurs.append(f"{f} : illisible ({e})")
            continue
        for i, o in enumerate(data.get("outils", []), 1):
            nom, cmd, types = o.get("nom"), o.get("commande"), o.get("types") or []
            if not (isinstance(nom, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,39}", nom)):
                erreurs.append(f"{f.name}, outil n° {i} : nom invalide (lettres, chiffres, . _ -)")
                continue
            if not (isinstance(cmd, list) and cmd and all(isinstance(x, str) for x in cmd) and any("{q}" in x for x in cmd)):
                erreurs.append(f"{nom} : « commande » doit être une liste, ex. [\"outil\", \"--cible\", \"{{q}}\"], avec {{q}} pour la valeur scannée")
                continue
            if not (isinstance(types, list) and types and all(isinstance(t, str) and re.fullmatch(r"[a-z][a-z0-9-]{1,20}", t) for t in types)):
                erreurs.append(f"{nom} : « types » doit être une liste, ex. [\"pseudo\"] (ou un nouveau type en minuscules)")
                continue
            for t in types:
                if any(n == nom for n, _o in SCANS.get(t, [])):
                    continue
                SCANS.setdefault(t, []).append((nom, cmd))
            if not any(n == nom for _c, n, _t in SANTE):
                SANTE.append(("Mes outils", nom, o.get("test") if isinstance(o.get("test"), list) else [cmd[0], "--help"]))
            charges.append({"nom": nom, "types": types, "commande": " ".join(cmd), "source": str(f)})
    return charges, erreurs


def cmd_outils_perso(_a):
    charges, erreurs = OUTILS_PERSO
    print(coul("Outils personnalisés", "1") + f"  (fichier : {FICHIERS_OUTILS_PERSO[1]})")
    for o in charges:
        print(f"  {coul(o['nom'], '1'):<26} scans {', '.join(o['types']):<22} {o['commande']}"
              + ("" if shutil.which(o["commande"].split()[0]) else coul("  (commande introuvable)", "33")))
    for e in erreurs:
        avert(e)
    if not charges and not erreurs:
        info("Aucun. Exemple commenté : " + str(WS_HOME / "guides" / "outils-perso.exemple.json"))
        info("Copiez-le vers ~/.config/kitsune/outils-perso.json et adaptez-le : vos outils apparaîtront dans les scans, "
             "isolés dans le bac à sable, résultats hachés et versés aux preuves.")


OUTILS_PERSO = charger_outils_perso()


FICHIER_SANTE = STATE_DIR / "sante.json"


OPTIONS_INSTALL = {"mosint (option Go)": "--avec-go", "qgis (option)": "--avec-qgis", "ollama (option IA)": "--avec-ia"}


def tester_outil(entree):
    r = _tester_outil(entree)
    if r["etat"] == "absent" and r["nom"] in OPTIONS_INSTALL:   # option non choisie à l'installation : pas un problème
        r.update(etat="option", detail=f"option non installée (sudo bash install.sh {OPTIONS_INSTALL[r['nom']]})")
    return r


def _tester_outil(entree):
    cat, nom, cmd = entree
    if cmd[0] == "@fichier":   # application graphique : on vérifie seulement sa présence (sans l'ouvrir)
        p = Path(cmd[1])
        if not p.exists():
            return {"categorie": cat, "nom": nom, "etat": "absent", "detail": "non installé"}
        v = p.parent.parent / ".version-kitsune"
        return {"categorie": cat, "nom": nom, "etat": "ok", "detail": v.read_text().strip() if v.is_file() else "présent"}
    if not shutil.which(cmd[0]):
        return {"categorie": cat, "nom": nom, "etat": "absent", "detail": "non installé"}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=40, stdin=subprocess.DEVNULL)
        sortie = (r.stdout + "\n" + r.stderr).strip()
        casse = any(x in sortie for x in ("Traceback (most recent call last)", "ModuleNotFoundError", "ImportError",
                                          "SyntaxError", "cannot execute", "error while loading shared"))
        sortie = re.sub(r"\x1b\[[0-9;]*[A-Za-z]|\[[0-9;]+m", "", sortie)  # couleurs du terminal
        if r.returncode in (0, 1, 2) and sortie and not casse:
            lignes = [l.strip() for l in sortie.splitlines() if l.strip()]
            ligne = next((l for l in lignes if re.search(r"(?i)\bversion\b|\bv\d+\.\d+", l) and len(l) < 90), "")
            if not ligne:
                v = re.search(r"\bv?\d+\.\d+(?:\.\d+)?\b", sortie)
                ligne = v.group(0) if v and not lignes[0].startswith(("usage", "[-")) else ""
            if re.search(r"[|\\_/]{6,}", ligne):  # bannière en art ASCII : garder le seul numéro de version
                v = re.search(r"\bv?\d+\.\d+(?:\.\d+)?\b", ligne)
                ligne = v.group(0) if v else ""
            return {"categorie": cat, "nom": nom, "etat": "ok", "detail": ligne[:70]}
        derniere = [l for l in sortie.splitlines() if l.strip()][-1:] or [f"code {r.returncode}"]
        return {"categorie": cat, "nom": nom, "etat": "erreur", "detail": derniere[0][:120]}
    except subprocess.TimeoutExpired:
        return {"categorie": cat, "nom": nom, "etat": "erreur", "detail": "ne répond pas (40 s)"}


def lire_sante():
    try:
        s = json.loads(FICHIER_SANTE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    # liste des outils changée depuis la dernière vérification (mise à jour de Kitsune) : résultat périmé
    s["perime"] = {r["nom"] for r in s.get("resultats", [])} != {nom for _c, nom, _cmd in SANTE}
    return s


def cmd_outils(_a):
    print(coul("Santé des outils", "1") + "  (test de lancement de chaque outil)")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(tester_outil, SANTE))
    ordre = list(dict.fromkeys(c for c, _n, _cmd in SANTE))
    res.sort(key=lambda r: ordre.index(r["categorie"]))  # regroupement par catégorie (tri stable)
    teintes = {"ok": "32", "absent": "33", "erreur": "31", "option": "90"}
    cat = None
    for r in res:
        if r["categorie"] != cat:
            cat = r["categorie"]
            print(coul(f"\n  {cat}", "1"))
        print(f"    {coul(r['etat'].upper().ljust(7), teintes[r['etat']])} {r['nom']:<18} {r['detail']}")
    n = {k: sum(1 for r in res if r["etat"] == k) for k in teintes}
    print(f"\n  {n['ok']} opérationnel(s), {n['erreur']} en erreur, {n['absent']} absent(s)"
          + (f", {n['option']} option(s) non installée(s)." if n["option"] else "."))
    if n["erreur"] or n["absent"]:
        print("  Réparer : sudo kitsune-maj   (ou sudo bash install.sh pour les absents)")
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_SANTE.write_text(json.dumps({"date": horodatage(), "resultats": res}, ensure_ascii=False), encoding="utf-8")


# --------------------------------------------------------------------------- fiches cibles et carte
def fiches_cibles(d):
    """Une fiche par piste racine : tout ce qui en découle, regroupé par type, avec chronologie et preuves liées."""
    return en_cache(("fiches", str(d)), [d / "selecteurs.csv", d / "chronologie.csv", d / "preuves" / "registre.csv"],
                    lambda: _fiches_cibles(d))


def _fiches_cibles(d):
    sels = selecteurs(d)
    ids = {x["id"] for x in sels}
    enfants = {}
    for x in sels:
        enfants.setdefault(x["lie_a"] if x["lie_a"] in ids else "", []).append(x)
    chrono, preuves = lire_csv(d / "chronologie.csv"), registre_lignes(d)
    textes_c = [(c["evenement"] + " " + c["source"]).lower() for c in chrono]
    textes_p = [(p["source"] + " " + p["note"]).lower() for p in preuves]
    fiches = []
    for r in enfants.get("", []):
        if r["statut"] == "ecarte":
            continue
        membres, file_ = [], [r]
        while file_:
            x = file_.pop(0)
            membres.append(x)
            file_ += enfants.get(x["id"], [])
        actifs = [m for m in membres if m["statut"] != "ecarte"]
        valeurs = [m["valeur"].lower() for m in actifs if len(m["valeur"]) >= 4]
        slugs_ = [slug(m["valeur"])[:40] for m in actifs if len(slug(m["valeur"])) >= 4]
        groupes = {}
        for m in actifs[1:]:
            groupes.setdefault(m["type"], []).append(m)
        rx_v = re.compile("|".join(re.escape(v) for v in valeurs)) if valeurs else None
        rx_s = re.compile("|".join(re.escape(sl) for sl in slugs_)) if slugs_ else None
        evts = [c for c, t in zip(chrono, textes_c) if rx_v and rx_v.search(t)]
        prv = [{"fichier": p["fichier"], "sha256": p["sha256"], "source": p["source"], "horodatage": p["horodatage_utc"]}
               for p, t in zip(preuves, textes_p) if (rx_v and rx_v.search(t)) or (rx_s and rx_s.search(p["fichier"]))]
        fiches.append({"racine": r, "groupes": groupes, "chronologie": evts, "preuves": prv[:300],
                       "ecartes": [m for m in membres if m["statut"] == "ecarte"], "total": len(actifs)})
    return fiches


RE_COORD = re.compile(r"^\s*(-?\d{1,2}(?:\.\d+)?)\s*[,; ]\s*(-?\d{1,3}(?:\.\d+)?)\s*$")


def points_carte(d):
    pts = []
    for x in selecteurs(d):
        m = RE_COORD.match(x["valeur"]) if x["type"] == "coordonnees" else None
        if m:
            lat, lon = float(m.group(1)), float(m.group(2))
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                pts.append({"id": x["id"], "lat": lat, "lon": lon, "source": x["source"], "note": x["note"],
                            "statut": x["statut"]})
    return pts


# --------------------------------------------------------------------------- documents de la cible : version sûre
FORMATS_DANGERZONE = {".pdf", ".doc", ".docx", ".odt", ".xls", ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".rtf",
                      ".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".bmp", ".epub", ".svg"}


def cmd_securiser(a):
    """Convertit un document potentiellement piégé en PDF « pixels » inoffensif (Dangerzone, sinon repli PDF isolé)."""
    d, meta = resoudre(a.enquete)
    src = Path(a.fichier).expanduser()
    if not src.is_absolute():
        src = (d / a.fichier) if (d / a.fichier).exists() else src.resolve()
    if not src.is_file():
        erreur(f"Fichier introuvable : {src}")
    ext = src.suffix.lower() if src.suffix.lower() != ".quarantaine" else Path(src.stem).suffix.lower()
    dest_dir = d / "exports" / "securises"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{horodatage_fichier()}_{Path(src.name.replace('.quarantaine', '')).stem}-sur.pdf"
    if shutil.which("dangerzone-cli"):
        info("Conversion par Dangerzone (conteneur isolé, sans réseau)…")
        entree = src
        if src.suffix == ".quarantaine":
            entree = Path(tempfile.mkdtemp()) / src.name.replace(".quarantaine", "")
            shutil.copy2(src, entree)
        r = subprocess.run(["dangerzone-cli", str(entree), "--output-filename", str(dest)], capture_output=True,
                           text=True, errors="replace", timeout=1800)
        if r.returncode != 0 or not dest.is_file():
            erreur("Dangerzone a échoué : " + (r.stderr or r.stdout).strip()[-400:])
        methode = "Dangerzone"
    elif ext == ".pdf" and shutil.which("pdftoppm") and shutil.which("img2pdf"):
        avert("Dangerzone absent : repli « PDF uniquement » (rendu en images dans un bac à sable sans réseau).")
        with tempfile.TemporaryDirectory(dir=str(Path.home() / ".cache")) as t:
            shutil.copy2(src, Path(t) / "entree.pdf")
            pre = (["firejail", "--quiet", "--noprofile", "--net=none", "--caps.drop=all", "--nonewprivs", "--noroot",
                    "--seccomp", "--private-dev", f"--private={t}"] if shutil.which("firejail") else [])
            if not pre:
                avert("firejail absent : le rendu n'est pas isolé.")
            entree = "entree.pdf" if pre else str(Path(t) / "entree.pdf")
            sortie = "page" if pre else str(Path(t) / "page")
            r = subprocess.run(pre + ["pdftoppm", "-r", "150", "-png", entree, sortie], capture_output=True, text=True,
                               errors="replace", timeout=900, cwd=t)
            pages = sorted(Path(t).glob("page*.png"))
            if not pages:
                erreur("Rendu impossible : " + r.stderr.strip()[-300:])
            r = subprocess.run(["img2pdf"] + [str(x) for x in pages] + ["-o", str(dest)], capture_output=True, text=True,
                               errors="replace", timeout=600)
            if not dest.is_file():
                erreur("Assemblage du PDF impossible : " + r.stderr.strip()[-300:])
        methode = "rendu en images isolé"
    else:
        erreur("Dangerzone n'est pas installé (nécessaire pour ce format). Voir : enquete outils")
    journal(d, f"Version sûre de `{src.name}` créée ({methode}) : `{dest.relative_to(d)}`")
    ok(f"Version sûre : {dest}\n  Le texte n'est plus sélectionnable (c'est une image) : utilisez l'OCR si besoin (enquete scan image).")
    if a.ouvrir and shutil.which("xdg-open"):
        subprocess.Popen(["xdg-open", str(dest)], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# --------------------------------------------------------------------------- navigateur jetable
def cmd_jetable(a):
    """Navigateur isolé et éphémère, hors enquête : tout est effacé à sa fermeture."""
    verifier_reseau(None, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    fx = binaire_firefox()
    if not fx:
        erreur("Firefox introuvable.")
    base = Path.home() / ".cache" / "kitsune"
    base.mkdir(parents=True, exist_ok=True)
    home = Path(tempfile.mkdtemp(prefix="jetable-", dir=str(base)))
    os.chmod(home, 0o700)
    try:
        sandbox = utiliser_firejail()
        profil = home / PROFILE_REL
        (profil / "chrome").mkdir(parents=True)
        (home / "Downloads").mkdir()
        modele = WS_HOME / "firefox" / "user.js"
        prefs = (modele.read_text(encoding="utf-8") if modele.is_file() else "") + "\n" + "\n".join([
            'user_pref("privacy.resistFingerprinting", true);',
            'user_pref("browser.startup.homepage", "about:blank");',
            'user_pref("browser.startup.page", 1);',
            'user_pref("privacy.sanitize.sanitizeOnShutdown", true);',
            'user_pref("places.history.enabled", false);'])
        (profil / "user.js").write_text(prefs, encoding="utf-8")
        (profil / "chrome" / "userChrome.css").write_text(
            '#navigator-toolbox::before{content:"NAVIGATION JETABLE · hors enquête · tout sera effacé à la fermeture";'
            'display:block;background:#566573;color:#fff;font-weight:bold;font-size:13px;text-align:center;padding:3px 0}',
            encoding="utf-8")
        vu = (Path.home() if sandbox else home) / PROFILE_REL
        cmd = [fx, "--no-remote", "--profile", str(vu), "--class", "kitsune-jetable", "--name", "kitsune-jetable"]
        if sandbox:
            cmd = ["firejail", "--quiet", f"--private={home}", "--name=kitsune-jetable"] + cmd
        info("Navigateur jetable ouvert : rien n'y est conservé, et il ne doit servir à aucune enquête.")
        subprocess.run(cmd, env=dict(os.environ, TZ="UTC"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(home, ignore_errors=True)
        ok("Navigateur jetable fermé : profil effacé.")


# --------------------------------------------------------------------------- modèles d'enquête
MODELES = {
    "tracelabs": ("personne", "Personne disparue (format Trace Labs)"),
    "entreprise": ("organisation", "Vérification d'entreprise (due diligence)"),
    "hameconnage": ("domaine", "Hameçonnage / domaine malveillant"),
    "image": ("image", "Vérification d'image ou de vidéo"),
}


def appliquer_modele(d, modele):
    f = WS_HOME / "guides" / "modeles" / f"{modele}.md"
    if not f.is_file():
        avert(f"Modèle « {modele} » introuvable.")
        return
    notes = d / "notes" / "notes.md"
    notes.write_text(notes.read_text(encoding="utf-8") + "\n\n" + f.read_text(encoding="utf-8"), encoding="utf-8")
    journal(d, f"Modèle d'enquête appliqué : {MODELES[modele][1]}.")
