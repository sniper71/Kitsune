# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — sauvegarde chiffrée et transmission
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- sauvegarde chiffrée
IGNORER_SAUVEGARDE = {"cache2", "startupCache", "thumbnails", "safebrowsing", "crashes", "minidumps", "storage.sqlite-wal"}
FICHIER_SAUVEGARDE = STATE_DIR / "sauvegarde.json"


def supports_amovibles():
    """Clés USB et disques externes montés (/media/UTILISATEUR/…, /run/media/…)."""
    res = []
    for base in (Path("/media") / getpass.getuser(), Path("/run/media") / getpass.getuser(), Path("/media")):
        if base.is_dir():
            for p in sorted(base.iterdir()):
                if p.is_dir() and os.path.ismount(p) and os.access(p, os.W_OK) and str(p) not in res:
                    res.append(str(p))
    return res


def _gpg_symetrique(args_sortie, mdp, entree_fichier=None, entree_flux=None):
    """gpg --symmetric / --decrypt avec la phrase de passe par un tube (jamais sur la ligne de commande)."""
    r_, w_ = os.pipe()
    os.write(w_, (mdp + "\n").encode())
    os.close(w_)
    cmd = ["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase-fd", str(r_)] + args_sortie
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE if entree_flux else None, stdout=subprocess.PIPE if entree_flux is False else None,
                         stderr=subprocess.PIPE, pass_fds=(r_,))
    os.close(r_)
    return p


def contenu_sauvegarde(slugs, avec_repertoires=True):
    """(chemin absolu, nom dans l'archive) : les coffres chiffrés sont sauvegardés CHIFFRÉS, jamais leur contenu déverrouillé."""
    r = racine()
    elements = []
    for s_ in slugs:
        if est_chiffree(s_):
            elements += [(dossier_coffres() / s_, f".coffres/{s_}"), (dossier_coffres() / f"{s_}.json", f".coffres/{s_}.json")]
        elif (r / s_).is_dir():
            elements.append((r / s_, s_))
    if avec_repertoires:
        for s_ in (PERSONAS, CLES):
            if est_chiffree(s_):
                elements += [(dossier_coffres() / s_, f".coffres/{s_}"), (dossier_coffres() / f"{s_}.json", f".coffres/{s_}.json")]
            elif (r / s_).is_dir():
                elements.append((r / s_, s_))
    return [(a_, b_) for a_, b_ in elements if a_.exists()]


def cmd_sauvegarder(a):
    if not shutil.which("gpg"):
        erreur("gpg absent.")
    if a.toutes or not a.enquetes:
        slugs = sorted({f.parent.name for f in racine().glob("*/enquete.json")} | {c["slug"] for c in index_coffres()} - {PERSONAS, CLES})
    else:
        slugs = [slug(x) for x in a.enquetes]
    dest = a.vers
    if not dest:
        supports = supports_amovibles()
        if len(supports) == 1:
            dest = supports[0]
        else:
            erreur("Précisez la destination avec --vers DOSSIER" + (f" (supports détectés : {', '.join(supports)})" if supports
                   else " (aucune clé USB ni disque externe détecté : branchez-le et rendez-le accessible à la VM)."))
    dest = Path(dest).expanduser()
    if not dest.is_dir():
        erreur(f"Destination introuvable : {dest}")
    elements = contenu_sauvegarde(slugs, avec_repertoires=a.toutes or not a.enquetes)
    if not elements:
        erreur("Rien à sauvegarder.")
    mdp = lire_mdp(a, confirmer=True)
    sortie = dest / f"kitsune-sauvegarde-{horodatage_fichier()}.tar.gpg"
    tmp = sortie.with_suffix(".tmp")

    def filtre(ti):
        return None if set(Path(ti.name).parts) & IGNORER_SAUVEGARDE else ti

    p = _gpg_symetrique(["--symmetric", "--cipher-algo", "AES256", "--compress-algo", "none", "--output", str(tmp)],
                        mdp, entree_flux=True)
    try:
        with tarfile.open(fileobj=p.stdin, mode="w|gz") as t:
            for chemin, nom in elements:
                t.add(chemin, arcname=nom, filter=filtre)
        p.stdin.close()
    except BrokenPipeError:
        pass
    if p.wait() != 0:
        tmp.unlink(missing_ok=True)
        erreur(f"Chiffrement impossible : {p.stderr.read().decode(errors='replace').strip()[-300:]}")
    tmp.replace(sortie)
    empreinte = sha256_fichier(sortie)
    Path(str(sortie) + ".sha256").write_text(f"{empreinte}  {sortie.name}\n", encoding="utf-8")
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_SAUVEGARDE.write_text(json.dumps({"date": horodatage(), "fichier": str(sortie), "enquetes": slugs}, ensure_ascii=False), encoding="utf-8")
    for s_ in slugs:
        if (racine() / s_ / "journal.md").is_file():
            journal(racine() / s_, f"Sauvegarde chiffrée : {sortie.name} (sha256 {empreinte[:16]}…)")
    ok(f"Sauvegarde chiffrée : {sortie} ({sortie.stat().st_size // 1024} Ko, {len(slugs)} enquête(s))")
    info("Les enquêtes chiffrées y sont restées chiffrées. Restauration : enquete restaurer FICHIER")


