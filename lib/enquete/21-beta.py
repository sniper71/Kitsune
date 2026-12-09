# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — 2.0 : signaler un problème, gérer les VPN, nouveautés des mises à jour, préférences de l'interface
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- signaler un problème
DOSSIER_RETOURS = STATE_DIR / "retours"
LIMITE_URL_TICKET = 7000   # GitHub refuse les adresses trop longues : au-delà, le texte est à coller


def infos_poste():
    """Configuration matérielle et logicielle, sans rien d'identifiant (ni adresse IP, ni nom de machine, ni enquête)."""
    res = {"Kitsune": VERSION, "Python": sys.version.split()[0]}
    osr = Path("/etc/os-release")
    if osr.is_file():
        m = re.search(r'PRETTY_NAME="([^"]+)"', osr.read_text(encoding="utf-8"))
        res["Système"] = m.group(1) if m else "?"
    try:
        res["Noyau"] = os.uname().release
    except AttributeError:
        pass
    try:
        mem = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1)) / 1e6
        res["Mémoire"] = f"{mem:.1f} Go"
    except (OSError, AttributeError):
        pass
    res["Processeurs"] = str(os.cpu_count() or "?")
    virt = sortie_de(["systemd-detect-virt"]).strip() if shutil.which("systemd-detect-virt") else ""
    res["Virtualisation"] = {"oracle": "VirtualBox", "kvm": "KVM/QEMU", "vmware": "VMware", "microsoft": "Hyper-V",
                             "none": "aucune (machine physique)"}.get(virt, virt or "?")
    fx = binaire_firefox()
    if fx:
        _o, v = _commande_ok([fx, "--version"], 20)
        res["Firefox"] = (v or "?").strip()[:60]
    res["Langue du système"] = os.environ.get("LANG", "?")
    res["VPN actif"] = "oui" if interfaces_vpn() else "non"
    return res


def texte_retour(message="", autotest_=True, n_erreurs=5):
    lignes = [f"### Description\n\n{message.strip() or '(décrivez ce que vous faisiez, ce qui s’est passé et ce que vous attendiez)'}\n",
              "### Poste\n"]
    lignes += [f"- {k} : {v}" for k, v in infos_poste().items()]
    if autotest_:
        R = autotest(reseau_ok=False)
        pb = [x for x in R if x["etat"] in ("ko", "avert")]
        lignes += ["", f"### Autotest ({len(R)} contrôles, {sum(1 for x in R if x['etat'] == 'ko')} échec(s))", ""]
        lignes += [f"- [{x['etat']}] {x['categorie']} / {x['nom']} : {x['detail']}" for x in pb] or ["- tout est correct"]
    err = lire_erreurs(n_erreurs)
    if err:
        lignes += ["", f"### Dernières erreurs inattendues ({len(err)})", ""]
        for x in err:
            lignes += [f"**{x['entete']}**", "```", "\n".join(x["detail"].splitlines()[-12:]), "```"]
    lignes += ["", "_Préparé par `enquete retour` : sans adresse IP, sans dossier personnel, sans nom d’enquête ni de persona._"]
    return _anonymiser_masquer_ip("\n".join(lignes))


def _anonymiser_masquer_ip(t):
    t = _anonymiser_trace(t)
    t = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "<ip>", t)
    for m in enquetes_ouvertes():          # noms d'enquêtes et de personas : jamais dans un ticket public
        for v in (m.get("nom"), m.get("slug"), m.get("persona")):
            if v and len(v) > 2:
                t = t.replace(v, "<enquête>" if v != m.get("persona") else "<persona>")
    return t


def lien_ticket(titre, corps):
    depot, _b = depot_source()
    depot = depot or "sniper71/Kitsune"
    q = urllib.parse.urlencode({"title": titre, "body": corps, "labels": "bêta"})
    url = f"https://github.com/{depot}/issues/new?{q}"
    if len(url) > LIMITE_URL_TICKET:
        q = urllib.parse.urlencode({"title": titre, "body": "(collez ici le texte préparé par Kitsune)", "labels": "bêta"})
        return f"https://github.com/{depot}/issues/new?{q}", False
    return url, True


def preparer_retour(message="", titre="", autotest_=True):
    corps = texte_retour(message, autotest_)
    titre = (titre or (message.strip().splitlines()[0] if message.strip() else "") or "Retour de bêta-test")[:90]
    titre = f"[{VERSION}] {_anonymiser_masquer_ip(titre)}"
    DOSSIER_RETOURS.mkdir(parents=True, exist_ok=True)
    f = DOSSIER_RETOURS / f"retour-{horodatage_fichier()}.md"
    f.write_text(f"# {titre}\n\n{corps}\n", encoding="utf-8")
    url, complet = lien_ticket(titre, corps)
    return {"titre": titre, "texte": corps, "fichier": str(f).replace(str(Path.home()), "~"), "url": url, "complet": complet}


