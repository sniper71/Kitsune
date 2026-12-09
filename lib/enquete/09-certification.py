# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — horodatage certifié, signature, cotation, veille sur cible
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- horodatage certifié (RFC 3161)
TSA_DEFAUT = ["http://timestamp.digicert.com", "https://freetsa.org/tsr"]


def _openssl(args, entree=None):
    if not shutil.which("openssl"):
        raise RuntimeError("openssl absent")
    return subprocess.run(["openssl"] + args, input=entree, capture_output=True, timeout=90)


def lire_jeton(tsr):
    r = _openssl(["ts", "-reply", "-in", str(tsr), "-text"])
    t = r.stdout.decode("utf-8", "replace")
    date = re.search(r"Time stamp:\s*(.+)", t)
    tsa = re.search(r"TSA:\s*(.+)", t)
    statut = re.search(r"Status:\s*(.+)", t)
    return {"date": date.group(1).strip() if date else "?", "tsa": tsa.group(1).strip() if tsa else "?",
            "statut": statut.group(1).strip() if statut else "?"}


def verifier_jeton(donnees, tsr):
    args = ["ts", "-verify", "-data", str(donnees), "-in", str(tsr), "-CApath", "/etc/ssl/certs"]
    if CFG.get("tsa_ca"):
        args += ["-CAfile", os.path.expanduser(CFG["tsa_ca"])]
    r = _openssl(args)
    sortie = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    if r.returncode == 0:
        return True, "vérifié"
    if "message imprint mismatch" in sortie.lower():
        return False, "LE FICHIER NE CORRESPOND PLUS au jeton (modifié depuis l'horodatage)"
    return False, "jeton présent, mais chaîne de certificats non vérifiable ici : " + (sortie.splitlines() or ["?"])[-1][:150]


def demander_jeton(donnees, tsr):
    """Demande un jeton d'horodatage RFC 3161 : seule l'empreinte SHA-256 du fichier est envoyée à l'autorité."""
    tsq = _openssl(["ts", "-query", "-data", str(donnees), "-sha256", "-cert"]).stdout
    if not tsq:
        raise RuntimeError("requête d'horodatage impossible à construire")
    erreurs = []
    for url in CFG.get("tsa") or TSA_DEFAUT:
        try:
            req = urllib.request.Request(url, data=tsq, headers={"Content-Type": "application/timestamp-query", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                tsr.write_bytes(r.read())
            if "Granted" not in lire_jeton(tsr)["statut"]:
                raise RuntimeError("demande refusée par l'autorité")
            return url
        except Exception as e:  # noqa: BLE001
            tsr.unlink(missing_ok=True)
            erreurs.append(f"{url} : {e}")
    raise RuntimeError(" ; ".join(erreurs))


def liste_horodatages(d):
    sources = {l["fichier"]: l["source"] for l in registre_lignes(d)}
    res = []
    for tsr in sorted((d / "preuves" / "horodatages").glob("*.tsr")):
        donnees = tsr.with_suffix("")
        try:
            j = lire_jeton(tsr)
            valide, detail = verifier_jeton(donnees, tsr) if donnees.is_file() else (False, "fichier horodaté introuvable")
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            j, valide, detail = {"date": "?", "tsa": "?"}, False, str(e)
        tsa = j["tsa"] if j["tsa"] not in ("?", "unspecified") else sources.get(tsr.relative_to(d).as_posix(), "?")
        res.append({"fichier": donnees.relative_to(d).as_posix(), "jeton": tsr.relative_to(d).as_posix(),
                    "date": j["date"], "tsa": tsa, "valide": valide, "detail": detail})
    return res


def horodater(d, fichier=None):
    """Horodate une copie figée du registre des preuves (par défaut) ou un fichier ; renvoie (copie, jeton, autorité)."""
    if CFG["vpn_obligatoire"] and not interfaces_vpn():
        raise RuntimeError("VPN requis pour contacter l'autorité d'horodatage (vpn_obligatoire).")
    dest = d / "preuves" / "horodatages"
    dest.mkdir(parents=True, exist_ok=True)
    src = Path(fichier) if fichier else d / "preuves" / "registre.csv"
    if not src.is_file():
        raise RuntimeError(f"fichier introuvable : {src}")
    copie = dest / f"{horodatage_fichier()}_{src.name}"
    shutil.copy2(src, copie)
    tsr = copie.with_name(copie.name + ".tsr")
    try:
        url = demander_jeton(copie, tsr)
    except RuntimeError:
        copie.unlink(missing_ok=True)
        raise
    j = lire_jeton(tsr)
    enregistrer_preuve(d, tsr, source=url, note=f"horodatage certifié RFC 3161 de {copie.name} ({j['date']})")
    journal(d, f"Horodatage certifié de `{copie.relative_to(d)}` par {url} : {j['date']}")
    return copie, tsr, url


def cmd_horodater(a):
    d, meta = resoudre(a.enquete)
    try:
        copie, tsr, url = horodater(d, a.fichier)
    except RuntimeError as e:
        erreur(f"Horodatage impossible : {e}")
    j = lire_jeton(tsr)
    ok(f"Horodatage certifié : {j['date']} par {url}")
    print(f"    copie figée : {copie.relative_to(d)}\n    jeton       : {tsr.relative_to(d)}")
    valide, detail = verifier_jeton(copie, tsr)
    (ok if valide else avert)(f"Vérification du jeton : {detail}")


# --------------------------------------------------------------------------- signature des rapports (GnuPG)
def gnupg_kitsune():
    h_ = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "kitsune" / "gnupg"
    h_.mkdir(parents=True, exist_ok=True)
    os.chmod(h_, 0o700)
    return h_


def _gpg(args, entree=None):
    if not shutil.which("gpg"):
        raise RuntimeError("gpg absent")
    return subprocess.run(["gpg", "--homedir", str(gnupg_kitsune()), "--batch", "--yes", "--pinentry-mode", "loopback",
                           "--passphrase", ""] + args, input=entree, capture_output=True, text=True, errors="replace", timeout=120)


def cle_signature():
    try:
        r = _gpg(["--list-secret-keys", "--with-colons"])
    except RuntimeError:
        return None
    fpr = re.search(r"^fpr:+([0-9A-F]{40}):", r.stdout, re.M)
    uid = re.search(r"^uid:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:([^:]*):", r.stdout, re.M)
    return {"empreinte": fpr.group(1), "identite": uid.group(1) if uid else "?"} if fpr else None


def creer_cle_signature(nom):
    r = _gpg(["--quick-generate-key", f"{nom} (Kitsune)", "ed25519", "sign,cert", "3y"])
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-300:])
    return assurer_sous_cle_chiffrement()