def cmd_restaurer(a):
    f = Path(a.fichier).expanduser()
    if not f.is_file():
        erreur(f"Fichier introuvable : {f}")
    par_cle = type_chiffrement(f) == "cle"
    if par_cle:
        secours = Path(a.cle_secours).expanduser() if a.cle_secours else f.parent / FICHIER_CLE_SECOURS
        essai = _gpg(["--list-secret-keys"]).stdout if shutil.which("gpg") else ""
        if not essai.strip() and not secours.is_file():
            erreur(f"Sauvegarde automatique : il faut la clé de secours ({FICHIER_CLE_SECOURS}, sur le même support) : --cle-secours FICHIER")
    mdp = None if par_cle else lire_mdp(a)
    racine().mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(racine().parent)) as t:
        archive = Path(t) / "s.tar.gz"
        if par_cle:
            r = _gpg(["--decrypt", "--output", str(archive), str(f)])
            if r.returncode != 0 and secours.is_file():
                info("Clé de ce poste absente : import de la clé de secours (mot de passe choisi à l'activation).")
                mdp_s = lire_mdp(a)
                cle_claire = Path(t) / "cle.asc"
                p = _gpg_symetrique(["--decrypt", "--output", str(cle_claire), str(secours)], mdp_s)
                if p.wait() != 0:
                    erreur("Clé de secours : mot de passe incorrect.")
                _gpg(["--import", str(cle_claire)])
                cle_claire.unlink()
                r = _gpg(["--decrypt", "--output", str(archive), str(f)])
            if r.returncode != 0:
                erreur("Déchiffrement impossible : cette sauvegarde a été faite pour une autre clé.")
        else:
            p = _gpg_symetrique(["--decrypt", "--output", str(archive), str(f)], mdp)
            if p.wait() != 0:
                erreur("Déchiffrement impossible (mot de passe incorrect ?).")
        restaurees, ignorees = [], []
        with tarfile.open(archive, "r:gz") as tar:
            membres = tar.getmembers()
            racines = sorted({Path(m.name).parts[0] if Path(m.name).parts[0] != ".coffres" else "/".join(Path(m.name).parts[:2]).removesuffix(".json")
                              for m in membres})
            for r_ in racines:
                cible = racine() / r_
                (ignorees if cible.exists() else restaurees).append(r_)
            garder = [m for m in membres if not any(m.name == x or m.name.startswith(x + "/") or m.name == x + ".json" for x in ignorees)]
            racine().mkdir(parents=True, exist_ok=True)
            tar.extractall(racine(), members=garder, filter="data")
    for r_ in restaurees:
        ok(f"Restaurée : {r_.removeprefix('.coffres/')}" + (" (chiffrée : enquete deverrouiller)" if r_.startswith(".coffres/") else ""))
    for r_ in ignorees:
        avert(f"Déjà présente, non écrasée : {r_.removeprefix('.coffres/')} (renommez ou archivez l'existante pour la restaurer)")


# --------------------------------------------------------------------------- transmettre une enquête à un collègue
EXCLUS_TRANSMISSION = {"navigateur", ".verrou-captures"}


