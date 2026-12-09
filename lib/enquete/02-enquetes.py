# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — commandes de base : créer, ouvrir, fermer, preuves, captures, archives
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- commandes
def cmd_nouvelle(a):
    s = slug(a.nom)
    if not s:
        erreur("Nom d'enquête invalide.")
    d = racine() / s
    if d.exists() or (dossier_coffres() / s).exists():
        erreur(f"L'enquête « {s} » existe déjà : {d}")
    print(coul(f"Nouvelle enquête « {a.nom} »", "1"))
    modele = getattr(a, "modele", None)
    if modele and not a.type:
        a.type = MODELES[modele][0]
    type_ = a.type or demander("Type de cible (" + "/".join(TYPES) + ")", "personne", list(TYPES))
    persona = a.persona if a.persona is not None else demander("Persona (identité fictive) dédiée", "aucune")
    pays = a.pays if a.pays is not None else demander("Pays de sortie VPN attendu, code ISO (vide = pas de contrôle)", "")
    vpn = a.vpn if a.vpn is not None else demander("Interface VPN dédiée, ex. wg-fr (vide = n'importe laquelle)", "")
    description = a.description if a.description is not None else demander("Objet de l'enquête (une ligne)", "")
    depart = a.selecteur if a.selecteur is not None else (
        "" if type_ == "image" else demander(f"Sélecteur de départ ({type_}, vide = aucun)", ""))
    empreinte = a.empreinte or CFG.get("empreinte_defaut", "pays")
    langue, fuseau = CFG["langue_par_defaut"], CFG["fuseau_par_defaut"]
    if empreinte == "persona":
        langue = a.langue or demander("Langue du navigateur (ex. fr-FR, en-US)", "fr-FR")
        fuseau = a.fuseau or demander("Fuseau horaire (ex. Europe/Paris)", "Europe/Paris")
    utilisees = {json.loads(f.read_text(encoding="utf-8")).get("couleur") for f in racine().glob("*/enquete.json")}
    utilisees |= {e.get("couleur") for e in index_coffres()}
    couleur = a.couleur or next((c for c in COULEURS if c not in utilisees), "gris")

    persona_id = None
    if persona and persona != "aucune" and not personas_verrouille() and (dossier_personas() / "personas.json").is_file():
        data_p = charger_personas()
        p_ = trouver_persona(data_p, persona)
        if p_:
            persona_id, persona = p_["id"], p_["nom"]
            if p_["statut"] == "grillee":
                avert(f"La persona {p_['nom']} est GRILLÉE : choisissez-en une autre.")
            if not pays and p_.get("pays"):
                pays = p_["pays"]
                info(f"Sortie VPN reprise de la persona : {pays}")
            if not vpn and p_.get("vpn"):
                vpn = p_["vpn"]
            deja = [m["nom"] for m in enquetes_de(p_) if m.get("statut") != "archivee"]
            if deja:
                avert(f"La persona {p_['nom']} sert déjà à : {', '.join(deja)}. Une persona = une enquête.")
        else:
            avert(f"Persona « {persona} » absente du répertoire (enquete persona ajouter \"{persona}\").")
    chiffrer = getattr(a, "chiffrer", None)
    chiffrer = chiffrer if chiffrer is not None else bool(CFG.get("chiffrement_par_defaut", False))
    if chiffrer:
        creer_coffre(s, a.nom, lire_mdp(a, confirmer=True))

    meta = {
        "nom": a.nom, "slug": s, "type": type_, "persona": None if persona in ("", "aucune") else persona,
        "pays": pays.upper() or None, "vpn": vpn or None, "empreinte": empreinte,
        "langue": langue, "fuseau": fuseau, "couleur": couleur, "couleur_hex": COULEURS[couleur],
        "description": description, "cree_le": horodatage(), "statut": "ouverte", "version_outil": VERSION,
        "chiffree": bool(chiffrer), "persona_id": persona_id, "modele": modele or None,
    }
    for sd in ("notes", "preuves", "captures", "exports", "identite", "navigateur/Downloads"):
        (d / sd).mkdir(parents=True, exist_ok=True)
    sauver_meta(d, meta)
    if chiffrer:
        (dossier_coffres() / f"{s}.json").write_text(json.dumps({"slug": s, "nom": a.nom, "chiffree": True,
                                                                  "couleur": couleur}, ensure_ascii=False), encoding="utf-8")
    ecrire_modeles(d, meta)
    journal(d, f"Enquête créée (type {type_}, persona {meta['persona'] or 'aucune'}, "
               f"sortie {meta['pays'] or 'libre'}, empreinte {empreinte}).")
    if depart:
        ajouter_selecteur(d, type_ if type_ in SEL_TYPES else "autre", depart, source="point de départ")
    if modele:
        appliquer_modele(d, modele)
    ok(f"Enquête créée : {d}")
    print(f"""
  Couleur du bandeau : {couleur}
  Prochaines étapes :
    1. Remplir le cadre        → {d / 'notes/notes.md'}
    2. Préparer la persona     → {d / 'identite/persona.md'}
    3. Lire la méthode         → enquete guide {type_}
    4. Démarrer une session    → enquete ouvrir {s}
    5. Lancer les outils       → enquete scan {type_} VALEUR
    6. Produire le rapport     → enquete rapport
""")


