# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — démonstration et formation
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- démonstration
# --------------------------------------------------------------------------- mode formation (exercices hors ligne)
FICHIER_PROGRESSION = STATE_DIR / "formation.json"


def exercices():
    res = {}
    for f in sorted((WS_HOME / "formation").glob("*/exercice.json")):
        try:
            e = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        e["id"], e["numero"], e["dossier"] = f.parent.name, int(f.parent.name.split("-")[0]), f.parent
        res[e["id"]] = e
    return res


def trouver_exercice(ref):
    ref = str(ref or "").strip().lower()
    for e in exercices().values():
        if ref in (e["id"], str(e["numero"]), f"{e['numero']:02d}") or e["id"].split("-", 1)[-1] == ref:
            return e
    erreur(f"Exercice « {ref} » inconnu : enquete formation liste")


def normaliser_reponse(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9@.]", "", t).strip(".")


def progression():
    return charger_json(FICHIER_PROGRESSION, {})


def sauver_progression(p):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_PROGRESSION.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")


def slug_formation(e):
    return f"formation-{e['id']}"


def commencer_exercice(e):
    s_ = slug_formation(e)
    d = racine() / s_
    if (d / "enquete.json").is_file():
        return d, False
    cmd_nouvelle(argparse.Namespace(nom=s_, type=e.get("type") or "personne", persona="", pays="", vpn="",
                                    description=f"Formation — {e['titre']}", selecteur="", empreinte="uniforme",
                                    langue=None, fuseau=None, couleur="gris", chiffrer=False, modele=None))
    meta = json.loads((d / "enquete.json").read_text(encoding="utf-8"))
    meta["formation"] = e["id"]
    meta["nom"] = f"Formation {e['numero']} — {e['titre']}"
    sauver_meta(d, meta)
    mat = d / "materiel"
    mat.mkdir(exist_ok=True)
    for x in e.get("fichiers", []):
        # « nom » seul : dans materiel/ ; {"nom", "vers"} : ailleurs dans l'enquête (ex. captures/auto, comme une page visitée)
        nom, vers = (x, "materiel") if isinstance(x, str) else (x["nom"], x.get("vers") or "materiel")
        dest = (d / vers).resolve()
        if d.resolve() not in dest.parents and dest != d.resolve():
            continue
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(e["dossier"] / Path(nom).name, dest / Path(nom).name)
        enregistrer_preuve(d, dest / Path(nom).name, source="exercice de formation (données fictives)", note="matériel de l'exercice")
    notes = d / "notes" / "notes.md"
    notes.write_text(f"# Exercice : {e['titre']}\n\n{e['contexte']}\n\n## Méthode suggérée\n"
                     + "".join(f"- {m}\n" for m in e.get("methode", []))
                     + "\n## Questions\n" + "".join(f"- **{q['id']}** — {q['question']}\n" for q in e["questions"])
                     + "\n## Mes notes\n\n", encoding="utf-8")
    journal(d, f"Exercice de formation commencé : {e['titre']} (données entièrement fictives).")
    return d, True


def repondre_exercice(e, qid, reponse):
    q = next((x for x in e["questions"] if x["id"] == qid), None)
    if not q:
        erreur(f"Question « {qid} » inconnue.")
    bon = normaliser_reponse(reponse) in {normaliser_reponse(x) for x in q["accepte"]}
    p = progression()
    etat = p.setdefault(e["id"], {}).setdefault(qid, {"reussi": False, "essais": 0})
    etat["essais"] += 1
    etat["reussi"] = etat["reussi"] or bon
    sauver_progression(p)
    d = racine() / slug_formation(e)
    if (d / "journal.md").is_file():
        journal(d, f"Exercice, question {qid} : {'bonne réponse' if bon else 'réponse incorrecte'} (« {reponse} »).")
    return bon, q


def exercice_public(e, avec_corrige=False):
    """Vue de l'exercice sans les réponses, sauf pour les questions réussies (ou si le corrigé est demandé)."""
    p = progression().get(e["id"], {})
    corrige = avec_corrige or p.get("_corrige", False)
    qs = []
    for q in e["questions"]:
        st = p.get(q["id"], {})
        x = {"id": q["id"], "question": q["question"], "reussi": st.get("reussi", False), "essais": st.get("essais", 0)}
        if x["reussi"] or corrige:
            x["explication"], x["reponse"] = q["explication"], q["accepte"][0]
        qs.append(x)
    return {"id": e["id"], "numero": e["numero"], "titre": e["titre"], "niveau": e.get("niveau"), "duree": e.get("duree"),
            "contexte": e["contexte"], "methode": e.get("methode", []), "questions": qs, "corrige": corrige,
            "reussies": sum(1 for q in qs if q["reussi"]), "bilan": e.get("bilan") if all(q["reussi"] for q in qs) or corrige else None,
            "enquete": slug_formation(e) if (racine() / slug_formation(e) / "enquete.json").is_file() else None}