def exporter_cle_publique(dest_dossier):
    cle = cle_signature()
    f = Path(dest_dossier) / f"cle-publique-{cle['empreinte'][-8:]}.asc"
    f.write_text(_gpg(["--armor", "--export", cle["empreinte"]]).stdout, encoding="utf-8")
    return f


def signer_fichier(f):
    r = _gpg(["--armor", "--detach-sign", "--output", str(f) + ".asc", str(f)])
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-300:])
    return Path(str(f) + ".asc")


def cmd_signature(a):
    cle = cle_signature()
    if a.action == "init":
        if cle and not a.forcer:
            ok(f"Clé de signature déjà présente : {cle['identite']} — {cle['empreinte']}")
            return
        nom = a.nom or demander("Nom qui apparaîtra sur la signature (ex. « Analyste OSINT », ou votre nom)", "Analyste OSINT")
        cle = creer_cle_signature(nom)
        ok(f"Clé de signature créée : {cle['identite']}")
    if not cle and a.action != "importer":
        erreur("Aucune clé de signature : enquete signature init")
    if cle:
        print(f"  Identité  : {cle['identite']}\n  Empreinte : {cle['empreinte']}")
    if a.action == "importer":
        if not a.fichier:
            erreur("Usage : enquete signature importer CLE-PUBLIQUE.asc")
        try:
            fpr = importer_cle(Path(a.fichier).expanduser())
        except RuntimeError as e:
            erreur(str(e))
        ok(f"Clé d'un collègue importée : {fpr}")
        info("Vérifiez cette empreinte avec lui par un autre canal (téléphone, en personne).")
        return
    if a.action == "exporter":
        assurer_sous_cle_chiffrement()
        f = exporter_cle_publique(Path.cwd())
        ok(f"Clé publique exportée : {f}  (à transmettre avec vos rapports)")
    else:
        info("Communiquez cette empreinte à vos destinataires par un autre canal : elle prouve que la clé est bien la vôtre.")


