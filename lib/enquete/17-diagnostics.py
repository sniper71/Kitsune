# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — diagnostics, réseau, version
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- diagnostic d'anonymat
# --------------------------------------------------------------------------- diagnostic réseau
def adresses_ipv6_actives():
    """Adresses IPv6 réellement présentes (hors boucle locale) : la vérité, quoi qu'en dise sysctl."""
    try:
        lignes = Path("/proc/net/if_inet6").read_text().split("\n")
    except OSError:
        return []
    res = []
    for l in lignes:
        p = l.split()
        if len(p) == 6 and p[5] != "lo":
            res.append((p[5], ":".join(p[0][i:i + 4] for i in range(0, 32, 4))))
    return res


def requete_dns(serveur, nom="github.com", tcp=False, delai=3):
    """Vraie requête DNS (type A), en UDP ou en TCP ; True si une réponse avec au moins une adresse revient."""
    import socket
    import struct
    import random
    tid = random.randint(0, 65535)
    q = struct.pack(">HHHHHH", tid, 0x0100, 1, 0, 0, 0) + b"".join(bytes([len(x)]) + x.encode() for x in nom.split(".")) \
        + b"\0" + struct.pack(">HH", 1, 1)
    fam = socket.AF_INET6 if ":" in serveur else socket.AF_INET
    try:
        if tcp:
            with socket.socket(fam, socket.SOCK_STREAM) as s:
                s.settimeout(delai)
                s.connect((serveur, 53))
                s.sendall(struct.pack(">H", len(q)) + q)
                n = struct.unpack(">H", s.recv(2))[0]
                data = b""
                while len(data) < n:
                    bloc = s.recv(n - len(data))
                    if not bloc:
                        break
                    data += bloc
        else:
            with socket.socket(fam, socket.SOCK_DGRAM) as s:
                s.settimeout(delai)
                s.sendto(q, (serveur, 53))
                data = s.recv(1500)
        return len(data) > 12 and data[:2] == q[:2] and struct.unpack(">H", data[6:8])[0] > 0
    except (OSError, ValueError, struct.error):
        return False


def joignable(ip, port, delai=3):
    import socket
    try:
        with socket.create_connection((ip, port), timeout=delai):
            return True
    except OSError:
        return False


def ping(ip):
    return shutil.which("ping") is not None and subprocess.run(["ping", "-c", "1", "-W", "2", ip],
                                                               capture_output=True).returncode == 0