def ouvrir_tunnel_isole(meta, a):
    """Monte l'espace réseau de l'enquête et contrôle sa sortie (IP, pays) depuis l'intérieur."""
    nom = meta["vpn_isole"]
    print(coul(f"Tunnel isolé « {nom} » (espace réseau propre à l'enquête)", "1"))
    try:
        netns("monter", nom)
        etat = {}
        for _ in range(6):     # la première poignée de main WireGuard peut prendre quelques secondes
            etat = json.loads(netns("etat", nom) or "{}")
            if etat.get("ip"):
                break
            time.sleep(2)
    except (RuntimeError, ValueError) as e:
        erreur(f"Tunnel isolé impossible : {e}")
    problemes = []
    if etat.get("ip"):
        ok(f"Sortie du tunnel isolé : {etat['ip']} — pays : {etat.get('pays') or '?'}")
    else:
        problemes.append("Le tunnel isolé ne répond pas (aucune IP de sortie).")
    if meta.get("pays") and etat.get("pays") and etat["pays"] != meta["pays"].upper():
        problemes.append(f"Pays de sortie {etat['pays']} ≠ pays prévu ({meta['pays']}).")
    if problemes:
        for p in problemes:
            avert(p)
        if not a.forcer:
            try:
                netns("demonter", nom)
            except RuntimeError:
                pass
            erreur("Contrôles du tunnel isolé non satisfaits (ou --forcer).")
    return {"vpn": [f"{nom} (isolé)"], "ip": etat.get("ip"), "pays": etat.get("pays"), "fuseau": etat.get("fuseau"),
            "dns": etat.get("dns") or "", "problemes": problemes}


