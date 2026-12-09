# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — enquêtes chiffrées (gocryptfs)
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- chiffrement par enquête (gocryptfs)
def dossier_coffres():
    return racine() / ".coffres"


def est_chiffree(s):
    return (dossier_coffres() / s / "gocryptfs.conf").is_file()


def points_de_montage():
    try:
        with open("/proc/self/mounts", encoding="utf-8") as f:
            return {l.split()[1].replace("\\040", " ") for l in f if len(l.split()) > 1}
    except OSError:
        return set()


def est_montee(s):
    p = racine() / s
    return os.path.ismount(p) or str(p.resolve()) in points_de_montage()


def coffre_verrouille(s):
    return est_chiffree(s) and not est_montee(s)


def index_coffres():
    res = []
    if dossier_coffres().is_dir():
        for f in sorted(dossier_coffres().glob("*.json")):
            try:
                res.append(json.loads(f.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                pass
    return res


def lire_mdp(a=None, confirmer=False):
    """Mot de passe d'une enquête chiffrée : depuis l'entrée standard (--mdp-stdin, interface) ou saisi au clavier."""
    if getattr(a, "mdp_stdin", False) or not sys.stdin.isatty():
        mdp = sys.stdin.readline().rstrip("\n")
    else:
        mdp = getpass.getpass("  Mot de passe de l'enquête : ")
        if confirmer and getpass.getpass("  Confirmez : ") != mdp:
            erreur("Les deux mots de passe diffèrent.")
    if not mdp:
        erreur("Mot de passe vide.")
    if confirmer and len(mdp) < 10:
        erreur("Mot de passe trop court : 10 caractères minimum (une phrase de passe est idéale).")
    return mdp


def allow_other_actif():
    try:
        return any(l.strip() == "user_allow_other" for l in open("/etc/fuse.conf", encoding="utf-8"))
    except OSError:
        return False


def _gocryptfs():
    g = shutil.which("gocryptfs")
    if not g:
        erreur("gocryptfs n'est pas installé : sudo apt install gocryptfs")
    return g


def creer_coffre(s, nom, mdp):
    chiffre, clair = dossier_coffres() / s, racine() / s
    chiffre.mkdir(parents=True)
    os.chmod(dossier_coffres(), 0o700)
    r = subprocess.run([_gocryptfs(), "-init", "-q", str(chiffre)], input=mdp + "\n", capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        shutil.rmtree(chiffre, ignore_errors=True)
        erreur(f"Création du coffre impossible : {r.stderr.strip() or r.stdout.strip()}")
    cle = re.search(r"[0-9a-f]{8}(?:-[0-9a-f]{8}){7}", r.stdout + r.stderr)
    (dossier_coffres() / f"{s}.json").write_text(json.dumps({"slug": s, "nom": nom, "chiffree": True,
                                                              "couleur": None}, ensure_ascii=False), encoding="utf-8")
    clair.mkdir(parents=True, exist_ok=True)
    monter_coffre(s, mdp)
    os.chmod(clair, 0o700)
    ok("Coffre chiffré créé (gocryptfs, AES-256-GCM).")
    if cle:
        print(coul("  Clé de secours (seul moyen de récupérer ces données si vous perdez le mot de passe) :", "33"))
        print(f"    {cle.group(0)}")
        print("  → Rangez-la dans KeePassXC, puis effacez ce terminal. Elle ne sera plus jamais affichée.")


def monter_coffre(s, mdp):
    if est_montee(s):
        return
    clair = racine() / s
    clair.mkdir(parents=True, exist_ok=True)
    if any(clair.iterdir()):
        erreur(f"Le point de montage {clair} n'est pas vide : déverrouillage refusé.")
    opts = ["-allow_other"] if allow_other_actif() else []   # nécessaire pour le bac à sable firejail
    r = subprocess.run([_gocryptfs(), "-q"] + opts + [str(dossier_coffres() / s), str(clair)],
                       input=mdp + "\n", capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        msg = (r.stderr + r.stdout).strip()
        erreur("Mot de passe incorrect." if "password" in msg.lower() or r.returncode == 12 else f"Déverrouillage impossible : {msg}")


def demonter_coffre(s, paresseux=False):
    if not est_montee(s):
        return True
    outil = shutil.which("fusermount3") or shutil.which("fusermount") or "fusermount"
    for _ in range(5):
        r = subprocess.run([outil, "-u"] + (["-z"] if paresseux else []) + [str(racine() / s)], capture_output=True, text=True, errors="replace")
        if r.returncode == 0:
            return True
        time.sleep(1)
    avert(f"Verrouillage impossible : des fichiers de l'enquête sont encore ouverts ({r.stderr.strip()}). "
          "Fermez le navigateur et les fichiers ouverts, puis : enquete verrouiller " + s)
    return False


def cmd_deverrouiller(a):
    s = slug(a.nom)
    if not est_chiffree(s):
        erreur("Cette enquête n'est pas chiffrée.")
    if est_montee(s):
        info("Déjà déverrouillée.")
        return
    monter_coffre(s, lire_mdp(a))
    journal(racine() / s, "Coffre déverrouillé.")
    ok(f"Enquête « {s} » déverrouillée.")


def cmd_verrouiller(a):
    cibles = [e["slug"] for e in index_coffres() if est_montee(e["slug"])] if a.tout else [slug(a.nom or "")]
    if not a.tout and not a.nom:
        erreur("Précisez l'enquête, ou --tout.")
    act = (active() or {}).get("slug")
    for s in cibles:
        if not est_chiffree(s):
            avert(f"« {s} » n'est pas chiffrée.")
            continue
        if not est_montee(s):
            continue
        if s == act:
            fermer_navigateur(s)
            noter_temps(racine() / s, active())
            ACTIVE_FILE.unlink(missing_ok=True)
            journal(racine() / s, "PANIQUE : session coupée et enquête verrouillée." if a.panique
                    else "Session fermée par verrouillage.")
            time.sleep(0.5)
        elif a.panique:
            journal(racine() / s, "PANIQUE : enquête verrouillée.")
        if demonter_coffre(s, paresseux=a.panique):
            ok(f"« {s} » verrouillée.")
    if a.panique or a.tout:
        for s_, x in sessions_isolees().items():
            fermer_navigateur(s_)
            if (racine() / s_ / "journal.md").is_file():
                noter_temps(racine() / s_, x)
                journal(racine() / s_, "PANIQUE : session isolée coupée." if a.panique else "Session isolée fermée par verrouillage.")
            try:
                netns("demonter", x.get("vpn_isole") or "")
            except RuntimeError:
                pass
            (DOSSIER_SESSIONS / f"{s_}.json").unlink(missing_ok=True)
    if a.panique:
        ACTIVE_FILE.unlink(missing_ok=True)


def migrer_vers_coffre(d, s_, nom, couleur, mdp):
    """Copie un dossier en clair dans un nouveau coffre chiffré, vérifie, supprime l'original. Renvoie la clé de secours."""
    temp = dossier_coffres() / f".migration-{s_}"
    chiffre = dossier_coffres() / s_
    chiffre.mkdir(parents=True)
    r = subprocess.run([_gocryptfs(), "-init", "-q", str(chiffre)], input=mdp + "\n", capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        shutil.rmtree(chiffre, ignore_errors=True)
        erreur(f"Création du coffre impossible : {r.stderr.strip()}")
    cle = re.search(r"[0-9a-f]{8}(?:-[0-9a-f]{8}){7}", r.stdout + r.stderr)
    temp.mkdir()
    r = subprocess.run([_gocryptfs(), "-q", str(chiffre), str(temp)], input=mdp + "\n", capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        erreur(f"Montage impossible : {r.stderr.strip()}")
    info("Copie des données dans le coffre…")
    shutil.copytree(d, temp, dirs_exist_ok=True, symlinks=True)
    os.chmod(temp, 0o700)
    erreurs = [p.relative_to(d) for p in d.rglob("*") if p.is_file() and not p.is_symlink()
               and (not (temp / p.relative_to(d)).is_file() or sha256_fichier(p) != sha256_fichier(temp / p.relative_to(d)))]
    outil = shutil.which("fusermount3") or shutil.which("fusermount") or "fusermount"
    subprocess.run([outil, "-u", str(temp)], capture_output=True)
    temp.rmdir()
    if erreurs:
        erreur(f"Copie incomplète ({len(erreurs)} fichier(s)) : données laissées en clair, coffre à supprimer : {chiffre}")
    ancien = d.with_name(f".{s_}.en-clair-a-supprimer")
    d.rename(ancien)
    (dossier_coffres() / f"{s_}.json").write_text(json.dumps({"slug": s_, "nom": nom, "chiffree": True, "couleur": couleur},
                                                             ensure_ascii=False), encoding="utf-8")
    monter_coffre(s_, mdp)
    shutil.rmtree(ancien)
    avert("Sur un disque SSD ou virtuel, des traces de l'ancienne copie peuvent subsister dans l'espace libre "
          "(preparer-image.sh le remplit de zéros ; sinon, chiffrez aussi le disque).")
    return cle.group(0) if cle else None


def afficher_cle(cle):
    if cle:
        print(coul("  Clé de secours (seul moyen de récupérer les données si vous perdez le mot de passe) :", "33"))
        print(f"    {cle}\n  → Rangez-la dans KeePassXC. Elle ne sera plus jamais affichée.")


def cmd_chiffrer(a):
    """Convertit une enquête en clair en enquête chiffrée."""
    d, meta = charger_meta(a.nom)
    s_ = meta["slug"]
    if est_chiffree(s_):
        erreur("Cette enquête est déjà chiffrée.")
    if (active() or {}).get("slug") == s_:
        erreur("Fermez d'abord la session : enquete fermer")
    cle = migrer_vers_coffre(d, s_, meta["nom"], meta.get("couleur"), lire_mdp(a, confirmer=True))
    meta["chiffree"] = True
    sauver_meta(d, meta)
    journal(d, "Enquête convertie en enquête chiffrée.")
    ok("Enquête chiffrée. L'ancienne copie en clair a été supprimée.")
    afficher_cle(cle)