def sortie_de(cmd):
    """Sortie d'une commande système, ou chaîne vide si elle est absente ou échoue."""
    if not shutil.which(cmd[0]):
        return ""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def cmd_reseau(_a):
    """Diagnostic réseau pas à pas : où ça coince, pourquoi, et comment réparer."""
    resultats, causes = [], []

    def r(etat, sujet, detail):
        resultats.append((etat, sujet, detail))
        teinte = {"OK": "32", "ATTENTION": "33", "ÉCHEC": "31", "INFO": "36"}[etat]
        print(f"  {coul(etat.ljust(9), teinte)} {sujet:<24} {detail}")

    print(coul("Diagnostic réseau", "1"))
    en_vm = subprocess.run(["systemd-detect-virt", "-q"], capture_output=True).returncode == 0 if shutil.which("systemd-detect-virt") else False
    vpns = interfaces_vpn()
    ks_actif = False
    if os.path.exists("/usr/local/sbin/kitsune-killswitch"):
        ks_actif = subprocess.run(["sudo", "-n", "/usr/local/sbin/kitsune-killswitch", "status"], capture_output=True).returncode == 0
    r("INFO", "Machine", "virtuelle" if en_vm else "physique (ou non détectée)")
    r("OK" if vpns else "INFO", "VPN", ", ".join(vpns) or "aucun tunnel actif")
    r("INFO", "Kill-switch", "ACTIF" if ks_actif else "inactif")

    try:
        liens = json.loads(sortie_de(["ip", "-j", "addr"]) or "[]")
    except ValueError:
        liens = []
    physiques = [l for l in liens if l.get("ifname") != "lo" and not any(l.get("ifname", "").startswith(p) for p in CFG["interfaces_vpn"] + ["kw", "docker", "veth", "br-"])]
    ipv4 = []
    for l in physiques:
        mac = l.get("address", "")
        v4 = [a["local"] for a in l.get("addr_info", []) if a.get("family") == "inet"]
        ipv4 += v4
        aleatoire = bool(mac) and len(mac) == 17 and int(mac[:2], 16) & 2
        r("OK" if l.get("operstate") in ("UP", "UNKNOWN") else "ÉCHEC", f"Carte {l.get('ifname')}",
          f"{l.get('operstate', '?').lower()}, MAC {mac}{' (aléatoire)' if aleatoire else ''}, IPv4 {', '.join(v4) or 'aucune'}")
        if aleatoire and en_vm and not v4:
            causes.append(("La carte réseau de la VM utilise une adresse MAC aléatoire : VirtualBox peut refuser de lui répondre.",
                           f"sudo nmcli connection modify \"$(nmcli -g GENERAL.CONNECTION device show {l.get('ifname')})\" "
                           "ethernet.cloned-mac-address permanent && sudo nmcli device reapply " + l.get("ifname", "")))
    if not physiques:
        r("ÉCHEC", "Carte réseau", "aucune carte réseau détectée")
        causes.append(("Aucune carte réseau.", "VirtualBox : Configuration → Réseau → Carte 1 activée, « Câble branché » coché."))

    route = sortie_de(["ip", "-4", "route", "show", "default"]).strip()
    passerelle = (re.search(r"via (\S+)", route) or [None, None])[1]
    r("OK" if route else "ÉCHEC", "Route par défaut", route.split(" proto")[0] if route else "aucune")
    if not ipv4 and physiques:
        journal_nm = sortie_de(["journalctl", "-u", "NetworkManager", "-b", "--no-pager", "-n", "300"])
        sans_bail = "no lease" in journal_nm or "timeout" in journal_nm.lower()
        r("ÉCHEC", "Adresse IPv4", "aucune" + (" : le serveur DHCP ne répond pas (« no lease »)" if sans_bail else ""))
        if en_vm:
            causes.append(("Le DHCP de VirtualBox ne répond pas (souvent après un changement de réseau, une veille ou un VPN sur le PC).",
                           "Éteignez la VM, quittez VirtualBox, redémarrez le PC. En attendant : sudo ip addr add 10.0.2.15/24 dev "
                           f"{physiques[0].get('ifname')} && sudo ip route add default via 10.0.2.2"))
        else:
            causes.append(("Pas d'adresse IPv4 : le réseau local ne répond pas.", "Vérifiez le câble ou le Wi-Fi, puis : sudo systemctl restart NetworkManager"))

    p_gw = ping(passerelle) if passerelle else False
    if passerelle:
        r("OK" if p_gw else "ATTENTION", "Passerelle", f"{passerelle} {'répond' if p_gw else 'ne répond pas au ping'}")
    p_net = ping("1.1.1.1")
    r("OK" if p_net else "ÉCHEC", "Internet (ping 1.1.1.1)", "répond" if p_net else "pas de réponse")
    https = joignable("1.1.1.1", 443)
    r("OK" if https else "ÉCHEC", "Internet (TCP 443)", "joignable" if https else "injoignable")
    try:
        ns = re.findall(r"^nameserver\s+(\S+)", Path("/etc/resolv.conf").read_text(), re.M)
    except OSError:
        ns = []
    r("OK" if ns else "ÉCHEC", "Serveurs DNS", ", ".join(ns) or "aucun")
    dns_sys = requete_dns(ns[0]) if ns else False
    r("OK" if dns_sys else "ÉCHEC", "DNS du système", f"{ns[0] if ns else '—'} : {'répond' if dns_sys else 'ne répond pas'}")
    dns_udp = requete_dns("1.1.1.1")
    dns_tcp = requete_dns("1.1.1.1", tcp=True)
    r("OK" if dns_udp else "ÉCHEC", "DNS 1.1.1.1 (UDP)", "répond" if dns_udp else "ne répond pas")
    r("OK" if dns_tcp else "ÉCHEC", "DNS 1.1.1.1 (TCP)", "répond" if dns_tcp else "ne répond pas")
    v6 = adresses_ipv6_actives()
    r("ATTENTION" if v6 else "OK", "IPv6", ("actif : " + ", ".join(f"{i} {a}" for i, a in v6[:3])) if v6 else "désactivé")

    if ks_actif and not vpns and not https:
        causes.insert(0, ("Le kill-switch est actif et aucun VPN n'est connecté : il bloque tout, c'est voulu.",
                          "Connectez le VPN (ou, juste pour une mise à jour : sudo kitsune-killswitch off, puis on)."))
    elif ipv4 and not p_net and not https and not causes:
        causes.append(("Adresse obtenue, mais rien ne sort : passerelle ou NAT en panne.",
                       "VirtualBox : redémarrez le PC hôte ; machine physique : redémarrez la box."))
    if (p_net or https) and not dns_sys:
        if dns_udp:
            causes.append(("Internet fonctionne, mais le serveur DNS configuré ne répond pas.",
                           "printf 'nameserver 1.1.1.1\\n' | sudo tee /etc/resolv.conf   (provisoire)"))
        elif dns_tcp:
            causes.append(("Les requêtes UDP sont bloquées (DNS en UDP impossible), le TCP passe.",
                           "printf 'nameserver 1.1.1.1\\noptions use-vc\\n' | sudo tee /etc/resolv.conf   (provisoire), "
                           "puis redémarrez le PC hôte (VirtualBox) ou vérifiez son pare-feu / antivirus / VPN."))
        else:
            causes.append(("Aucun serveur DNS ne répond, ni en UDP ni en TCP.",
                           "Redémarrez le PC hôte ; vérifiez qu'un pare-feu, un antivirus ou un VPN du PC ne filtre pas VirtualBox."))
    if v6:
        causes.append(("IPv6 actif : du trafic pourrait contourner un VPN IPv4.",
                       "sudo nmcli connection modify \"NOM DE LA CONNEXION\" ipv6.method disabled ; relancez sudo bash install.sh puis redémarrez."))

    print()
    if not causes:
        ok("Réseau en bon état." + ("" if vpns else " (Aucun VPN : connectez-le avant d'enquêter.)"))
    for titre, remede in causes:
        avert(f"Cause probable : {titre}")
        print(f"      → {remede}")
    if any(x[0] == "ÉCHEC" for x in resultats):
        sys.exit(1)