def cmd_ouvrir(a):
    if coffre_verrouille(slug(a.nom)):
        if not sys.stdin.isatty():
            erreur(f"Enquête chiffrée et verrouillée : enquete deverrouiller {slug(a.nom)}")
        info("Enquête chiffrée : saisissez son mot de passe pour la déverrouiller.")
        monter_coffre(slug(a.nom), lire_mdp(a))
    d, meta = charger_meta(a.nom)
    if meta.get("statut") == "archivee" and not a.forcer:
        erreur("Cette enquête est archivée. --forcer pour la rouvrir quand même.")
    isole = meta.get("vpn_isole")
    if session_ouverte(meta["slug"]) and not a.essai:
        erreur(f"La session de « {meta['nom']} » est déjà ouverte (enquete fermer -e {meta['slug']}).")
    act = active()
    if act and act["slug"] != meta["slug"] and not isole:
        if not a.forcer:
            erreur(f"L'enquête « {act['slug']} » est déjà ouverte. Une seule à la fois : "
                   f"enquete fermer, puis réessayez. (--forcer pour passer outre)")
        avert(f"Ouverture forcée alors que « {act['slug']} » est active.")

    persona_rappel = None
    if meta.get("persona_id") and not personas_verrouille():
        data_p = charger_personas()
        p_ = trouver_persona(data_p, meta["persona_id"])
        if p_:
            if p_["statut"] == "grillee" and not a.forcer:
                erreur(f"La persona {p_['nom']} est GRILLÉE : changez de persona (ou --forcer).")
            for x in alertes_personas(data_p):
                if x["persona"] == p_["id"] and x["niveau"] == "alerte":
                    avert(f"Persona : {x['message']}")
            persona_rappel = (data_p, p_)
    elif meta.get("persona_id"):
        avert("Répertoire des personas verrouillé : contrôles de la persona non effectués (enquete persona deverrouiller).")
    print(coul(f"Contrôles avant ouverture de « {meta['nom']} »", "1"))
    exiger_vpn = CFG["vpn_obligatoire"] and not a.sans_vpn
    if isole:
        res = ouvrir_tunnel_isole(meta, a)
        exiger_vpn = False   # la surveillance du VPN principal est inutile : l'espace isolé n'a pas d'autre sortie
    else:
        if not a.sans_vpn and not a.essai:
            assurer_vpn_enquete(meta)   # VPN choisi pour l'enquête : activé automatiquement s'il est connu
        res = verifier_reseau(meta, exiger_vpn, a.forcer)

    if not a.oui and sys.stdin.isatty():
        print(coul(f"\nRappels — persona : {meta.get('persona') or 'aucune'}", "1"))
        for r in CHECKLIST_SESSION:
            if not oui_non(r, defaut=True):
                erreur("Session annulée. Réglez ce point avant de commencer.")

    tor_ip = None
    if meta.get("sortie") == "tor":
        if isole:
            erreur("Sortie Tor et VPN isolé ne se combinent pas : retirez l'un des deux (enquete modifier).")
        if not a.essai:
            info("Sortie Tor : démarrage de Tor et vérification (peut prendre jusqu'à une minute)…")
            try:
                demarrer_tor()
            except RuntimeError as e:
                erreur(str(e))
            est_tor, tor_ip = verifier_tor()
            if not est_tor:
                if not a.forcer:
                    erreur("Tor démarré, mais check.torproject.org ne confirme pas une sortie Tor. (--forcer pour passer outre)")
                avert("Sortie Tor non confirmée (ouverture forcée).")
            else:
                ok(f"Sortie Tor confirmée (nœud de sortie {tor_ip}). Le navigateur passe par Tor, lui-même derrière le VPN.")
    fx = binaire_firefox()
    if not fx and not a.essai:
        erreur("Firefox introuvable (firefox-esr ou firefox).")
    sandbox = utiliser_firejail() and not a.sans_firejail
    if isole and not sandbox:
        erreur("VPN isolé : firejail est indispensable pour enfermer le navigateur dans l'espace réseau du tunnel.")
    if sandbox and est_chiffree(meta["slug"]) and not allow_other_actif():
        avert("Enquête chiffrée : bac à sable du navigateur désactivé (ajoutez « user_allow_other » à /etc/fuse.conf, "
              "ce que fait install.sh, puis déverrouillez à nouveau l'enquête).")
        sandbox = False
    capture = CFG.get("capture_auto", True) and not getattr(a, "sans_capture_auto", False)
    profil_vu = preparer_profil(d, meta, sandbox, res, capture)
    fuseau, langues, expl_locale = locale_navigateur(meta, res)
    cmd = [fx or "firefox-esr", "--no-remote", "--profile", str(profil_vu),
           "--class", f"kitsune-{meta['slug']}", "--name", f"kitsune-{meta['slug']}"]
    if sandbox:
        reseau_isole = [f"--netns=kit-{isole}", f"--dns={res['dns']}"] if isole else []
        cmd = ["firejail", "--quiet", f"--private={d / 'navigateur'}", f"--name=kitsune-{meta['slug']}"] + reseau_isole + cmd
    else:
        avert("firejail non utilisé : le navigateur pourra voir le reste de vos fichiers.")
    env = dict(os.environ, TZ=fuseau)

    if a.essai:
        info("Mode essai, commande qui serait lancée :\n    " + " ".join(cmd))
        return
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    surveille = exiger_vpn and not res["problemes"]
    session = {"slug": meta["slug"], "depuis": horodatage(), "debut_epoch": time.time(), "ip": res["ip"],
               "surveillance_vpn": surveille}
    if isole:
        DOSSIER_SESSIONS.mkdir(parents=True, exist_ok=True)
        (DOSSIER_SESSIONS / f"{meta['slug']}.json").write_text(json.dumps({**session, "vpn_isole": isole}), encoding="utf-8")
    else:
        ACTIVE_FILE.write_text(json.dumps(session), encoding="utf-8")
    forcage = " — CONTRÔLES FORCÉS : " + " ; ".join(res["problemes"]) if res["problemes"] else ""
    journal(d, f"Session ouverte — IP {res['ip'] or '?'} ({res['pays'] or '?'}), VPN {', '.join(res['vpn']) or 'aucun'}, "
               f"bac à sable {'oui' if sandbox else 'non'}, navigateur {fuseau} / {langues.split(',')[0]} ({expl_locale}), "
               f"capture automatique {'oui' if capture else 'non'}"
               + (f", sortie Tor (nœud {tor_ip or '?'})" if meta.get("sortie") == "tor" else "")
               + (", mode flou" if meta.get("flou") else "") + forcage)
    jnav = STATE_DIR / f"navigateur-{meta['slug']}.log"
    with open(jnav, "w", encoding="utf-8") as sortie_nav:
        sortie_nav.write(f"# {horodatage()} — {' '.join(cmd)}\n")
        sortie_nav.flush()
        proc = subprocess.Popen(cmd, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=sortie_nav, stderr=sortie_nav)
    time.sleep(4)
    if proc.poll() is not None:   # le navigateur s'est arrêté aussitôt : on montre pourquoi
        lignes = [l for l in jnav.read_text(encoding="utf-8", errors="replace").splitlines()[1:] if l.strip()]
        avert(f"Le navigateur de l'enquête s'est fermé aussitôt (code {proc.returncode}). Derniers messages :")
        for l in lignes[-12:]:
            print("    " + l[:200])
        print(f"    (journal complet : {jnav})")
    ok(f"Navigateur de l'enquête lancé (bandeau {meta['couleur']}). Fermez avec : enquete fermer")
    info(f"Fuseau {fuseau}, langue {langues.split(',')[0]} : {expl_locale}.")
    if capture:
        info("Capture automatique : chaque page visitée est enregistrée dans les preuves (badge REC ; "
             "clic sur le badge = pause ; Alt+Maj+K = capturer maintenant, après un défilement par exemple).")
    if persona_rappel:
        data_p, p_ = persona_rappel
        noter_usage(data_p, p_, meta["slug"], "session")
        sauver_personas(data_p)
        actifs = [c for c in p_["comptes"] if c["statut"] in ("actif", "a_rechauffer")]
        info(f"Persona : {p_['nom']}" + (" — comptes : " + ", ".join(f"{c['plateforme']} ({c.get('identifiant') or '?'})"
                                                                      for c in actifs) if actifs else ""))
    if surveille:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "veille"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        info("Surveillance du VPN active : si le tunnel tombe, le navigateur de l'enquête sera fermé.")
    elif isole:
        info(f"Tunnel isolé « {isole} » : le navigateur n'a aucune autre sortie. Si le tunnel tombe, il perd Internet, sans fuite possible.")
    else:
        avert("Surveillance du VPN désactivée pour cette session (VPN non exigé ou contrôles forcés).")


