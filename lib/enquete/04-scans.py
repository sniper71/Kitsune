# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — scans automatisés et outils intégrés
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- scans automatisés
def _http_json(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def interne_crtsh(q, _dossier):
    data = _http_json("https://crt.sh/?q=" + urllib.parse.quote("%." + q) + "&output=json", timeout=90)
    noms = set()
    for c in data:
        for n in str(c.get("name_value", "")).splitlines():
            n = n.strip().lower().lstrip("*.")
            if n.endswith(q.lower()):
                noms.add(n)
    return f"{len(noms)} nom(s) trouvés dans les certificats (crt.sh) :\n" + "\n".join(sorted(noms))


def interne_entreprises(q, _dossier):
    data = _http_json("https://recherche-entreprises.api.gouv.fr/search?per_page=10&q=" + urllib.parse.quote(q))
    out = [f"{data.get('total_results', '?')} résultat(s) — API Recherche d'entreprises (data.gouv.fr)\n"]
    for r in data.get("results", []):
        siege = r.get("siege") or {}
        out.append(f"■ {r.get('nom_complet')}  — SIREN {r.get('siren')}")
        out.append(f"  Créée le {r.get('date_creation')} · état {r.get('etat_administratif')} · "
                   f"activité {r.get('activite_principale')}")
        out.append(f"  Siège : {siege.get('adresse') or siege.get('geo_adresse') or '?'}")
        for dg in r.get("dirigeants", [])[:10]:
            nom = dg.get("denomination") or f"{dg.get('prenoms', '')} {dg.get('nom', '')}".strip()
            out.append(f"  - {nom} ({dg.get('qualite') or dg.get('type_dirigeant') or '?'})")
        out.append(f"  https://annuaire-entreprises.data.gouv.fr/entreprise/{r.get('siren')}\n")
    return "\n".join(out)


def interne_gps(q, _dossier):
    if not shutil.which("exiftool"):
        return "exiftool absent."
    r = subprocess.run(["exiftool", "-n", "-json", "-GPSLatitude", "-GPSLongitude", "-DateTimeOriginal", q],
                       capture_output=True, text=True, errors="replace", timeout=60)
    try:
        info_ = json.loads(r.stdout)[0]
    except (json.JSONDecodeError, IndexError):
        return "Aucune métadonnée lisible."
    lat, lon = info_.get("GPSLatitude"), info_.get("GPSLongitude")
    if lat is None or lon is None:
        return "Pas de coordonnées GPS dans le fichier (souvent supprimées par les réseaux sociaux)."
    return (f"Coordonnées GPS : {lat}, {lon}\nDate de prise de vue : {info_.get('DateTimeOriginal', '?')}\n"
            f"OpenStreetMap : https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=17/{lat}/{lon}\n"
            f"Google Maps   : https://www.google.com/maps?q={lat},{lon}\n")


# ---- cryptomonnaies : validation des sommes de contrôle (évite les faux positifs)
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _base58check(adr):
    n = 0
    for c in adr:
        if c not in B58:
            return False
        n = n * 58 + B58.index(c)
    brut = n.to_bytes(25, "big") if n.bit_length() <= 200 else b""
    return len(brut) == 25 and hashlib.sha256(hashlib.sha256(brut[:21]).digest()).digest()[:4] == brut[21:]


def _bech32(adr):
    adr = adr.lower()
    if not adr.startswith("bc1") or any(c not in BECH32 for c in adr[3:]):
        return False
    gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in [ord(x) >> 5 for x in "bc"] + [0] + [ord(x) & 31 for x in "bc"] + [BECH32.index(c) for c in adr[3:]]:
        b = chk >> 25
        chk = (chk & 0x1ffffff) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if ((b >> i) & 1) else 0
    return chk in (1, 0x2bc830a3)   # bech32 / bech32m


RE_BTC = re.compile(r"\b(bc1[ac-hj-np-z02-9]{11,71}|[13][1-9A-HJ-NP-Za-km-z]{25,34})\b")
RE_ETH = re.compile(r"\b0x[0-9a-fA-F]{40}\b")


def adresses_crypto(texte):
    res = []
    for m in RE_BTC.finditer(texte):
        a_ = m.group(1)
        if (_bech32(a_) if a_.lower().startswith("bc1") else _base58check(a_)):
            res.append(a_)
    res += [m.group(0) for m in RE_ETH.finditer(texte)]
    return res


def interne_crypto(q, _dossier):
    q = q.strip()
    chaine = "ethereum" if q.lower().startswith("0x") else "bitcoin"
    if chaine == "bitcoin" and not (_bech32(q) or _base58check(q)):
        return "Adresse Bitcoin invalide (somme de contrôle incorrecte)."
    cle = (lire_cles() or {}).get("blockchair") if (racine() / CLES).exists() or est_chiffree(CLES) else None
    data = _http_json(f"https://api.blockchair.com/{chaine}/dashboards/address/{urllib.parse.quote(q)}"
                      + (f"?key={urllib.parse.quote(cle)}" if cle else ""), timeout=60)
    info_ = ((data.get("data") or {}).get(q) or next(iter((data.get("data") or {}).values()), {})).get("address", {})
    if not info_:
        return "Aucune donnée retournée par Blockchair."
    lignes = [f"Chaîne : {chaine}", f"Adresse : {q}"]
    for cle, lib in (("balance", "Solde (unité de base)"), ("balance_usd", "Solde (USD)"), ("received", "Total reçu"),
                     ("received_usd", "Total reçu (USD)"), ("spent", "Total dépensé"), ("transaction_count", "Transactions"),
                     ("first_seen_receiving", "Première réception"), ("last_seen_receiving", "Dernière réception"),
                     ("last_seen_spending", "Dernière dépense"), ("type", "Type d'adresse")):
        if info_.get(cle) is not None:
            lignes.append(f"{lib} : {info_[cle]}")
    lignes.append(f"Explorer : https://blockchair.com/{chaine}/address/{q}")
    return "\n".join(lignes)


# ---- e-mails reçus (.eml) : en-têtes, parcours, authentification, liens, pièces jointes (mises en quarantaine)
RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def _ip_publique(ip):
    try:
        return ipaddress.ip_address(ip).is_global
    except ValueError:
        return False


def _ip_documentation(ip):
    try:
        return any(ipaddress.ip_address(ip) in ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24"))
    except ValueError:
        return False


def interne_eml(q, dossier):
    msg = email.message_from_bytes(Path(q).read_bytes(), policy=email.policy.default)
    out = ["== En-têtes principaux =="]
    for h_ in ("From", "Reply-To", "Return-Path", "Sender", "To", "Cc", "Subject", "Date", "Message-ID",
               "X-Mailer", "User-Agent", "X-Originating-IP", "List-Unsubscribe"):
        for v in msg.get_all(h_, []):
            out.append(f"{h_} : {v}")
    out.append("\n== Authentification (SPF / DKIM / DMARC) ==")
    auth = msg.get_all("Authentication-Results", []) + msg.get_all("Received-SPF", [])
    out += [str(x) for x in auth] or ["(aucun résultat d'authentification dans les en-têtes)"]
    out.append("\n== Parcours (du serveur le plus proche de l'expéditeur au destinataire) ==")
    recus = list(reversed(msg.get_all("Received", [])))
    for i, r in enumerate(recus, 1):
        r1 = " ".join(str(r).split())
        ips = [ip for ip in RE_IP.findall(r1) if _ip_publique(ip)]
        docs = [ip for ip in RE_IP.findall(r1) if _ip_documentation(ip)]
        out.append(f"{i:>2}. {r1}" + (f"\n    IP publiques : {', '.join(ips)}" if ips else "")
                   + (f"\n    IP (plage réservée aux exemples et exercices) : {', '.join(docs)}" if docs else ""))
    out.append("\n== Texte du message (extrait) ==")
    corps = msg.get_body(preferencelist=("plain", "html"))
    try:
        texte_corps = corps.get_content() if corps else ""
    except (LookupError, UnicodeDecodeError):
        texte_corps = ""
    if corps is not None and corps.get_content_type() == "text/html":
        texte_corps = re.sub(r"(?s)<[^>]+>", " ", texte_corps)
    out.append(re.sub(r"\n{3,}", "\n\n", texte_corps.strip())[:4000] or "(vide)")
    out.append("\n== Liens du message ==")
    liens = set()
    for part in msg.walk():
        if part.get_content_type() in ("text/plain", "text/html"):
            try:
                liens.update(RE_URL.findall(part.get_content()))
            except (LookupError, UnicodeDecodeError):
                pass
    out += sorted(liens) or ["(aucun)"]
    out.append("\n== Pièces jointes (copiées en quarantaine, NE PAS OUVRIR : utiliser « enquete securiser ») ==")
    qdir = Path(dossier) / "pieces-jointes"
    n = 0
    for part in msg.iter_attachments():
        donnees = part.get_payload(decode=True) or b""
        nom = Path(part.get_filename() or f"piece-{n + 1}").name
        n += 1
        qdir.mkdir(exist_ok=True)
        (qdir / f"{n:02d}_{nom}.quarantaine").write_bytes(donnees)
        out.append(f"{n}. {nom} — {part.get_content_type()} — {len(donnees)} octets — sha256 {hashlib.sha256(donnees).hexdigest()}")
    if not n:
        out.append("(aucune)")
    return "\n".join(out)


# type → liste de (nom, commande | fonction interne)
SCANS = {
    "pseudo": [("sherlock", ["sherlock", "{q}", "--print-found"]),
               ("maigret", ["maigret", "{q}"]),
               ("socialscan", ["socialscan", "{q}"]),
               ("social-analyzer", ["social-analyzer", "--username", "{q}"]),
               ("blackbird", ["blackbird", "--username", "{q}"])],
    "email": [("holehe", ["holehe", "{q}", "--only-used"]),
              ("h8mail", ["h8mail", "-t", "{q}"]),
              ("socialscan", ["socialscan", "{q}"]),
              ("blackbird", ["blackbird", "--email", "{q}"])],
    "telephone": [("numero-hors-ligne", lambda q, dd: interne_numero(q, dd)), ("phoneinfoga", ["phoneinfoga", "scan", "-n", "{q}"])],
    "domaine": [("whois", ["whois", "{q}"]),
                ("dns-ns", ["dig", "+short", "NS", "{q}"]),
                ("dns-a", ["dig", "+short", "A", "{q}"]),
                ("dns-mx", ["dig", "+short", "MX", "{q}"]),
                ("dns-txt", ["dig", "+short", "TXT", "{q}"]),
                ("crtsh", interne_crtsh),
                ("subfinder", ["subfinder", "-silent", "-d", "{q}"]),
                ("theharvester", ["theHarvester", "-d", "{q}", "-b", "crtsh,duckduckgo"]),
                ("dnstwist", ["dnstwist", "--registered", "{q}"]),
                ("gau", ["gau", "--subs", "{q}"])],
    "image": [("exiftool", ["exiftool", "-a", "-G1", "{q}"]),
              ("gps", interne_gps),
              ("ocr", ["tesseract", "{q}", "stdout", "-l", "fra+eng"])],
    "organisation": [("recherche-entreprises", interne_entreprises)],
    "ip": [("whois", ["whois", "{q}"]), ("dns-inverse", ["dig", "+short", "-x", "{q}"]),
           ("ipinfo", lambda q, d_: json.dumps(_http_json(f"https://ipinfo.io/{urllib.parse.quote(q)}/json", timeout=30), indent=1, ensure_ascii=False))],
    "crypto": [("blockchair", lambda q, d_: interne_crypto(q, d_))],
    "eml": [("analyse-eml", lambda q, d_: interne_eml(q, d_))],
    "media": [("mediainfo", ["mediainfo", "{q}"]),
              ("exiftool", ["exiftool", "-a", "-G1", "{q}"]),
              ("transcription", ["whisper-ctranslate2", "{q}", "--model", CFG.get("modele_transcription", "small"),
                                 "--output_dir", ".", "--output_format", "txt"])],
}
SCAN_LOCAL = {"image", "eml", "media"}   # n'interrogent pas Internet (sauf téléchargement initial du modèle de transcription)
SCAN_FICHIER = {"image": "image analysée", "eml": "e-mail analysé", "media": "média analysé"}


def cmd_scan(a):
    d, meta = resoudre(a.enquete)
    type_, valeur = a.type, a.valeur.strip()
    if type_ not in SCAN_LOCAL:
        verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    cible = valeur
    if type_ in SCAN_FICHIER:
        src = Path(valeur).expanduser()
        if not src.is_file():
            erreur(f"Fichier introuvable : {src}")
        connus = {l["sha256"] for l in registre_lignes(d)}
        if d.resolve() not in src.resolve().parents or sha256_fichier(src) not in connus:
            dest = d / "preuves" / f"{horodatage_fichier()}_{src.name}"
            shutil.copy2(src, dest)
            enregistrer_preuve(d, dest, source=a.source or str(src), note=f"{SCAN_FICHIER[type_]} (original)")
            src = dest
        cible = str(src.resolve())
        valeur = src.name
    dossier = d / "exports" / "scans" / f"{horodatage_fichier()}_{type_}_{slug(valeur)[:40] or 'x'}"
    dossier.mkdir(parents=True)

    print(coul(f"Scan {type_} : {valeur}", "1"))
    bilan = []
    cles_scan = env_cles()
    cfg_cles = configs_cles(dossier) if cles_scan else {}
    if cfg_cles:
        import atexit
        atexit.register(shutil.rmtree, dossier / ".cles-temporaires", True)   # même en cas d'interruption
    env_scan = {**os.environ, **cles_scan}
    if cles_scan:
        info(f"Coffre des clés déverrouillé : {len(cles_scan)} clé(s) API transmise(s) aux outils.")
    for nom, outil in SCANS[type_]:
        sortie = dossier / f"{nom}.txt"
        debut = horodatage()
        if callable(outil):
            try:
                texte, code = outil(cible, dossier), 0
            except Exception as e:  # noqa: BLE001
                texte, code = f"Erreur : {e}", 1
            entete = f"# {nom} (intégré) — cible : {cible}\n# début {debut}\n\n"
        else:
            if not shutil.which(outil[0]):
                print(f"  {coul('absent', '33')}  {nom}  (non installé)")
                bilan.append(f"{nom}: absent")
                continue
            cmd = [x.replace("{q}", cible) for x in outil] + cfg_cles.get(nom, [])
            prefixe = bac_a_sable(dossier, cible if type_ in SCAN_FICHIER else None)
            print(f"  …       {nom}", end="\r", flush=True)
            try:
                r = subprocess.run(prefixe + cmd, cwd=dossier, capture_output=True, text=True, errors="replace", timeout=a.delai, env=env_scan)
                if prefixe and r.returncode != 0 and not r.stdout.strip() and r.stderr.lstrip().startswith("Error"):
                    # firejail a refusé de démarrer (environnement inhabituel) : on le signale et on relance sans
                    avert(f"{nom} : bac à sable indisponible ({r.stderr.strip().splitlines()[0][:120]}), exécution directe.")
                    prefixe = []
                    r = subprocess.run(cmd, cwd=dossier, capture_output=True, text=True, errors="replace", timeout=a.delai, env=env_scan)
                texte, code = r.stdout + ("\n--- stderr ---\n" + r.stderr if r.stderr.strip() else ""), r.returncode
            except subprocess.TimeoutExpired:
                texte, code = f"Délai dépassé ({a.delai} s).", 124
            entete = (f"# {' '.join(cmd)}\n# début {debut} — fin {horodatage()} — code retour {code}"
                      f" — bac à sable : {'oui' if prefixe else 'non'}\n\n")
        sortie.write_text(entete + texte, encoding="utf-8")
        etat = coul("ok", "32") if code == 0 else coul(f"code {code}", "33")
        print(f"  {etat:<7} {nom:<22} {len(texte.splitlines())} ligne(s)")
        bilan.append(f"{nom}: {code}")
    shutil.rmtree(dossier / ".cles-temporaires", ignore_errors=True)   # jamais de clé dans les preuves
    for f in sorted(dossier.rglob("*")):
        if f.is_file():
            enregistrer_preuve(d, f, source=f"scan {type_} {valeur}", note="sortie d'outil")
    sel_type = type_ if type_ in SEL_TYPES else "autre"
    sel, _ = ajouter_selecteur(d, sel_type, valeur, source="scan")
    marquer_selecteur(d, valeur, "explore")
    gps = dossier / "gps.txt"
    if gps.is_file():
        m = re.search(r"Coordonnées GPS : (-?[\d.]+), (-?[\d.]+)", gps.read_text(encoding="utf-8"))
        if m:
            ajouter_selecteur(d, "coordonnees", f"{m.group(1)}, {m.group(2)}", source=f"GPS de l'image {valeur}",
                              lie_a=sel["id"])
            info(f"Coordonnées GPS ajoutées aux pistes : {m.group(1)}, {m.group(2)} (onglet Carte de l'interface)")
    journal(d, f"Scan {type_} « {valeur} » — {', '.join(bilan)} — résultats : `{dossier.relative_to(d)}`")
    ok(f"Résultats : {dossier}")
    annoncer_entites(d, dossier)