def assurer_sous_cle_chiffrement():
    """La clé Kitsune signe les rapports ; pour recevoir des enquêtes, il lui faut aussi une sous-clé de chiffrement."""
    cle = cle_signature()
    if not cle:
        return None
    r = _gpg(["--list-keys", "--with-colons", cle["empreinte"]])
    if not re.search(r"^sub:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*:[^:]*e", r.stdout, re.M):
        _gpg(["--quick-add-key", cle["empreinte"], "cv25519", "encr", "3y"])
    return cle


def importer_cle(chemin):
    r = _gpg(["--import", "--import-options", "import-minimal", "--status-fd", "1", str(chemin)])
    fprs = re.findall(r"IMPORT_OK \d+ ([0-9A-F]{40})", r.stdout)
    if not fprs:
        raise RuntimeError("aucune clé publique valide dans ce fichier")
    return fprs[0]


def cmd_transmettre(a):
    d, meta = resoudre(a.enquete)
    cle = assurer_sous_cle_chiffrement() or creer_cle_signature("Analyste OSINT")
    if not a.pour and not a.mdp_stdin and not sys.stdin.isatty():
        erreur("Précisez --pour CLE-PUBLIQUE.asc (recommandé) ou un mot de passe.")
    dest = d / "exports" / "transmissions"
    dest.mkdir(parents=True, exist_ok=True)
    sortie = dest / f"{meta['slug']}_{horodatage_fichier()}.kitsune"
    lignes = registre_lignes(d)
    manifeste = {"format": "kitsune-transmission-1", "slug": meta["slug"], "nom": meta["nom"], "exporte_le": horodatage(),
                 "par": cle["identite"], "empreinte_expediteur": cle["empreinte"], "version": VERSION,
                 "preuves": len(lignes), "tete_registre": lignes[-1]["chaine"] if lignes else "",
                 "avec_persona": bool(a.avec_persona)}
    with tempfile.TemporaryDirectory() as t:
        tgz = Path(t) / "e.tar.gz"
        with tarfile.open(tgz, "w:gz") as tar:
            for f in sorted(d.iterdir()):
                if f.name in EXCLUS_TRANSMISSION or (f.name == "identite" and not a.avec_persona):
                    continue
                tar.add(f, arcname=f"{meta['slug']}/{f.name}")
            info_ = tarfile.TarInfo("manifeste.json")
            donnees = json.dumps(manifeste, ensure_ascii=False, indent=1).encode()
            info_.size = len(donnees)
            import io
            tar.addfile(info_, io.BytesIO(donnees))
        if a.pour:
            try:
                fpr = importer_cle(Path(a.pour).expanduser())
            except RuntimeError as e:
                erreur(f"Clé du destinataire : {e}")
            r = _gpg(["--trust-model", "always", "--sign", "--local-user", cle["empreinte"], "--encrypt", "--recipient", fpr,
                      "--output", str(sortie), str(tgz)])
            if r.returncode != 0:
                erreur(f"Chiffrement impossible : {r.stderr.strip()[-300:]}")
            pour = f"la clé {fpr}"
        else:
            mdp = lire_mdp(a, confirmer=True)
            r_, w_ = os.pipe()
            os.write(w_, (mdp + "\n").encode())
            os.close(w_)
            r = subprocess.run(["gpg", "--homedir", str(gnupg_kitsune()), "--batch", "--yes", "--pinentry-mode", "loopback",
                                "--passphrase-fd", str(r_), "--local-user", cle["empreinte"], "--sign", "--symmetric",
                                "--cipher-algo", "AES256", "--output", str(sortie), str(tgz)], pass_fds=(r_,), capture_output=True, text=True)
            os.close(r_)
            if r.returncode != 0:
                erreur(f"Chiffrement impossible : {r.stderr.strip()[-300:]}")
            pour = "mot de passe (à transmettre par un autre canal)"
    journal(d, f"Enquête transmise ({pour}) : `{sortie.relative_to(d)}` — sans le profil du navigateur"
               + ("" if a.avec_persona else " ni la fiche persona"))
    ok(f"Paquet prêt : {sortie}")
    info(f"Chiffré pour {pour}, signé par « {cle['identite']} » ({cle['empreinte']}). "
         "Le profil du navigateur (cookies, sessions de la persona) n'est jamais inclus.")