# --------------------------------------------------------------------------- version et mises à jour
FICHIER_MAJ = STATE_DIR / "maj.json"


def depot_source():
    """(propriétaire/dépôt, branche) du clone GitHub d'où Kitsune a été installé."""
    if CFG.get("depot"):
        return CFG["depot"], CFG.get("branche", "main")
    try:
        src = Path("/etc/kitsune/source").read_text(encoding="utf-8").strip()
    except OSError:
        return None, None
    url = sortie_de(["git", "-C", src, "remote", "get-url", "origin"]).strip()
    m = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$", url)
    branche = sortie_de(["git", "-C", src, "rev-parse", "--abbrev-ref", "HEAD"]).strip() or "main"
    return (m.group(1) if m else None), branche


def cle_version(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))


def lire_maj():
    """Dernier résultat connu (sans réseau) : pour l'interface."""
    cache = charger_json(FICHIER_MAJ, {})
    return {**cache, "locale": VERSION, "disponible": cle_version(cache.get("distante")) > cle_version(VERSION)} if cache else None


def etat_maj(rafraichir=False):
    cache = charger_json(FICHIER_MAJ, {})
    if not rafraichir and cache and time.time() - float(cache.get("epoch") or 0) < 6 * 3600:
        return {**cache, "locale": VERSION, "disponible": cle_version(cache.get("distante")) > cle_version(VERSION)}
    depot, branche = depot_source()
    res = {"epoch": time.time(), "depot": depot, "distante": None, "erreur": None}
    if not depot:
        res["erreur"] = "dépôt d'origine inconnu"
    else:
        try:
            req = urllib.request.Request(f"https://raw.githubusercontent.com/{depot}/{branche}/bin/enquete", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                tete = r.read(6000).decode("utf-8", "replace")
            m = re.search(r'^VERSION = "([^"]+)"', tete, re.M)
            res["distante"] = m.group(1) if m else None
            if res["distante"] and cle_version(res["distante"]) > cle_version(VERSION):
                res["nouveautes"] = recuperer_nouveautes(depot, branche, res["distante"])
        except (OSError, ValueError) as e:
            res["erreur"] = str(e)[:120]
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_MAJ.write_text(json.dumps(res), encoding="utf-8")
    return {**res, "locale": VERSION, "disponible": cle_version(res["distante"]) > cle_version(VERSION)}


def cmd_version(a):
    e = etat_maj(rafraichir=True)
    print(f"  Kitsune installé : {VERSION}")
    if e.get("distante"):
        print(f"  Sur GitHub ({e['depot']}) : {e['distante']}")
    if e.get("disponible"):
        avert(f"Nouvelle version disponible : sudo kitsune-maj kitsune   (retour possible : sudo kitsune-maj retour)")
    elif e.get("distante"):
        ok("Kitsune est à jour.")
    else:
        info(f"Vérification impossible : {e.get('erreur')}")


def cmd_diagnostic(_a):
    resultats = []

    def r(etat, sujet, detail):
        resultats.append((etat, sujet, detail))

    vpns = interfaces_vpn()
    r("OK" if vpns else "ÉCHEC", "VPN", ", ".join(vpns) or "aucune interface VPN active")

    ips = []
    for url in (CFG["url_verif_ip"], "https://ifconfig.co/json"):
        try:
            data = _http_json(url, timeout=8)
            ips.append((data.get("ip"), (data.get("country") or data.get("country_iso") or "").upper()))
        except Exception:  # noqa: BLE001
            pass
    if not ips:
        r("ATTENTION", "IP publique", "impossible à vérifier")
    elif len({i for i, _ in ips}) > 1:
        r("ATTENTION", "IP publique", "réponses différentes selon le service : " + ", ".join(f"{i} ({p})" for i, p in ips))
    else:
        r("OK", "IP publique", f"{ips[0][0]} ({ips[0][1] or '?'})")

    try:
        ns = re.findall(r"^nameserver\s+(\S+)", Path("/etc/resolv.conf").read_text(), re.M)
    except OSError:
        ns = []
    if any(x.startswith("192.168.") for x in ns):
        r("ATTENTION", "DNS", f"{', '.join(ns)} : serveur de la box/du réseau local, possible fuite DNS hors VPN")
    else:
        r("OK" if ns else "ATTENTION", "DNS", ", ".join(ns) or "aucun serveur lu")

    v6 = adresses_ipv6_actives()
    r("ATTENTION" if v6 else "OK", "IPv6", f"actif sur {', '.join(sorted({i for i, _ in v6}))} : risque de fuite hors tunnel IPv4"
      if v6 else "désactivé")

    ks = "/usr/local/sbin/kitsune-killswitch"
    if os.path.exists(ks):
        rc = subprocess.run(["sudo", "-n", ks, "status"], capture_output=True).returncode
        r({0: "OK", 3: "ÉCHEC"}.get(rc, "ATTENTION"), "Kill-switch",
          {0: "actif", 3: "inactif : sudo kitsune-killswitch on"}.get(rc, "état inconnu : sudo kitsune-killswitch status"))
    else:
        r("ATTENTION", "Kill-switch", "non installé")

    racine_fs = sortie_de(["findmnt", "-n", "-o", "SOURCE", "/"]).strip()
    types_fs = sortie_de(["lsblk", "-s", "-n", "-o", "TYPE", racine_fs]).split() if racine_fs else []
    if types_fs:
        r("OK" if "crypt" in types_fs else "ATTENTION", "Disque de la VM",
          "chiffré (LUKS)" if "crypt" in types_fs else "non chiffré : qui récupère le fichier de la VM lit tout, sauf les enquêtes chiffrées "
          "(voir le guide, « Chiffrer le disque »)")
    r("OK" if shutil.which("firejail") else "ATTENTION", "Bac à sable", "firejail présent" if shutil.which("firejail") else "firejail absent")
    pol = any(Path(p).is_file() for p in ("/etc/firefox/policies/policies.json", "/usr/lib/firefox-esr/distribution/policies.json"))
    r("OK" if pol else "ATTENTION", "Politiques Firefox", "installées" if pol else "absentes")
    tz = os.environ.get("TZ") or (Path("/etc/timezone").read_text().strip() if Path("/etc/timezone").is_file() else "?")
    r("OK" if tz in ("UTC", "Etc/UTC") else "ATTENTION", "Fuseau système", tz)
    hote = os.uname().nodename
    r("OK" if hote in ("workstation", "localhost", "debian") else "ATTENTION", "Nom d'hôte", hote)

    teintes = {"OK": "32", "ATTENTION": "33", "ÉCHEC": "31"}
    print(coul("Diagnostic d'anonymat du poste", "1"))
    for etat, sujet, detail in resultats:
        print(f"  {coul(etat.ljust(9), teintes[etat])} {sujet:<20} {detail}")
    echecs = sum(1 for x in resultats if x[0] == "ÉCHEC")
    print("\n  À compléter dans le navigateur d'une enquête : https://ipleak.net et https://browserleaks.com/webrtc")
    if echecs:
        sys.exit(1)


# --------------------------------------------------------------------------- 1.9 : journal d'erreurs
FICHIER_ERREURS = STATE_DIR / "erreurs.log"
TAILLE_MAX_ERREURS = 1_000_000


def _anonymiser_trace(texte):
    """Retire de la trace ce qui pourrait identifier l'analyste ou une cible : dossier personnel, adresses e-mail."""
    t = texte.replace(str(Path.home()), "~")
    return re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "<e-mail>", t)