def cmd_retour(a):
    message = a.message or ""
    if not message and sys.stdin.isatty():
        print("Décrivez le problème ou la suggestion (ligne vide pour terminer) :")
        L = []
        while True:
            try:
                l = input("  ")
            except EOFError:
                break
            if not l:
                break
            L.append(l)
        message = "\n".join(L)
    r = preparer_retour(message, a.titre or "", autotest_=not a.sans_autotest)
    print()
    print(r["texte"])
    print()
    ok(f"Retour prêt : {r['fichier']}")
    info("Relisez-le : il ne contient ni adresse IP, ni dossier personnel, ni nom d'enquête ou de persona.")
    print(f"  Ouvrir un ticket GitHub pré-rempli : {r['url']}")
    if not r["complet"]:
        avert("Texte trop long pour le lien : collez le contenu du fichier ci-dessus dans le ticket.")
    print("  Ou envoyez simplement ce fichier au développeur (Discord, e-mail).")


# --------------------------------------------------------------------------- VPN : connexions WireGuard
def connexions_wireguard():
    """Connexions WireGuard connues de NetworkManager : [{"nom", "active"}]."""
    if not shutil.which("nmcli"):
        return []
    res = []
    for l in sortie_de(["nmcli", "-t", "-f", "NAME,TYPE,DEVICE", "connection", "show"]).splitlines():
        parties = re.split(r"(?<!\\):", l)
        if len(parties) >= 3 and parties[1] == "wireguard":
            nom = parties[0].replace("\\:", ":")
            res.append({"nom": nom, "active": bool(parties[2].strip())})
    return res


def lire_conf_wireguard(f):
    t = Path(f).read_text(encoding="utf-8", errors="replace")
    ep = re.search(r"^\s*Endpoint\s*=\s*(\S+)", t, re.M | re.I)
    dns = re.search(r"^\s*DNS\s*=\s*(.+)$", t, re.M | re.I)
    if not re.search(r"^\s*PrivateKey\s*=", t, re.M | re.I) or not ep:
        raise ValueError("ce n'est pas une configuration WireGuard complète (PrivateKey et Endpoint attendus)")
    hote, _, port = ep.group(1).rpartition(":")
    return {"texte": t, "hote": hote.strip("[]"), "port": port, "dns": dns.group(1).strip() if dns else ""}


def nom_interface_propose(f):
    base = re.sub(r"[^a-z0-9-]", "", Path(f).stem.lower().replace("_", "-"))
    m = re.search(r"\b([a-z]{2})(?:-[a-z]{3})?-?(?:wg|\d)", base)
    pays = m.group(1) if m else ""
    return ("wg-" + (pays or base))[:15].rstrip("-") or "wg-vpn"