def telechargements_non_enregistres(d):
    dl = d / "navigateur" / "Downloads"
    if not dl.is_dir():
        return []
    connus = {l["sha256"] for l in registre_lignes(d)}
    return [f for f in sorted(dl.rglob("*")) if f.is_file() and not f.name.endswith(".part")
            and DOSSIER_AUTO not in f.relative_to(dl).parts and sha256_fichier(f) not in connus]


def cmd_fermer(a):
    cible = slug(a.enquete) if getattr(a, "enquete", None) else None
    isolees = sessions_isolees()
    act, isolee = active(), False
    if cible and cible in isolees:
        act, isolee = isolees[cible], True
    elif cible and not (act and act["slug"] == cible):
        erreur(f"« {cible} » n'a pas de session ouverte.")
    elif not cible and not act:
        if len(isolees) == 1:
            act, isolee = next(iter(isolees.values())), True
        elif isolees:
            erreur(f"Plusieurs sessions isolées sont ouvertes ({', '.join(isolees)}) : précisez enquete fermer -e NOM")
        else:
            erreur("Aucune enquête active.")
    d, meta = charger_meta(act["slug"])
    if isolee:
        fermer_navigateur(meta["slug"])
        time.sleep(1)
    if os.path.lexists(d / "navigateur" / PROFILE_REL / "lock"):
        avert("Le navigateur de l'enquête semble encore ouvert : fermez-le pour que tout soit écrit sur le disque.")
    restants = telechargements_non_enregistres(d)
    if restants:
        avert(f"{len(restants)} téléchargement(s) pas encore enregistré(s) comme preuve :")
        for f in restants:
            print(f"      {f.relative_to(d)}")
        print("    → enquete preuve FICHIER --source URL   (ou ignorez s'ils ne sont pas utiles)")
    verrouiller = est_chiffree(meta["slug"]) and CFG.get("verrouiller_a_la_fermeture", True) and not getattr(a, "garder_ouverte", False)
    if verrouiller:
        fermer_navigateur(meta["slug"])
        time.sleep(1)
    n_auto = verser_captures_auto(d)
    try:
        n_ocr = ocr_en_attente(d, limite=200)
        if n_ocr:
            info(f"Texte lu dans {n_ocr} image(s) (OCR) : il est trouvé par la recherche.")
    except Exception as exc_:  # noqa: BLE001
        noter_erreur("fermeture : OCR des captures", exc_)
    if n_auto:
        ok(f"{n_auto} page(s) capturée(s) automatiquement versée(s) aux preuves.")
    if CFG.get("historique_session", True):
        try:
            n = exporter_historique(d, act.get("debut_epoch") or 0)
            if n:
                ok(f"Historique de navigation de la session versé aux preuves ({n} visite(s)).")
        except Exception as e:  # noqa: BLE001
            avert(f"Historique de navigation non exporté : {e}")
    noter_temps(d, act)
    if isolee:
        (DOSSIER_SESSIONS / f"{meta['slug']}.json").unlink(missing_ok=True)
        try:
            netns("demonter", act.get("vpn_isole") or meta.get("vpn_isole") or "")
            ok(f"Tunnel isolé « {act.get('vpn_isole')} » fermé.")
        except RuntimeError as e:
            avert(f"Tunnel isolé : {e}")
    else:
        ACTIVE_FILE.unlink(missing_ok=True)
    if meta.get("sortie") == "tor" and not any(
            json.loads((racine() / s_ / "enquete.json").read_text(encoding="utf-8")).get("sortie") == "tor"
            for s_ in sessions_isolees() if (racine() / s_ / "enquete.json").is_file()):
        arreter_tor()
        info("Tor arrêté.")
    journal(d, "Session fermée.")
    ok(f"Enquête « {meta['nom']} » fermée.")
    if verrouiller:
        if demonter_coffre(meta["slug"]):
            ok("Enquête chiffrée verrouillée.")


