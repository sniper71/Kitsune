# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — personas (comptes fictifs)
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- personas (comptes fictifs)
PERSONAS = "_personas"
STATUTS_PERSONA = {"active": "active", "grillee": "grillée", "retiree": "retirée"}
STATUTS_COMPTE = {"actif": "actif", "a_rechauffer": "à réchauffer", "suspendu": "suspendu", "grille": "grillé"}
CHAMPS_PERSONA = ("nom", "naissance", "ville", "pays", "email", "telephone", "vpn", "photo", "recit", "notes")


class ErreurPersona(Exception):
    pass


def dossier_personas():
    return racine() / PERSONAS


def personas_verrouille():
    return coffre_verrouille(PERSONAS)


def charger_personas():
    if personas_verrouille():
        raise ErreurPersona("Le répertoire des personas est chiffré et verrouillé : enquete persona deverrouiller")
    f = dossier_personas() / "personas.json"
    if not f.is_file():
        return {"personas": [], "usages": []}
    return json.loads(f.read_text(encoding="utf-8"))


def sauver_personas(data):
    d = dossier_personas()
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    tmp = d / "personas.json.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(d / "personas.json")


def trouver_persona(data, ref):
    ref = (ref or "").strip().lower()
    for p in data["personas"]:
        if p["id"].lower() == ref or p["nom"].strip().lower() == ref:
            return p
    return None


def ajouter_persona(data, champs):
    nom = (champs.get("nom") or "").strip()
    if not nom:
        raise ErreurPersona("Le nom de la persona est obligatoire.")
    if trouver_persona(data, nom):
        raise ErreurPersona(f"Une persona « {nom} » existe déjà.")
    pid = f"P{max([int(p['id'][1:]) for p in data['personas']] + [0]) + 1:03d}"
    p = {"id": pid, "statut": "active", "cree_le": horodatage(), "photo_verifiee": False, "comptes": []}
    for k in CHAMPS_PERSONA:
        p[k] = (champs.get(k) or "").strip()
    p["nom"] = nom
    p["pays"] = p["pays"].upper()
    data["personas"].append(p)
    return p


def modifier_persona(p, champs):
    for k in CHAMPS_PERSONA:
        if champs.get(k) is not None:
            p[k] = str(champs[k]).strip().upper() if k == "pays" else str(champs[k]).strip()
    if champs.get("statut"):
        if champs["statut"] not in STATUTS_PERSONA:
            raise ErreurPersona("Statut inconnu : " + ", ".join(STATUTS_PERSONA))
        p["statut"] = champs["statut"]
    if champs.get("photo_verifiee") is not None:
        p["photo_verifiee"] = bool(champs["photo_verifiee"])


def compte_persona(p, plateforme, identifiant="", cree_le="", statut="", keepass="", utilise=False, url=""):
    plateforme = (plateforme or "").strip()
    if not plateforme:
        raise ErreurPersona("Plateforme obligatoire.")
    if statut and statut not in STATUTS_COMPTE:
        raise ErreurPersona("Statut de compte inconnu : " + ", ".join(STATUTS_COMPTE))
    c = next((c for c in p["comptes"] if c["plateforme"].lower() == plateforme.lower()), None)
    if not c:
        c = {"plateforme": plateforme, "identifiant": "", "url": "", "cree_le": dt.date.today().isoformat(),
             "statut": "actif", "keepass": "", "derniere_utilisation": ""}
        p["comptes"].append(c)
    for k, v in (("identifiant", identifiant), ("cree_le", cree_le), ("statut", statut), ("keepass", keepass), ("url", url)):
        if v:
            c[k] = v.strip()
    if utilise:
        c["derniere_utilisation"] = dt.date.today().isoformat()
    return c