def cmd_recevoir(a):
    f = Path(a.fichier).expanduser()
    if not f.is_file():
        erreur(f"Fichier introuvable : {f}")
    assurer_sous_cle_chiffrement()
    with tempfile.TemporaryDirectory() as t:
        tgz = Path(t) / "e.tar.gz"
        args = ["gpg", "--homedir", str(gnupg_kitsune()), "--batch", "--yes", "--pinentry-mode", "loopback", "--status-fd", "2"]
        pass_fds = ()
        if a.mdp_stdin or (sys.stdin.isatty() and a.avec_mdp):
            mdp = lire_mdp(a)
            r_, w_ = os.pipe()
            os.write(w_, (mdp + "\n").encode())
            os.close(w_)
            args += ["--passphrase-fd", str(r_)]
            pass_fds = (r_,)
        else:
            args += ["--passphrase", ""]
        r = subprocess.run(args + ["--decrypt", "--output", str(tgz), str(f)], pass_fds=pass_fds, capture_output=True, text=True, errors="replace")
        for fd in pass_fds:
            os.close(fd)
        if r.returncode != 0 and not tgz.is_file():
            erreur("Déchiffrement impossible : paquet chiffré pour une autre clé, ou mot de passe manquant (--avec-mdp).")
        valide = re.search(r"VALIDSIG ([0-9A-F]{40})", r.stderr)
        inconnue = "NO_PUBKEY" in r.stderr or "ERRSIG" in r.stderr
        with tarfile.open(tgz, "r:gz") as tar:
            try:
                manifeste = json.loads(tar.extractfile("manifeste.json").read())
            except (KeyError, ValueError, AttributeError):
                erreur("Paquet invalide (manifeste absent).")
            s_ = slug(manifeste["slug"])
            cible, n = s_, 1
            while (racine() / cible).exists() or est_chiffree(cible):
                n += 1
                cible = f"{s_}-recue-{n}"
            membres = [m for m in tar.getmembers() if m.name.startswith(manifeste["slug"] + "/")]
            for m in membres:
                m.name = cible + m.name[len(manifeste["slug"]):]
            tar.extractall(racine(), members=membres, filter="data")
    d = racine() / cible
    meta = json.loads((d / "enquete.json").read_text(encoding="utf-8"))
    meta.update({"slug": cible, "recue_de": manifeste.get("par"), "recue_le": horodatage(), "chiffree": False,
                 "nom": f"{meta['nom']} (reçue)"})
    sauver_meta(d, meta)
    (d / "navigateur" / "Downloads").mkdir(parents=True, exist_ok=True)
    lignes, problemes = verifier_registre(d)
    tete_ok = (lignes[-1]["chaine"] if lignes else "") == manifeste.get("tete_registre", "")
    if valide:
        sig = f"signature valide de « {manifeste.get('par')} » (clé {valide.group(1)})"
        if valide.group(1) != manifeste.get("empreinte_expediteur"):
            sig += " — ATTENTION : ne correspond pas à l'expéditeur annoncé"
    elif inconnue:
        sig = (f"signature NON VÉRIFIÉE : clé de l'expéditeur inconnue ({manifeste.get('empreinte_expediteur')}). "
               "Importez-la : enquete signature importer CLE.asc, puis recevez à nouveau")
    else:
        sig = "paquet NON SIGNÉ"
    journal(d, f"Enquête reçue de « {manifeste.get('par')} » le {horodatage()} — {sig} — registre "
               + ("intègre" if not problemes and tete_ok else "NON CONFORME"))
    ok(f"Enquête reçue : « {meta['nom']} » → {d}")
    (ok if valide else avert)(sig[0].upper() + sig[1:] + ".")
    if problemes or not tete_ok:
        avert(f"Registre NON conforme ({len(problemes)} anomalie(s){'' if tete_ok else ', tête du registre différente du manifeste'}) : "
              "le paquet a pu être modifié.")
    else:
        ok(f"Registre intègre : {len(lignes)} preuve(s), identique à celui de l'expéditeur.")
    info("Pensez à chiffrer cette enquête chez vous : enquete chiffrer " + cible)