def cmd_vpn(a):
    action = a.action or "liste"
    if action == "liste":
        C = connexions_wireguard()
        actives = interfaces_vpn()
        if not C:
            info("Aucune connexion WireGuard enregistrée." if shutil.which("nmcli") else "NetworkManager (nmcli) absent.")
            print("  Importer un fichier de votre fournisseur : enquete vpn importer ~/Téléchargements/fichier.conf --nom wg-fr")
            return
        for c in C:
            etat = coul("ACTIF", "32") if c["active"] or c["nom"] in actives else coul("inactif", "2")
            print(f"  {etat:<18} {c['nom']}")
        info("Choisir le VPN d'une enquête : enquete modifier --vpn NOM (il sera activé à l'ouverture).")
        return
    if action == "importer":
        if not a.valeur:
            erreur("Précisez le fichier .conf : enquete vpn importer FICHIER --nom wg-fr")
        f = Path(a.valeur).expanduser()
        try:
            conf = lire_conf_wireguard(f)
        except (OSError, ValueError) as e:
            erreur(f"Configuration illisible : {e}")
        nom = a.nom or nom_interface_propose(f)
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,15}", nom):
            erreur("Nom d'interface : lettres, chiffres, - et _, 15 caractères au plus (ex. wg-fr).")
        if not conf["dns"]:
            avert("Pas de ligne DNS dans le fichier : les requêtes DNS risquent de sortir hors du tunnel.")
        hote = conf["hote"]
        if not re.fullmatch(r"[\d.]+", hote):
            import socket
            try:
                hote = socket.getaddrinfo(hote, None, socket.AF_INET)[0][4][0]
            except OSError:
                erreur(f"Impossible de résoudre {conf['hote']} (connectez-vous à Internet, ou mettez l'adresse IP dans Endpoint).")
            info(f"{conf['hote']} → {hote} (adresse fixée pour que le kill-switch n'ait pas besoin de DNS)")
        with tempfile.TemporaryDirectory() as t:
            tf = Path(t) / f"{nom}.conf"
            tf.write_text(re.sub(r"(?mi)^(\s*Endpoint\s*=\s*)\S+", rf"\g<1>{hote}:{conf['port']}", conf["texte"]), encoding="utf-8")
            os.chmod(tf, 0o600)
            if not shutil.which("nmcli"):
                erreur("NetworkManager (nmcli) absent : import impossible.")
            r = subprocess.run(["nmcli", "connection", "import", "type", "wireguard", "file", str(tf)], capture_output=True, text=True)
            if r.returncode != 0:
                erreur(f"Import refusé par NetworkManager : {(r.stderr or r.stdout).strip()[:200]}")
        subprocess.run(["nmcli", "connection", "modify", nom, "connection.autoconnect", "no"], capture_output=True)
        ok(f"Connexion « {nom} » importée.")
        info("Ajout au kill-switch (mot de passe administrateur demandé) :")
        r = subprocess.run(["sudo", "/usr/local/sbin/kitsune-vpn", "autoriser", nom, f"{hote}:{conf['port']}"])
        if r.returncode != 0:
            avert(f"Kill-switch non mis à jour : sudo kitsune-vpn autoriser {nom} {hote}:{conf['port']}")
        if a.supprimer_source:
            f.unlink(missing_ok=True)
            ok("Fichier d'origine supprimé (il contenait votre clé privée).")
        else:
            info(f"Pensez à supprimer le fichier d'origine, qui contient votre clé privée : {f}")
        return
    if action in ("activer", "desactiver"):
        if not a.valeur:
            erreur(f"Précisez la connexion : enquete vpn {action} NOM")
        if action == "activer":
            n, message = activer_vpn(a.valeur)
            (ok if n else erreur)(message)
        else:
            r = subprocess.run(["nmcli", "connection", "down", a.valeur], capture_output=True, text=True)
            (ok if r.returncode == 0 else avert)(f"{a.valeur} désactivé." if r.returncode == 0 else r.stderr.strip()[:200])
        return
    if action == "test":
        R = test_fuites()
        sym = {"ok": coul("ok", "32"), "ko": coul("FUITE", "1;31"), "avert": coul("à voir", "33"), "info": coul("info", "36")}
        for x in R:
            print(f"  {sym[x['etat']]:<17} {x['nom']:<30} {x['detail']}")
            if x.get("remede") and x["etat"] in ("ko", "avert"):
                print(f"  {'':<8} → {x['remede']}")
        n = sum(1 for x in R if x["etat"] == "ko")
        print()
        (ok if not n else erreur_douce)("Aucune fuite détectée." if not n else f"{n} fuite(s) : corrigez avant toute enquête.")
        if n:
            sys.exit(1)
        return
    erreur("Actions : liste, importer, activer, desactiver, test")


def activer_vpn(nom):
    """Active la connexion WireGuard `nom` (et coupe les autres, une seule sortie à la fois). Renvoie (succès, message)."""
    if not shutil.which("nmcli"):
        return False, "NetworkManager (nmcli) absent."
    C = connexions_wireguard()
    if not any(c["nom"] == nom for c in C):
        return False, f"Connexion « {nom} » inconnue : enquete vpn liste (ou enquete vpn importer)."
    for c in C:
        if c["active"] and c["nom"] != nom:
            subprocess.run(["nmcli", "connection", "down", c["nom"]], capture_output=True)
    r = subprocess.run(["nmcli", "connection", "up", nom], capture_output=True, text=True)
    if r.returncode != 0:
        return False, f"Activation de {nom} impossible : {(r.stderr or r.stdout).strip()[:200]}"
    for _ in range(10):
        if nom in interfaces_vpn():
            break
        time.sleep(0.5)
    return True, f"VPN {nom} actif."


def assurer_vpn_enquete(meta):
    """À l'ouverture : si l'enquête exige une connexion WireGuard connue et inactive, l'active (sans VPN isolé)."""
    nom = meta.get("vpn")
    if not nom or meta.get("vpn_isole") or nom in interfaces_vpn() or not shutil.which("nmcli"):
        return
    if any(c["nom"] == nom for c in connexions_wireguard()):
        info(f"Activation du VPN de l'enquête : {nom}…")
        succes, message = activer_vpn(nom)
        (ok if succes else avert)(message)