def enquetes_ouvertes():
    """Enquêtes lisibles (non verrouillées), avec leur fiche."""
    res = []
    for f in sorted(racine().glob("*/enquete.json")):
        try:
            res.append(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            pass
    return res


def enquetes_de(p, enquetes=None):
    enquetes = enquetes if enquetes is not None else enquetes_ouvertes()
    return [m for m in enquetes if m.get("persona_id") == p["id"]
            or (not m.get("persona_id") and (m.get("persona") or "").strip().lower() == p["nom"].lower())]


def _age_jours(date_iso):
    try:
        return (dt.date.today() - dt.date.fromisoformat(date_iso[:10])).days
    except (ValueError, TypeError):
        return None


def alertes_personas(data, enquetes=None):
    """Contrôles de cloisonnement : renvoie une liste d'alertes (niveau, persona, message)."""
    enquetes = enquetes if enquetes is not None else enquetes_ouvertes()
    al = []
    delai = int(CFG.get("rechauffer_apres_jours", 30))

    def ajouter(niveau, p, msg):
        al.append({"niveau": niveau, "persona": p["id"], "nom": p["nom"], "message": msg})

    for p in data["personas"]:
        actives = [m for m in enquetes_de(p, enquetes) if m.get("statut") != "archivee"]
        if p["statut"] == "grillee" and actives:
            ajouter("alerte", p, f"persona GRILLÉE encore utilisée par : {', '.join(m['nom'] for m in actives)}")
        if len(actives) > 1:
            ajouter("alerte", p, f"utilisée par {len(actives)} enquêtes en cours ({', '.join(m['nom'] for m in actives)}) : "
                                 "une persona ne doit servir qu'à une enquête")
        for m in actives:
            if p.get("pays") and m.get("pays") and p["pays"] != m["pays"]:
                ajouter("alerte", p, f"pays de la persona ({p['pays']}) ≠ sortie VPN de l'enquête « {m['nom']} » ({m['pays']})")
        if p["statut"] == "active" and p.get("photo") and not p.get("photo_verifiee"):
            ajouter("rappel", p, "photo de profil pas encore vérifiée par recherche d'image inversée")
        for c in p["comptes"]:
            if c["statut"] == "actif":
                age = _age_jours(c.get("derniere_utilisation") or c.get("cree_le"))
                if age is not None and age > int(CFG.get("fermeture_compte_apres_jours", 90)):
                    ajouter("alerte", p, f"compte {c['plateforme']} inactif depuis {age} jours : risque de fermeture par la "
                                         "plateforme (activité banale à reprendre d'urgence)")
                elif age is not None and age > delai:
                    ajouter("rappel", p, f"compte {c['plateforme']} inactif depuis {age} jours : à réchauffer (activité banale)")
            if c["statut"] == "grille" and p["statut"] != "grillee":
                ajouter("rappel", p, f"compte {c['plateforme']} grillé : faut-il griller toute la persona ?")
    autres = [p for p in data["personas"] if p["statut"] != "retiree"]
    for champ, lib in (("email", "e-mail"), ("telephone", "téléphone"), ("photo", "photo")):
        vus = {}
        for p in autres:
            v = (p.get(champ) or "").strip().lower()
            if v:
                vus.setdefault(v, []).append(p)
        for v, ps in vus.items():
            if len(ps) > 1:
                for p in ps:
                    ajouter("alerte", p, f"même {lib} que {', '.join(x['nom'] for x in ps if x is not p)} : les personas sont reliables")
    return al


def noter_usage(data, p, enquete, action, detail=""):
    data.setdefault("usages", []).append({"date": horodatage(), "persona": p["id"], "enquete": enquete,
                                          "action": action, "detail": detail})
    p["derniere_utilisation"] = horodatage()


def _persona_ou_erreur(data, ref):
    p = trouver_persona(data, ref)
    if not p:
        erreur(f"Persona « {ref} » inconnue. Voir : enquete persona")
    return p


def cmd_persona(a):
    action = a.action or "liste"
    if action == "init":
        if dossier_personas().exists() or est_chiffree(PERSONAS):
            erreur("Le répertoire des personas existe déjà.")
        if a.chiffrer:
            creer_coffre(PERSONAS, "Répertoire des personas", lire_mdp(a, confirmer=True))
        sauver_personas({"personas": [], "usages": []})
        ok("Répertoire des personas créé" + (" (chiffré)." if a.chiffrer else "."))
        return
    if action == "deverrouiller":
        monter_coffre(PERSONAS, lire_mdp(a))
        ok("Répertoire des personas déverrouillé.")
        return
    if action == "verrouiller":
        if demonter_coffre(PERSONAS):
            ok("Répertoire des personas verrouillé.")
        return
    if action == "chiffrer":
        if est_chiffree(PERSONAS):
            erreur("Le répertoire des personas est déjà chiffré.")
        if not dossier_personas().exists():
            sauver_personas({"personas": [], "usages": []})
        afficher_cle(migrer_vers_coffre(dossier_personas(), PERSONAS, "Répertoire des personas", None,
                                        lire_mdp(a, confirmer=True)))
        ok("Répertoire des personas chiffré.")
        return
    try:
        data = charger_personas()
    except ErreurPersona as e:
        erreur(str(e))
    champs = {k: getattr(a, k, None) for k in CHAMPS_PERSONA}
    try:
        if action == "liste":
            if not data["personas"]:
                info("Aucune persona. Créez-en une : enquete persona ajouter \"Prénom Nom\" --pays FR")
                return
            enq = enquetes_ouvertes()
            al = alertes_personas(data, enq)
            tetes = ("ID", "NOM", "PAYS", "STATUT", "COMPTES", "ENQUÊTES", "ALERTES")
            rangs = [(p["id"], p["nom"], p.get("pays") or "-", STATUTS_PERSONA.get(p["statut"], p["statut"]),
                      str(len(p["comptes"])), ", ".join(m["slug"] for m in enquetes_de(p, enq)) or "-",
                      str(sum(1 for x in al if x["persona"] == p["id"]))) for p in data["personas"]]
            larg = [max(len(x[i]) for x in rangs + [tetes]) for i in range(len(tetes))]
            for r in [tetes] + rangs:
                print("  ".join(v.ljust(larg[i]) for i, v in enumerate(r)))
            if al:
                print()
                for x in al:
                    print(("  " + coul("ALERTE", "31") if x["niveau"] == "alerte" else "  " + coul("rappel", "33"))
                          + f"  {x['nom']} : {x['message']}")
        elif action == "ajouter":
            champs["nom"] = a.ref
            p = ajouter_persona(data, champs)
            sauver_personas(data)
            ok(f"Persona {p['id']} créée : {p['nom']}")
            print("  Ajoutez ses comptes : enquete persona compte " + p["id"] + " LinkedIn identifiant --keepass \"Personas/…\"")
        elif action == "voir":
            p = _persona_ou_erreur(data, a.ref)
            print(coul(f"{p['id']} — {p['nom']}", "1") + f"  ({STATUTS_PERSONA.get(p['statut'], p['statut'])})")
            for k, lib in (("naissance", "Naissance"), ("ville", "Ville"), ("pays", "Pays / sortie VPN"), ("vpn", "Interface VPN"),
                           ("email", "E-mail"), ("telephone", "Téléphone"), ("photo", "Photo de profil"), ("recit", "Récit"),
                           ("notes", "Notes")):
                if p.get(k):
                    print(f"  {lib:<20} {p[k]}")
            print(f"  {'Photo vérifiée':<20} {'oui' if p.get('photo_verifiee') else 'non'}")
            print(f"  {'Créée le':<20} {p['cree_le']}")
            if p["comptes"]:
                print(coul("\n  Comptes", "1"))
                for c in p["comptes"]:
                    age = _age_jours(c.get("cree_le"))
                    print(f"    {c['plateforme']:<14} {c.get('identifiant') or '-':<24} {STATUTS_COMPTE.get(c['statut'], c['statut']):<13}"
                          f" âge {age if age is not None else '?'} j · dernière utilisation {c.get('derniere_utilisation') or '-'}"
                          + (f" · coffre : {c['keepass']}" if c.get("keepass") else ""))
            us = [u for u in data.get("usages", []) if u["persona"] == p["id"]]
            if us:
                print(coul("\n  Historique d'usage", "1"))
                for u in us[-15:]:
                    print(f"    {u['date']}  {u['enquete']:<20} {u['action']} {u.get('detail') or ''}")
            for x in alertes_personas(data):
                if x["persona"] == p["id"]:
                    print(("  " + coul("ALERTE", "31") if x["niveau"] == "alerte" else "  " + coul("rappel", "33")) + "  " + x["message"])
        elif action == "modifier":
            p = _persona_ou_erreur(data, a.ref)
            champs["nom"] = a.nom_modif
            champs["statut"] = a.statut
            champs["photo_verifiee"] = True if a.photo_verifiee else None
            modifier_persona(p, champs)
            sauver_personas(data)
            ok(f"Persona {p['id']} mise à jour.")
        elif action == "compte":
            p = _persona_ou_erreur(data, a.ref)
            c = compte_persona(p, a.plateforme, a.identifiant or "", a.cree_le or "", a.statut_compte or "", a.keepass or "",
                               a.utilise, a.url or "")
            if a.utilise:
                noter_usage(data, p, (active() or {}).get("slug") or "-", "compte", c["plateforme"])
            sauver_personas(data)
            ok(f"Compte {c['plateforme']} de {p['nom']} enregistré.")
        elif action == "griller":
            p = _persona_ou_erreur(data, a.ref)
            p["statut"] = "grillee"
            p["grillee_le"] = horodatage()
            p["raison"] = a.raison or ""
            exposees = sorted({u["enquete"] for u in data.get("usages", []) if u["persona"] == p["id"]} |
                              {m["slug"] for m in enquetes_de(p)})
            noter_usage(data, p, "-", "grillée", a.raison or "")
            sauver_personas(data)
            avert(f"Persona {p['nom']} grillée. Elle ne pourra plus ouvrir de session (sauf --forcer).")
            if exposees:
                print("  Enquêtes exposées (la cible a pu relier ces enquêtes à cette identité) : " + ", ".join(exposees))
        elif action == "fiche":
            p = _persona_ou_erreur(data, a.ref)
            f = ecrire_fiche_persona(data, p, pdf=getattr(a, "pdf", False))
            ok(f"Fiche imprimable : {f}")
            info("Elle contient l'identité fictive complète : imprimez-la ou rangez-la à l'abri, ne la transmettez pas.")
        elif action == "verifier":
            al = alertes_personas(data)
            if not al:
                ok("Aucune alerte : cloisonnement des personas correct.")
            for x in al:
                print(("  " + coul("ALERTE", "31") if x["niveau"] == "alerte" else "  " + coul("rappel", "33"))
                      + f"  {x['nom']} : {x['message']}")
            if any(x["niveau"] == "alerte" for x in al):
                sys.exit(1)
    except ErreurPersona as e:
        erreur(str(e))