# --------------------------------------------------------------------------- cotation des sources
def coter_valide(code):
    code = (code or "").strip().upper()
    if code and not re.fullmatch(r"[A-F][1-6]", code):
        erreur("Cotation invalide : une lettre A–F (fiabilité de la source) suivie d'un chiffre 1–6 (crédibilité), ex. B2.")
    return code


def cotations_preuves(d):
    return {l["numero"]: l for l in lire_csv(d / "cotations-preuves.csv")}


def libelle_cotation(code):
    return f"{FIABILITE[code[0]]} ; {CREDIBILITE[code[1]]}" if re.fullmatch(r"[A-F][1-6]", code or "") else ""


def coter(d, cible, code, commentaire=""):
    code = coter_valide(code)
    cible = cible.strip().upper().removeprefix("PREUVE:").removeprefix("#")
    if re.fullmatch(r"S\d{3,}", cible):
        lignes = selecteurs(d)
        x = next((l for l in lignes if l["id"] == cible), None)
        if not x:
            erreur(f"Piste {cible} inconnue.")
        x["cotation"] = code
        if commentaire:
            x["note"] = (x.get("note") + " · " if x.get("note") else "") + f"cotation : {commentaire}"
        ecrire_csv(d / "selecteurs.csv", SEL_CHAMPS, lignes)
        quoi = f"piste {cible} « {x['valeur']} »"
    else:
        num = cible.removeprefix("P")
        if not num.isdigit() or not 1 <= int(num) <= len(registre_lignes(d)):
            erreur("Cible inconnue : une piste (S001) ou un numéro de preuve (P3, ou 3).")
        cot = cotations_preuves(d)
        cot[num] = {"numero": num, "cotation": code, "commentaire": commentaire, "date": horodatage()}
        ecrire_csv(d / "cotations-preuves.csv", ["numero", "cotation", "commentaire", "date"],
                   sorted(cot.values(), key=lambda l: int(l["numero"])))
        quoi = f"preuve n° {num}"
    journal(d, f"Cotation de la {quoi} : {code or '(retirée)'}" + (f" — {libelle_cotation(code)}" if code else "")
            + (f" — {commentaire}" if commentaire else ""))
    return quoi


def cmd_coter(a):
    d, _ = resoudre(a.enquete)
    quoi = coter(d, a.cible, a.code, a.commentaire or "")
    ok(f"{quoi[0].upper() + quoi[1:]} cotée {a.code.upper()}" + (f" : {libelle_cotation(a.code.upper())}" if a.code else " (cotation retirée)"))



# --------------------------------------------------------------------------- veille sur cible (surveillance)
TYPES_SURVEILLABLES = ("url", "pseudo", "email", "telephone", "domaine", "organisation", "crypto")


def charger_surveillance(d):
    return charger_json(d / "surveillance.json", {})