def _route_vers(ip):
    s_ = sortie_de(["ip", "route", "get", ip])
    m = re.search(r"\bdev (\S+)", s_)
    return m.group(1) if m else ""


def serveurs_dns():
    res = []
    if shutil.which("resolvectl"):
        for l in sortie_de(["resolvectl", "dns"]).splitlines():
            res += re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", l.split(":", 1)[-1])
    if not res and Path("/etc/resolv.conf").is_file():
        res = re.findall(r"^nameserver\s+(\S+)", Path("/etc/resolv.conf").read_text(), re.M)
    return [x for x in dict.fromkeys(res) if not x.startswith("127.")] or [x for x in dict.fromkeys(res)]


def test_fuites():
    R = []

    def note(nom, etat, detail, remede=""):
        R.append({"nom": nom, "etat": etat, "detail": detail, "remede": remede})

    vpns = interfaces_vpn()
    prefixes = tuple(CFG["interfaces_vpn"])
    note("Tunnel VPN", "ok" if vpns else "ko", ", ".join(vpns) or "aucun", "" if vpns else "enquete vpn activer NOM")
    dev = _route_vers("1.1.1.1") if shutil.which("ip") else ""
    note("Route par défaut", "ok" if dev.startswith(prefixes) else "ko" if vpns and dev else "avert", f"via {dev or '?'}",
         "" if dev.startswith(prefixes) else "Le trafic ne passe pas par le tunnel : reconnectez le VPN.")
    for s_ in serveurs_dns()[:4]:
        if s_.startswith("127."):
            note(f"DNS {s_}", "info", "résolveur local (systemd-resolved) : voir les serveurs en amont")
            continue
        d_ = _route_vers(s_) if shutil.which("ip") else ""
        etat = "ok" if d_.startswith(prefixes) else "avert" if not d_ or not vpns else "ko"
        note(f"DNS {s_}", etat, f"joint via {d_ or '?'}",
             "" if etat == "ok" else "Fuite DNS : ajoutez une ligne DNS au fichier WireGuard et réimportez-le.")
    v6 = adresses_ipv6_actives()
    note("IPv6", "ok" if not v6 else "ko", "coupé" if not v6 else f"{len(v6)} adresse(s) globale(s)",
         "" if not v6 else "sudo bash install.sh (désactivation IPv6) puis redémarrage")
    if shutil.which("systemctl"):
        ks = sortie_de(["systemctl", "is-active", "kitsune-killswitch"]).strip()
        note("Kill-switch", "ok" if ks == "active" else "ko" if ks else "avert", ks or "?", "" if ks == "active" else "sudo kitsune-killswitch on")
    note("WebRTC (navigateurs d'enquête)", "ok", "désactivé dans chaque profil (media.peerconnection.enabled = false)")
    if vpns:
        ip, pays, e_ = ip_publique()
        note("Sortie visible", "ok" if ip else "avert", f"pays {pays or '?'}" if ip else (e_ or "?")[:80])
    return R


# --------------------------------------------------------------------------- nouveautés de la version publiée
def nouveautes_changelog(texte, version=None, n=6):
    """Points marquants (lignes « - **…** ») de la section `version` (ou la première) d'un CHANGELOG."""
    sections = re.split(r"(?m)^## ", texte)
    for s_ in sections[1:]:
        m = re.match(r"\[?([\d.]+)\]?", s_)
        if version and (not m or m.group(1) != version):
            continue
        res = []
        for l in s_.splitlines():
            mm = re.match(r"^- \*\*(.+?)\*\*(.*)$", l)
            if mm:
                reste = re.sub(r"\s*\([^)]*`[^)]*\)", "", mm.group(2)).strip(" :—-")
                res.append((mm.group(1) + (" : " + reste.split(" ; ")[0].split(". ")[0] if reste else ""))[:160])
        return res[:n]
    return []


def recuperer_nouveautes(depot, branche, version):
    try:
        req = urllib.request.Request(f"https://raw.githubusercontent.com/{depot}/{branche}/CHANGELOG.md", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            return nouveautes_changelog(r.read(400_000).decode("utf-8", "replace"), version)
    except (OSError, ValueError):
        return []


# --------------------------------------------------------------------------- préférences de l'interface (visite guidée…)
FICHIER_PREFS_UI = STATE_DIR / "interface.json"


def prefs_ui():
    return charger_json(FICHIER_PREFS_UI, {}) or {}


def sauver_prefs_ui(**k):
    p = prefs_ui()
    p.update(k)
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_PREFS_UI.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    return p