def verser_captures_auto(d):
    """Verse aux preuves les pages enregistrées par l'extension de capture automatique (HTML + PNG)."""
    src = d / "navigateur" / "Downloads" / DOSSIER_AUTO
    if not src.is_dir():
        return 0
    import fcntl
    n = 0
    with open(d / ".verrou-captures", "w") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        dest = d / "captures" / "auto"
        for f in sorted(src.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                url = str(data["url"])
            except (OSError, ValueError, KeyError, TypeError):
                if time.time() - f.stat().st_mtime > 600:   # fichier abîmé : mis de côté
                    f.rename(f.with_suffix(".illisible"))
                continue
            try:
                quand = dt.datetime.fromisoformat(str(data.get("date", "")).replace("Z", "+00:00")).astimezone(dt.timezone.utc)
            except ValueError:
                quand = maintenant()
            hote = (urllib.parse.urlsplit(url).hostname or "page").removeprefix("www.")
            base = dest / f"{quand.strftime('%Y%m%dT%H%M%SZ')}_{slug(hote)[:40] or 'page'}"
            i = 1
            while base.with_suffix(".html").exists():
                i += 1
                base = base.with_name(base.name.split("~")[0] + f"~{i}")
            dest.mkdir(parents=True, exist_ok=True)
            titre = re.sub(r"\s+", " ", str(data.get("titre") or ""))[:100]
            mode = {"manuel": "capture manuelle (Alt+Maj+K)", "defilement": "capture défilante (Alt+Maj+D)"}.get(
                data.get("declenchement"), "capture automatique")
            entete = (f"<!-- Kitsune — {mode}\n     adresse : {url.replace('--', '- -')}\n"
                      f"     date (UTC) : {quand.strftime('%Y-%m-%d %H:%M:%S')}\n     titre : {titre.replace('--', '- -')} -->\n")
            base.with_suffix(".html").write_text(entete + str(data.get("html") or ""), encoding="utf-8")
            enregistrer_preuve(d, base.with_suffix(".html"), source=url, note=f"{mode} (HTML) — {titre}")
            image = str(data.get("image") or "")
            if image.startswith("data:image/png;base64,"):
                try:
                    base.with_suffix(".png").write_bytes(base64.b64decode(image.split(",", 1)[1]))
                    enregistrer_preuve(d, base.with_suffix(".png"), source=url, note=f"{mode} (écran) — {titre}")
                except ValueError:
                    pass
            if data.get("vues"):
                try:
                    longues = assembler_defilement(data["vues"], base)
                except Exception as e:  # noqa: BLE001 — une image ratée ne doit pas bloquer les autres captures
                    noter_erreur("assemblage capture défilante", e)
                    longues = []
                for g in longues:
                    enregistrer_preuve(d, g, source=url, note=f"{mode} : {len(data['vues'])} écran(s) assemblé(s) — {titre}")
            if str(data.get("texte") or "").strip():
                base.with_suffix(".txt").write_text(f"# Texte de la page — {url}\n\n{data['texte']}", encoding="utf-8")
                enregistrer_preuve(d, base.with_suffix(".txt"), source=url, note=f"{mode} (texte) — {titre}")
            f.unlink()
            n += 1
    return n


def exporter_historique(d, depuis_epoch):
    """Pages visitées pendant la session (historique Firefox du profil de l'enquête), versées aux preuves en CSV."""
    profil = d / "navigateur" / PROFILE_REL
    if not (profil / "places.sqlite").is_file():
        return 0
    with tempfile.TemporaryDirectory() as t:
        for suffixe in ("", "-wal"):
            f = profil / f"places.sqlite{suffixe}"
            if f.is_file():
                shutil.copy2(f, Path(t) / f.name)
        con = sqlite3.connect(str(Path(t) / "places.sqlite"))
        try:
            lignes = con.execute(
                "SELECT v.visit_date, p.url, COALESCE(p.title, ''), v.visit_type FROM moz_historyvisits v "
                "JOIN moz_places p ON p.id = v.place_id WHERE v.visit_date >= ? ORDER BY v.visit_date",
                (int(float(depuis_epoch) * 1_000_000),)).fetchall()
        finally:
            con.close()
    types = {1: "lien", 2: "saisie", 3: "favori", 5: "redirection", 6: "redirection", 7: "téléchargement", 9: "rechargement"}
    lignes = [l for l in lignes if not l[1].startswith(("file:", "about:", "moz-extension:"))]
    if not lignes:
        return 0
    dest = d / "preuves" / f"{horodatage_fichier()}_historique-navigation.csv"
    with open(dest, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(["horodatage_utc", "url", "titre", "type_de_visite"])
        for us, url, titre, typ in lignes:
            quand = dt.datetime.fromtimestamp(us / 1_000_000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            w.writerow([quand, url, titre, types.get(typ, str(typ))])
    enregistrer_preuve(d, dest, source="navigateur de l'enquête", note=f"historique de session ({len(lignes)} visites)")
    return len(lignes)


def cmd_liste(_a):
    act = (active() or {}).get("slug")
    lignes = []
    for f in sorted(racine().glob("*/enquete.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        nb = len(registre_lignes(f.parent))
        ouvertes = sum(1 for s in selecteurs(f.parent) if s["statut"] in ("a_explorer", "en_cours"))
        lignes.append(("▶" if m["slug"] == act else " ", m["slug"], m["type"], m["statut"],
                       m.get("persona") or "-", m.get("pays") or "-", str(ouvertes), str(nb), m["cree_le"][:10]))
    for e in index_coffres():
        if coffre_verrouille(e["slug"]) and not e["slug"].startswith("_"):
            lignes.append((" ", e["slug"], "?", "verrouillée", "-", "-", "-", "-", "-"))
    if not lignes:
        info(f"Aucune enquête dans {racine()}. Créez-en une : enquete nouvelle NOM  (ou essayez : enquete demo)")
        return
    tetes = (" ", "ENQUÊTE", "TYPE", "STATUT", "PERSONA", "SORTIE", "PISTES", "PREUVES", "CRÉÉE")
    larg = [max(len(x[i]) for x in lignes + [tetes]) for i in range(len(tetes))]
    for l in [tetes] + lignes:
        print("  ".join(v.ljust(larg[i]) for i, v in enumerate(l)))


def cmd_statut(a):
    act = active()
    if act:
        d, meta = charger_meta(act["slug"])
        info(f"Enquête active : {meta['nom']} (depuis {act['depuis']}) — persona {meta.get('persona') or 'aucune'}")
        info(f"Dossier : {d}")
    else:
        meta = None
        info("Aucune enquête active.")
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"], forcer=True)


def cmd_note(a):
    d, meta = resoudre(a.enquete)
    journal(d, " ".join(a.texte))
    ok(f"Noté dans le journal de « {meta['nom']} ».")


def cmd_preuve(a):
    d, meta = resoudre(a.enquete)
    for nom in a.fichiers:
        src = Path(nom).expanduser()
        if not src.is_file():
            erreur(f"Fichier introuvable : {src}")
        dest = d / "preuves" / f"{horodatage_fichier()}_{src.name}"
        n = 1
        while dest.exists():
            dest = d / "preuves" / f"{horodatage_fichier()}_{n}_{src.name}"
            n += 1
        (shutil.move if a.deplacer else shutil.copy2)(str(src), str(dest))
        h = enregistrer_preuve(d, dest, a.source or "", a.note or "")
        ok(f"{dest.relative_to(d)}  sha256={h}")


def cmd_capture(a):
    d, meta = resoudre(a.enquete)
    url = a.url if re.match(r"^https?://", a.url) else "https://" + a.url
    res = verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    avert("Capture directe : le serveur visé verra votre IP de sortie. "
          "Préférez une version archivée si la cible ne doit rien remarquer.")
    hote = urllib.parse.urlsplit(url).hostname or "site"
    cible = d / "captures" / f"{horodatage_fichier()}_{slug(hote)}"
    cible.mkdir(parents=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            corps, entetes, code, finale = r.read(), r.headers, r.status, r.geturl()
    except urllib.error.HTTPError as e:
        corps, entetes, code, finale = e.read(), e.headers, e.code, url
    except Exception as e:  # noqa: BLE001
        shutil.rmtree(cible, ignore_errors=True)
        erreur(f"Échec de la capture : {e}")
    (cible / "page.html").write_bytes(corps)
    (cible / "entetes.txt").write_text(f"HTTP {code}\nURL demandée : {url}\nURL finale : {finale}\n\n{entetes}", encoding="utf-8")
    (cible / "contexte.json").write_text(json.dumps({
        "url": url, "url_finale": finale, "code_http": code, "horodatage_utc": horodatage(),
        "user_agent": UA, "ip_sortie": res["ip"], "pays_sortie": res["pays"]}, indent=2), encoding="utf-8")
    fichiers = [cible / "page.html", cible / "entetes.txt", cible / "contexte.json"]

    if CFG.get("capture_warc", True) and shutil.which("wget"):
        # Archive au format WARC (norme ISO 28500) : la page et ses ressources, avec les en-têtes HTTP bruts
        tmp = cible / ".wget"
        try:
            subprocess.run(["wget", "-q", "--page-requisites", "--span-hosts", "-e", "robots=off", "--tries=1",
                            "--timeout=30", "-U", UA, "--header", "Accept-Language: en-US,en;q=0.5",
                            f"--warc-file={cible / 'archive'}", "-P", str(tmp), url],
                           timeout=240, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            avert("Archive WARC : délai dépassé, archive partielle.")
        shutil.rmtree(tmp, ignore_errors=True)
        if (cible / "archive.warc.gz").is_file():
            fichiers.append(cible / "archive.warc.gz")
        else:
            avert("Archive WARC non produite.")

    fx = binaire_firefox()
    if a.ecran and fx:
        tmp = cible / ".profil-temp"
        tmp.mkdir()
        try:
            subprocess.run([fx, "--headless", "--no-remote", "--profile", str(tmp), "--window-size=1366,2000",
                            "--screenshot", str(cible / "ecran.png"), url],
                           timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            avert("Capture d'écran trop longue, abandonnée.")
        shutil.rmtree(tmp, ignore_errors=True)
        if (cible / "ecran.png").is_file():
            fichiers.append(cible / "ecran.png")
        else:
            avert("Pas de capture d'écran produite.")
    elif a.ecran:
        avert("Firefox introuvable : pas de capture d'écran.")

    for f in fichiers:
        enregistrer_preuve(d, f, source=url, note=a.note or f"capture HTTP {code}")
    ok(f"Capture enregistrée : {cible.relative_to(d)} ({len(fichiers)} fichiers)")
    annoncer_entites(d, cible)

    if a.archiver:
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://web.archive.org/save/" + url,
                                                              headers={"User-Agent": UA}), timeout=120)
            journal(d, f"Archivage Wayback demandé pour {url} → {r.geturl()}")
            ok(f"Archivé : {r.geturl()}")
        except Exception as e:  # noqa: BLE001
            avert(f"Archivage Wayback impossible : {e}")


def verifier_registre(d):
    """Retourne (lignes, liste de messages d'anomalie)."""
    lignes = registre_lignes(d)
    prec, problemes = "0" * 64, []
    for i, l in enumerate(lignes, 1):
        if calc_chaine(prec, [l[k] for k in REGISTRE_CHAMPS[:-1]]) != l["chaine"]:
            problemes.append(f"Ligne {i} : chaînage rompu (registre modifié ?) — {l['fichier']}")
        prec = l["chaine"]
        f = d / l["fichier"]
        if not f.is_file():
            problemes.append(f"Ligne {i} : fichier manquant — {l['fichier']}")
        elif sha256_fichier(f) != l["sha256"]:
            problemes.append(f"Ligne {i} : contenu modifié depuis l'enregistrement — {l['fichier']}")
    return lignes, problemes


def cmd_verifier(a):
    d, meta = resoudre(a.enquete)
    lignes, problemes = verifier_registre(d)
    for p in problemes:
        avert(p)
    for h_ in liste_horodatages(d):
        if h_["valide"]:
            ok(f"Horodatage certifié de {h_['fichier']} : {h_['date']} ({h_['tsa']}) — vérifié.")
        elif "NE CORRESPOND PLUS" in h_["detail"]:
            problemes.append(f"Horodatage de {h_['fichier']} : {h_['detail']}")
            avert(problemes[-1])
        else:
            avert(f"Horodatage de {h_['fichier']} : {h_['detail']}")
    journal(d, f"Vérification du registre : {len(lignes)} preuve(s), {len(problemes)} anomalie(s).")
    if problemes:
        erreur(f"{len(problemes)} anomalie(s) sur {len(lignes)} preuve(s).")
    ok(f"Registre intègre : {len(lignes)} preuve(s), chaînage et empreintes conformes.")


def cmd_guide(a):
    dossier = WS_HOME / "guides"
    sujet = a.sujet
    if not sujet:
        act = active()
        if act:
            sujet = charger_meta(act["slug"])[1]["type"]
    f = dossier / f"{sujet}.md" if sujet else None
    if not f or not f.is_file():
        if sujet:
            avert(f"Pas de guide « {sujet} ».")
        print("Guides disponibles :")
        for g in sorted(dossier.glob("*.md")):
            print(f"  enquete guide {g.stem}")
        return
    print(f.read_text(encoding="utf-8"))


def cmd_checklist(a):
    d, meta = resoudre(a.enquete)
    f = WS_HOME / "guides" / "checklist-opsec.md"
    points = [m.group(1) for m in re.finditer(r"^- \[ \] (.+)$", f.read_text(encoding="utf-8"), re.M)]
    if not sys.stdin.isatty():
        erreur("La checklist est interactive (lancez-la dans un terminal).")
    print(coul(f"Checklist OPSEC — {meta['nom']}", "1"))
    non = [p for p in points if not oui_non(p, defaut=False)]
    journal(d, f"Checklist OPSEC : {len(points) - len(non)}/{len(points)} validés"
               + (" — à reprendre : " + " | ".join(non) if non else "."))
    if non:
        avert(f"{len(non)} point(s) à corriger avant de poursuivre.")
    else:
        ok("Tous les points sont validés.")


def cmd_archiver(a):
    d, meta = charger_meta(a.nom)
    if (active() or {}).get("slug") == meta["slug"]:
        erreur("Fermez d'abord l'enquête : enquete fermer")
    dest = racine() / "_archives"
    dest.mkdir(exist_ok=True)
    meta["statut"] = "archivee"
    meta["archivee_le"] = horodatage()
    sauver_meta(d, meta)
    journal(d, "Enquête archivée.")
    archive = dest / f"{meta['slug']}_{horodatage_fichier()}.tar.gz"

    def filtre(ti):
        if any(x in ti.name for x in ("/cache2", "/startupCache", "/.profil-temp")) or ti.name.endswith(("/lock", "/.parentlock")):
            return None
        return ti

    with tarfile.open(archive, "w:gz") as t:
        t.add(d, arcname=meta["slug"], filter=filtre)
    if a.chiffrer:
        if not shutil.which("gpg"):
            erreur("gpg introuvable : archive non chiffrée laissée en " + str(archive))
        chiffree = Path(str(archive) + ".gpg")
        r = subprocess.run(["gpg", "--symmetric", "--cipher-algo", "AES256", "-o", str(chiffree), str(archive)])
        if r.returncode != 0:
            erreur("Chiffrement échoué ; archive en clair conservée : " + str(archive))
        archive.unlink()
        archive = chiffree
    h = sha256_fichier(archive)
    Path(str(archive) + ".sha256").write_text(f"{h}  {archive.name}\n", encoding="utf-8")
    ok(f"Archive : {archive}\n     sha256 : {h}")
    if a.supprimer:
        if not sys.stdin.isatty():
            erreur("Suppression non faite : confirmation interactive requise.")
        if input(f"  Tapez « {meta['slug']} » pour supprimer le dossier de travail : ").strip() == meta["slug"]:
            if est_chiffree(meta["slug"]):
                demonter_coffre(meta["slug"])
                shutil.rmtree(dossier_coffres() / meta["slug"], ignore_errors=True)
                (dossier_coffres() / f"{meta['slug']}.json").unlink(missing_ok=True)
            shutil.rmtree(d)
            ok("Dossier de travail supprimé (l'archive est conservée).")
        else:
            info("Suppression annulée.")


def cmd_aide(_a):
    guide = WS_HOME / "guides" / "guide-utilisateur.html"
    if shutil.which("xdg-open") and guide.is_file():
        subprocess.Popen(["xdg-open", str(guide)], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok("Guide utilisateur ouvert.")
    else:
        print(guide)


def cmd_dossier(a):
    d, _ = resoudre(a.enquete)
    print(d)


def cmd_notes(a):
    d, _ = resoudre(a.enquete)
    f = d / "notes" / "notes.md"
    ed = os.environ.get("EDITOR")
    if ed:
        subprocess.call([ed, str(f)])
    elif shutil.which("xdg-open"):
        subprocess.Popen(["xdg-open", str(f)], start_new_session=True)
    else:
        print(f)