def sauver_surveillance(d, data):
    (d / "surveillance.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def texte_visible(contenu_html):
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", contenu_html)
    t = re.sub(r"(?s)<br\s*/?>|</(p|div|li|tr|h\d|section|article)>", "\n", t)
    t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    return "\n".join(l for l in (re.sub(r"[ \t ]+", " ", x).strip() for x in t.splitlines()) if l)


def _verifier_url(d, sid, url, dossier, precedent):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            brut, code = r.read(8 * 1024 * 1024), r.status
    except urllib.error.HTTPError as e:
        brut, code = b"", e.code
    texte = texte_visible(brut.decode("utf-8", "replace")) if brut else f"(page indisponible : HTTP {code})"
    empreinte = hashlib.sha256(texte.encode("utf-8")).hexdigest()
    if precedent and precedent.get("empreinte") == empreinte:
        return None, precedent
    dossier.mkdir(parents=True, exist_ok=True)
    instant, n_ = horodatage_fichier(), 1
    while (dossier / f"{instant}_page.txt").exists():
        n_ += 1
        instant = f"{horodatage_fichier()}-{n_}"
    etat = {"empreinte": empreinte, "elements": [], "fichier": f"{instant}_page.txt"}
    (dossier / f"{instant}_page.txt").write_text(f"# {url}\n# relevé {horodatage()} — HTTP {code}\n\n{texte}\n", encoding="utf-8")
    enregistrer_preuve(d, dossier / f"{instant}_page.txt", source=url, note=f"veille {sid} : texte de la page")
    if brut:
        (dossier / f"{instant}_page.html").write_bytes(brut)
        enregistrer_preuve(d, dossier / f"{instant}_page.html", source=url, note=f"veille {sid} : page brute")
    if not precedent:
        return "état initial enregistré", etat
    ancien = dossier / precedent["fichier"] if precedent.get("fichier") and (dossier / precedent["fichier"]).is_file() else None
    import difflib
    diff = list(difflib.unified_diff(ancien.read_text(encoding="utf-8").splitlines()[3:] if ancien else [],
                                     texte.splitlines(), "avant", "après", lineterm="", n=1))
    ajouts = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
    retraits = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
    (dossier / f"{instant}_changements.diff").write_text("\n".join(diff) + "\n", encoding="utf-8")
    enregistrer_preuve(d, dossier / f"{instant}_changements.diff", source=url, note=f"veille {sid} : changements")
    return f"la page a changé (+{ajouts} / -{retraits} lignes)", etat


def _verifier_scan(d, sid, type_, valeur, dossier, precedent):
    avant = set(p.name for p in (d / "exports" / "scans").glob("*")) if (d / "exports" / "scans").is_dir() else set()
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "scan", "-e", d.name, type_, valeur, "--forcer"],
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
    nouveaux = sorted(p for p in (d / "exports" / "scans").glob("*") if p.name not in avant and p.is_dir())
    if not nouveaux:
        raise RuntimeError("le scan n'a rien produit")
    elements = sorted({f"{x['type']}: {x['valeur']}" for x in extraire_entites(nouveaux[-1])} - {f"{type_}: {valeur}"})
    if not precedent:
        return f"état initial : {len(elements)} élément(s) relevé(s)", {"elements": elements, "scan": nouveaux[-1].name}
    anciens = set(precedent.get("elements") or [])
    plus, moins = sorted(set(elements) - anciens), sorted(anciens - set(elements))
    if not plus and not moins:
        return None, {"elements": elements, "scan": nouveaux[-1].name}
    dossier.mkdir(parents=True, exist_ok=True)
    f = dossier / f"{horodatage_fichier()}_changements.txt"
    f.write_text(f"# Veille {sid} : {type_} « {valeur} » — {horodatage()}\n# scan : exports/scans/{nouveaux[-1].name}\n\n"
                 + "".join(f"+ {x}\n" for x in plus) + "".join(f"- {x}\n" for x in moins), encoding="utf-8")
    enregistrer_preuve(d, f, source=f"veille {type_} {valeur}", note=f"veille {sid} : changements")
    return f"{len(plus)} nouvel(s) élément(s), {len(moins)} disparu(s)", {"elements": elements, "scan": nouveaux[-1].name}


def verifier_surveillance(d, sid, forcer=False):
    """Contrôle une piste surveillée ; renvoie le message de changement, ou None s'il n'y a rien de neuf."""
    data = charger_surveillance(d)
    s_ = data.get(sid)
    sel = next((l for l in selecteurs(d) if l["id"] == sid.split("~")[0]), None)
    if not s_ or not sel:
        return None
    if not forcer and s_.get("dernier"):
        ecoule = (maintenant() - dt.datetime.fromisoformat(s_["dernier"])).total_seconds() / 3600
        if ecoule < float(s_.get("frequence_h") or 24):
            return None
    dossier = d / "exports" / "surveillance" / sid.replace("~", "-")
    precedent = s_.get("etat")
    try:
        if s_.get("mode") == "sosies":
            msg, etat = _verifier_sosies(d, sid, sel["valeur"], dossier, precedent)
        elif sel["type"] == "url":
            msg, etat = _verifier_url(d, sid, sel["valeur"], dossier, precedent)
        else:
            msg, etat = _verifier_scan(d, sid, sel["type"], sel["valeur"], dossier, precedent)
    except Exception as e:  # noqa: BLE001
        s_["erreur"] = str(e)[:200]
        s_["dernier"] = maintenant().isoformat()
        sauver_surveillance(d, data)
        journal(d, f"Veille {sid} : contrôle impossible ({e})")
        return None
    s_.update({"dernier": maintenant().isoformat(), "etat": etat, "erreur": ""})
    if msg and precedent:
        s_["dernier_changement"] = maintenant().isoformat()
        s_["changements"] = int(s_.get("changements") or 0) + 1
        s_["a_lire"] = True
    sauver_surveillance(d, data)
    if msg:
        journal(d, f"Veille {sid} ({sel['type']} « {sel['valeur']} ») : {msg}")
    return msg if precedent else None