def noter_erreur(origine, exc=None, contexte=""):
    """Ajoute une erreur inattendue au journal d'erreurs (rotation à 1 Mo). Ne lève jamais d'exception."""
    import traceback
    try:
        FICHIER_ERREURS.parent.mkdir(parents=True, exist_ok=True)
        if FICHIER_ERREURS.is_file() and FICHIER_ERREURS.stat().st_size > TAILLE_MAX_ERREURS:
            FICHIER_ERREURS.replace(FICHIER_ERREURS.with_suffix(".log.1"))
        trace = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)) if exc else ""
        with open(FICHIER_ERREURS, "a", encoding="utf-8") as f:
            f.write(f"=== {horodatage()} — Kitsune {VERSION} — {origine}\n")
            if contexte:
                f.write(f"contexte : {_anonymiser_trace(contexte)}\n")
            f.write(_anonymiser_trace(trace) + "\n")
    except Exception:  # noqa: BLE001
        pass


def lire_erreurs(n=20):
    if not FICHIER_ERREURS.is_file():
        return []
    blocs = FICHIER_ERREURS.read_text(encoding="utf-8", errors="replace").split("=== ")
    res = []
    for b in blocs[1:]:
        tete, _, reste = b.partition("\n")
        derniere = [l for l in reste.strip().splitlines() if l.strip()][-1:] or [""]
        res.append({"entete": tete.strip(), "resume": derniere[0][:200], "detail": reste.strip()})
    return res[-n:]