def cmd_formation(a):
    action = a.action or "liste"
    if action == "liste":
        ex = exercices()
        if not ex:
            erreur("Aucun exercice installé (dossier formation/).")
        print(coul("Exercices de formation (données entièrement fictives, hors ligne)", "1"))
        for e in ex.values():
            v = exercice_public(e)
            print(f"  {e['numero']:>2}. {e['titre']:<34} {e.get('niveau', ''):<14} {e.get('duree', ''):<8} "
                  f"{v['reussies']}/{len(v['questions'])} {'✓' if v['reussies'] == len(v['questions']) else ''}")
        info("Commencer : enquete formation commencer 1")
        return
    e = trouver_exercice(a.exercice)
    if action == "commencer":
        d, nouveau = commencer_exercice(e)
        ok(f"Exercice prêt dans l'enquête « {d.name} »" + ("" if nouveau else " (déjà commencé)") + ".")
        print(f"\n  {e['contexte']}\n")
        for m in e.get("methode", []):
            print(f"  → {m}")
        print()
        for q in e["questions"]:
            print(f"  {coul(q['id'], '1')}  {q['question']}")
        info(f"Répondre : enquete formation repondre {e['numero']} q1 \"votre réponse\"   (depuis le dossier : cd {d})")
    elif action == "repondre":
        if not a.question or a.reponse is None:
            erreur("Usage : enquete formation repondre EXERCICE QUESTION \"réponse\"")
        bon, q = repondre_exercice(e, a.question, a.reponse)
        if bon:
            ok("Bonne réponse ! " + q["explication"])
            v = exercice_public(e)
            if v["bilan"]:
                ok(f"Exercice terminé ({v['reussies']}/{len(v['questions'])}). {v['bilan']}")
        else:
            avert("Ce n'est pas ça. Indice : enquete formation indice " + f"{e['numero']} {q['id']}")
    elif action == "indice":
        q = next((x for x in e["questions"] if x["id"] == a.question), None) or erreur("Question inconnue.")
        info(q["indice"])
    elif action == "corrige":
        p = progression()
        p.setdefault(e["id"], {})["_corrige"] = True
        sauver_progression(p)
        for q in e["questions"]:
            print(f"  {coul(q['id'], '1')} {q['question']}\n     → {coul(q['accepte'][0], '32')} — {q['explication']}")
        print(f"\n  {e.get('bilan', '')}")


def cmd_demo(_a):
    if (racine() / "demo").exists():
        erreur("L'enquête « demo » existe déjà (enquete archiver demo --supprimer pour la retirer).")
    ns = argparse.Namespace(nom="demo", type="pseudo", persona="Camille Durand", pays="FR", vpn="",
                            description="Enquête d'exemple : relier un pseudonyme à une présence en ligne.",
                            selecteur="exemple_osint", empreinte="uniforme", langue=None, fuseau=None, couleur="violet")
    cmd_nouvelle(ns)
    d = racine() / "demo"
    s2, _ = ajouter_selecteur(d, "email", "exemple.osint@example.org", source="bio du profil GitHub", lie_a="S001")
    ajouter_selecteur(d, "domaine", "example.org", source="domaine de l'e-mail", lie_a=s2["id"])
    ajouter_selecteur(d, "url", "https://github.com/exemple_osint", source="sherlock", lie_a="S001", statut="explore")
    ajouter_selecteur(d, "pseudo", "exemple-osint", source="variante testée", lie_a="S001", statut="ecarte",
                      note="homonyme sans lien")
    marquer_selecteur(d, "S001", "explore")
    for date, ev, src in [("2019-03-02", "Création du compte GitHub exemple_osint", "https://github.com/exemple_osint"),
                          ("2021-11-15", "Premier commit signé avec exemple.osint@example.org", "historique git"),
                          ("2024-06-01", "Dernière activité publique observée", "https://github.com/exemple_osint")]:
        lignes = lire_csv(d / "chronologie.csv")
        lignes.append({"date": date, "evenement": ev, "source": src, "ajoute_le": horodatage()})
        ecrire_csv(d / "chronologie.csv", CHRONO_CHAMPS, sorted(lignes, key=lambda l: l["date"]))
    capture = d / "preuves" / f"{horodatage_fichier()}_profil-github.txt"
    capture.write_text("Exemple de capture : profil public exemple_osint\nBio : contact exemple.osint@example.org\n",
                       encoding="utf-8")
    enregistrer_preuve(d, capture, source="https://github.com/exemple_osint", note="capture d'exemple")
    notes = d / "notes" / "notes.md"
    notes.write_text(notes.read_text(encoding="utf-8").replace(
        "- Demandeur / finalité :", "- Demandeur / finalité : démonstration de l'outil"), encoding="utf-8")
    journal(d, "Données de démonstration ajoutées.")
    cmd_rapport(argparse.Namespace(enquete="demo", avec_opsec=False, ouvrir=False))
    print("""
  Explorez la démo :
    enquete pistes -e demo --tout     enquete chrono -e demo
    enquete verifier -e demo          enquete ouvrir demo --sans-vpn   (tableau de bord + lanceur)
""")