def cmd_surveiller(a):
    if a.action == "lancer" and a.toutes:
        return surveiller_tout(a)
    d, meta = resoudre(a.enquete)
    data = charger_surveillance(d)
    sels = {l["id"]: l for l in selecteurs(d)}
    if a.action in ("ajouter", "retirer", "vu"):
        sid = (a.piste or "").upper()
        if sid not in sels:
            erreur(f"Piste « {a.piste} » inconnue (voir : enquete pistes --tout).")
        if a.action == "ajouter":
            if sels[sid]["type"] not in TYPES_SURVEILLABLES:
                erreur(f"Type « {sels[sid]['type']} » non surveillable (possibles : {', '.join(TYPES_SURVEILLABLES)}).")
            data[sid] = {**data.get(sid, {}), "depuis": data.get(sid, {}).get("depuis") or maintenant().isoformat(),
                         "frequence_h": a.frequence}
            journal(d, f"Veille activée sur {sid} ({sels[sid]['type']} « {sels[sid]['valeur']} »), toutes les {a.frequence} h.")
            ok(f"{sid} surveillée toutes les {a.frequence} h. Premier relevé : enquete surveiller lancer")
        elif a.action == "vu":
            if sid in data:
                data[sid]["a_lire"] = False
        else:
            data.pop(sid, None)
            journal(d, f"Veille retirée de {sid}.")
            ok(f"{sid} n'est plus surveillée.")
        sauver_surveillance(d, data)
        return
    if a.action == "lancer":
        if CFG["vpn_obligatoire"] and not interfaces_vpn():
            erreur("VPN requis pour la veille.")
        for sid in list(data):
            info(f"Contrôle de {sid}…")
            msg = verifier_surveillance(d, sid, forcer=True)
            (avert if msg else ok)(f"{sid} : {msg or 'rien de nouveau'}")
        return
    if not data:
        info("Aucune piste surveillée. Ajouter : enquete surveiller ajouter S001 [--frequence 24]")
    for sid, s_ in data.items():
        x = sels.get(sid, {})
        print(f"  {coul(sid, '1')} {x.get('type', '?')} « {x.get('valeur', '?')} » — toutes les {s_.get('frequence_h')} h — "
              f"dernier contrôle : {(s_.get('dernier') or 'jamais')[:16]} — changements : {s_.get('changements', 0)}"
              + (coul("  NOUVEAU", "1;31") if s_.get("a_lire") else "") + (f"  (erreur : {s_['erreur']})" if s_.get("erreur") else ""))


def surveiller_tout(a):
    """Tâche planifiée : contrôle les pistes surveillées des enquêtes déverrouillées, si le VPN est actif."""
    try:
        r_ = sauvegarde_auto_si_due()     # locale : ne dépend pas du VPN
        if r_:
            ok(f"Sauvegarde automatique : {r_[0]}")
    except (RuntimeError, OSError) as err:
        avert(f"Sauvegarde automatique impossible : {err}")
        notifier("Kitsune : sauvegarde automatique impossible", str(err)[:200], urgent=True)
    vpns = interfaces_vpn()
    if CFG["vpn_obligatoire"] and not vpns:
        return info("Veille reportée : VPN inactif.")
    ip, pays, _ = ip_publique()
    total = []
    for f in sorted(racine().glob("*/surveillance.json")):
        d = f.parent
        try:
            meta = json.loads((d / "enquete.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if meta.get("statut") == "archivee":
            continue
        if meta.get("vpn") and meta["vpn"] not in vpns:
            journal(d, f"Veille reportée : interface VPN {meta['vpn']} inactive.")
            continue
        if meta.get("pays") and pays and pays != meta["pays"].upper():
            journal(d, f"Veille reportée : sortie {pays} ≠ pays prévu {meta['pays']}.")
            continue
        for sid in list(charger_surveillance(d)):
            msg = verifier_surveillance(d, sid, forcer=getattr(a, "forcer", False))
            if msg:
                total.append(f"{meta['nom']} — {sid} : {msg}")
    for t in total:
        print(t)
    if total:
        notifier("Kitsune : changements détectés", "\n".join(total[:6]) + ("\n…" if len(total) > 6 else ""))