def cmd_erreurs(a):
    if a.effacer:
        for f in (FICHIER_ERREURS, FICHIER_ERREURS.with_suffix(".log.1")):
            f.unlink(missing_ok=True)
        return ok("Journal d'erreurs vidé.")
    L = lire_erreurs(a.nombre)
    if not L:
        return ok("Aucune erreur inattendue enregistrée.")
    for x in L:
        print(coul(x["entete"], "1;31"))
        print("   " + (x["detail"] if a.detail else x["resume"]).replace("\n", "\n   "))
    info(f"Journal complet : {FICHIER_ERREURS} (dossier personnel et e-mails masqués : vous pouvez le transmettre pour un diagnostic).")


# --------------------------------------------------------------------------- 1.9 : autotest du poste (en conditions réelles)
def _commande_ok(cmd, delai=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=delai, stdin=subprocess.DEVNULL)
        sortie = (r.stdout + r.stderr).strip()
        return r.returncode == 0, sortie.splitlines()[0][:100] if sortie else ""
    except (OSError, subprocess.SubprocessError) as err:
        return False, str(err)[:100]


def autotest(reseau_ok=True):
    """Vérifie le poste réel : ce que l'essai automatique (sans réseau, sans VM) ne peut pas voir."""
    R = []

    def note(cat, nom, etat, detail="", remede=""):
        R.append({"categorie": cat, "nom": nom, "etat": etat, "detail": detail, "remede": remede})

    # Système
    osr = Path("/etc/os-release").read_text(encoding="utf-8") if Path("/etc/os-release").is_file() else ""
    m = re.search(r'PRETTY_NAME="([^"]+)"', osr)
    note("Système", "Distribution", "ok" if "Debian" in osr else "avert", m.group(1) if m else "inconnue",
         "" if "Debian" in osr else "Kitsune est prévu pour Debian 13.")
    note("Système", "Python", "ok" if sys.version_info >= (3, 11) else "avert", sys.version.split()[0])
    libre = shutil.disk_usage(str(Path.home())).free / 1e9
    note("Système", "Espace libre", "ok" if libre > 5 else "ko" if libre < 1 else "avert", f"{libre:.1f} Go",
         "" if libre > 5 else "Archivez ou supprimez d'anciennes enquêtes, ou agrandissez le disque de la VM.")
    try:
        mem = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1)) / 1e6
        note("Système", "Mémoire", "ok" if mem >= 3.5 else "avert", f"{mem:.1f} Go", "" if mem >= 3.5 else "Donnez au moins 4 Go à la VM.")
    except (OSError, AttributeError):
        pass
    if shutil.which("timedatectl"):
        okn, s_ = _commande_ok(["timedatectl", "show", "-p", "NTPSynchronized", "--value"])
        note("Système", "Horloge synchronisée", "ok" if s_.strip() == "yes" else "avert", s_.strip() or "?",
             "" if s_.strip() == "yes" else "Une horloge fausse fausse les horodatages : vérifiez la synchronisation (VPN actif).")
    # Kitsune
    note("Kitsune", "Version", "ok", VERSION)
    parties = sorted(p.name for p in (WS_HOME / "lib" / "enquete").glob("[0-9][0-9]-*.py"))
    note("Kitsune", "Fichiers de l'outil", "ok" if len(parties) >= 20 else "ko", f"{len(parties)} partie(s) dans lib/enquete",
         "" if len(parties) >= 20 else "Installation incomplète : sudo bash install.sh")
    src = Path("/etc/kitsune/source").read_text().strip() if Path("/etc/kitsune/source").is_file() else ""
    if src:
        origine = sortie_de(["git", "-C", src, "remote", "get-url", "origin"]).strip()
        note("Kitsune", "Dépôt source (mises à jour)", "ok" if origine.startswith("https://github.com/") else "avert",
             origine or f"{src} sans origine git", "" if origine.startswith("https://") else "La mise à jour intégrée a besoin d'un dépôt git cloné en https.")
    else:
        note("Kitsune", "Dépôt source (mises à jour)", "avert", "inconnu", "Relancez sudo bash install.sh depuis le dossier cloné.")
    err = lire_erreurs(1000)
    note("Kitsune", "Erreurs inattendues", "ok" if not err else "avert", f"{len(err)} enregistrée(s)",
         "" if not err else "enquete erreurs : voir le détail (à transmettre en cas de souci).")
    # Navigateur
    fx = binaire_firefox()
    if fx:
        okv, v = _commande_ok([fx, "--version"], 30)
        note("Navigateur", "Firefox", "ok" if okv else "avert", v or fx)
    else:
        note("Navigateur", "Firefox", "ko", "introuvable", "sudo apt install firefox-esr")
    src_ext = WS_HOME / "firefox" / "capture" / "manifest.json"
    try:
        json.loads(src_ext.read_text(encoding="utf-8"))
        note("Navigateur", "Extension de capture", "ok", "manifeste valide")
    except (OSError, ValueError) as err_:
        note("Navigateur", "Extension de capture", "ko", str(err_)[:80], "Réinstallez Kitsune.")
    # Isolation
    if shutil.which("firejail"):
        okf, s_ = _commande_ok(["firejail", "--quiet", "--noprofile", "--private-tmp", "true"], 30)
        note("Isolation", "firejail (bac à sable)", "ok" if okf else "ko", "fonctionne" if okf else s_,
             "" if okf else "Le navigateur et les outils tourneraient sans bac à sable : sudo apt install --reinstall firejail")
    else:
        note("Isolation", "firejail (bac à sable)", "ko", "absent", "sudo apt install firejail")
    okg = bool(shutil.which("gocryptfs"))
    note("Isolation", "gocryptfs (enquêtes chiffrées)", "ok" if okg else "ko", "présent" if okg else "absent", "" if okg else "sudo apt install gocryptfs")
    fuse = Path("/etc/fuse.conf").read_text() if Path("/etc/fuse.conf").is_file() else ""
    note("Isolation", "Coffres visibles du navigateur", "ok" if re.search(r"^\s*user_allow_other", fuse, re.M) else "avert",
         "user_allow_other" if "user_allow_other" in fuse else "non activé", "" if "user_allow_other" in fuse else "sudo bash install.sh (règle /etc/fuse.conf)")
    # Réseau
    vpns = interfaces_vpn()
    note("Réseau", "VPN", "ok" if vpns else "avert", ", ".join(vpns) if vpns else "aucun tunnel actif",
         "" if vpns else "Connectez le VPN (les contrôles réseau suivants sont limités).")
    if shutil.which("systemctl"):
        _o, ks = _commande_ok(["systemctl", "is-active", "kitsune-killswitch"])
        note("Réseau", "Kill-switch", "ok" if ks.strip() == "active" else "avert", ks.strip() or "?",
             "" if ks.strip() == "active" else "sudo kitsune-killswitch on (ou l'assistant de configuration)")
    v6 = adresses_ipv6_actives()
    note("Réseau", "IPv6", "ok" if not v6 else "ko", "coupé" if not v6 else f"{len(v6)} adresse(s) globale(s)",
         "" if not v6 else "Fuite possible hors VPN : sudo bash install.sh (désactivation IPv6) puis redémarrage.")
    import socket
    try:
        socket.getaddrinfo("github.com", 443)
        note("Réseau", "Résolution DNS", "ok", "github.com résolu")
    except OSError as err_:
        note("Réseau", "Résolution DNS", "ko" if vpns else "info", str(err_)[:80], "enquete reseau : diagnostic détaillé")
    if vpns and reseau_ok:
        ip, pays, e_ = ip_publique()
        note("Réseau", "Sortie Internet", "ok" if pays else "avert", f"pays de sortie {pays}" if pays else (e_ or "?")[:80],
             "" if pays else "enquete reseau")
    # Tor
    tor = shutil.which("tor") or Path("/usr/sbin/tor").exists()
    note("Tor", "Tor (sortie par enquête)", "ok" if tor else "avert", "installé" if tor else "absent", "" if tor else "sudo bash install.sh")
    if tor and shutil.which("systemctl"):
        _o, en = _commande_ok(["systemctl", "is-enabled", "tor"])
        note("Tor", "Tor désactivé au démarrage", "ok" if en.strip() in ("disabled", "masked") else "avert", en.strip() or "?",
             "" if en.strip() in ("disabled", "masked") else "Tor démarre avec le système : sudo systemctl disable --now tor")
        note("Tor", "Démarrage de Tor sans mot de passe", "ok" if Path("/etc/sudoers.d/kitsune-tor").exists() else "avert",
             "règle sudo présente" if Path("/etc/sudoers.d/kitsune-tor").exists() else "règle absente", "sudo bash install.sh")
    # Bibliothèques et programmes
    for nom, test, remede, optionnel in (
            ("Pillow (images)", lambda: __import__("PIL") and True, "sudo apt install python3-pil", False),
            ("libphonenumber (numéros)", lambda: __import__("phonenumbers") and True, "sudo apt install python3-phonenumbers", False),
            ("Graphviz (graphe)", lambda: bool(shutil.which("dot")), "sudo apt install graphviz", False),
            ("WeasyPrint (PDF)", lambda: bool(shutil.which("weasyprint")), "sudo apt install weasyprint", False),
            ("GnuPG (signature)", lambda: bool(shutil.which("gpg")), "sudo apt install gnupg", False),
            ("OpenSSL (horodatage)", lambda: bool(shutil.which("openssl")), "sudo apt install openssl", False),
            ("ExifTool (métadonnées)", lambda: bool(shutil.which("exiftool")), "sudo apt install libimage-exiftool-perl", False),
            ("Tesseract (OCR)", lambda: bool(shutil.which("tesseract")), "sudo apt install tesseract-ocr tesseract-ocr-fra", False),
            ("dnstwist (sosies de domaine)", lambda: bool(shutil.which("dnstwist")), "sudo kitsune-maj", False),
            ("c2patool (signatures C2PA)", lambda: bool(shutil.which("c2patool")), "facultatif : publications contentauth/c2pa-rs", True),
            ("Ollama (IA locale)", lambda: bool(shutil.which("ollama")), "facultatif : sudo bash install.sh --avec-ia", True)):
        try:
            present = bool(test())
        except ImportError:
            present = False
        note("Programmes", nom, "ok" if present else ("option" if optionnel else "avert"), "présent" if present else "absent",
             "" if present else remede)
    if shutil.which("tesseract"):
        r_ = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True)
        note("Programmes", "OCR en français", "ok" if "fra" in r_.stdout else "avert", "fra" if "fra" in r_.stdout else "langue fra absente",
             "" if "fra" in r_.stdout else "sudo apt install tesseract-ocr-fra")
    # Données
    rac = racine()
    if rac.is_dir():
        mode = rac.stat().st_mode & 0o777
        note("Données", "Dossier des enquêtes", "ok" if not mode & 0o007 else "avert", f"{rac} (droits {mode:o})",
             "" if not mode & 0o007 else f"chmod 700 {rac}")
        n = len(list(rac.glob("*/enquete.json")))
        note("Données", "Enquêtes", "info", f"{n} enquête(s)")
    der = charger_json(FICHIER_SAUVEGARDE, {}) or {}
    note("Données", "Dernière sauvegarde", "ok" if der.get("date") else "avert", der.get("date") or "jamais",
         "" if der.get("date") else "Carte « Sauvegarde » de l'accueil (ou sauvegarde automatique).")
    s_ = lire_sante() or {}
    if s_.get("resultats"):
        c = {k: sum(1 for x in s_["resultats"] if x["etat"] == k) for k in ("ok", "erreur", "absent")}
        note("Outils OSINT", "Santé des outils", "ok" if not c["erreur"] else "avert",
             f"{c['ok']} ok, {c['erreur']} en erreur, {c['absent']} absent(s) — vérifié le {s_.get('date', '?')}",
             "" if not c["erreur"] else "icône « Mettre à jour Kitsune », puis enquete outils")
    else:
        note("Outils OSINT", "Santé des outils", "avert", "jamais vérifiée", "enquete outils")
    return R


def cmd_autotest(a):
    R = autotest(reseau_ok=not a.hors_ligne)
    sym = {"ok": coul("ok", "32"), "avert": coul("à voir", "33"), "ko": coul("ÉCHEC", "1;31"), "info": coul("info", "36"),
           "option": coul("option", "2")}
    cat = None
    for x in R:
        if x["categorie"] != cat:
            cat = x["categorie"]
            print(coul(cat, "1"))
        print(f"  {sym[x['etat']]:<17} {x['nom']:<36} {x['detail']}")
        if x["remede"] and x["etat"] in ("ko", "avert"):
            print(f"  {'':<8} → {x['remede']}")
    n_ko = sum(1 for x in R if x["etat"] == "ko")
    n_av = sum(1 for x in R if x["etat"] == "avert")
    lignes = [f"Autotest Kitsune {VERSION} — {horodatage()}"] + [
        f"[{x['etat']}] {x['categorie']} / {x['nom']} : {x['detail']}" + (f" → {x['remede']}" if x["remede"] else "") for x in R]
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    f = STATE_DIR / f"autotest-{horodatage_fichier()}.txt"
    f.write_text(_anonymiser_trace("\n".join(lignes)) + "\n", encoding="utf-8")
    (STATE_DIR / "autotest.json").write_text(json.dumps({"date": horodatage(), "resultats": R}, ensure_ascii=False), encoding="utf-8")
    print()
    (ok if not n_ko and not n_av else avert if not n_ko else erreur_douce)(
        f"{len(R)} contrôle(s) : {n_ko} échec(s), {n_av} point(s) à voir. Rapport : {f} (sans adresse IP ni dossier personnel).")
    return R


def erreur_douce(m):
    print(coul("[x] ", "1;31") + m)
