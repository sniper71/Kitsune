# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — pistes, croisement entre enquêtes, recherche, chronologie
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- CSV utilitaires
def lire_csv(f):
    if not Path(f).is_file():
        return []
    with open(f, newline="", encoding="utf-8") as h:
        return list(csv.DictReader(h))


def ecrire_csv(f, champs, lignes):
    with open(f, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=champs, extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)


# --------------------------------------------------------------------------- sélecteurs (pistes)
def selecteurs(d):
    return lire_csv(d / "selecteurs.csv")


def ajouter_selecteur(d, type_, valeur, source="", lie_a="", note="", statut="a_explorer"):
    lignes = selecteurs(d)
    for l in lignes:
        if l["type"] == type_ and l["valeur"].strip().lower() == valeur.strip().lower():
            return l, False
    if lie_a and lie_a not in {l["id"] for l in lignes}:
        erreur(f"Sélecteur « {lie_a} » inconnu (voir : enquete pistes --tout).")
    nid = f"S{len(lignes) + 1:03d}"
    nouveau = {"id": nid, "type": type_, "valeur": valeur.strip(), "statut": statut, "source": source,
               "lie_a": lie_a, "note": note, "ajoute_le": horodatage()}
    lignes.append(nouveau)
    ecrire_csv(d / "selecteurs.csv", SEL_CHAMPS, lignes)
    journal(d, f"Sélecteur {nid} ajouté : {type_} « {valeur.strip()} »" + (f" (lié à {lie_a})" if lie_a else ""))
    try:
        autres = sorted(set(index_croise().get((type_, normaliser_valeur(type_, valeur)), {})) - {d.name})
    except Exception:  # noqa: BLE001 — le croisement est une aide, jamais un blocage
        autres = []
    if autres:
        avert(f"Croisement : {type_} « {valeur.strip()} » apparaît aussi dans l'enquête {', '.join(autres)}.")
        journal(d, f"Croisement : {nid} apparaît aussi dans l'enquête {', '.join(autres)}.")
    return nouveau, True


# --------------------------------------------------------------------------- croisement entre enquêtes
def normaliser_valeur(type_, v):
    v = unicodedata.normalize("NFKC", (v or "").strip()).lower()
    if type_ == "telephone":
        chiffres = re.sub(r"\D", "", v)
        return chiffres[-9:] if len(chiffres) >= 9 else chiffres   # +33 6 12… et 06 12… se rejoignent
    if type_ in ("url", "domaine"):
        v = re.sub(r"^[a-z]+://", "", v).removeprefix("www.").rstrip("/")
    if type_ == "pseudo":
        v = v.lstrip("@")
    return v


def index_croise():
    """{(type, valeur normalisée): {slug: id}} pour toutes les enquêtes lisibles (les coffres verrouillés sont illisibles)."""
    fichiers = sorted(racine().glob("*/selecteurs.csv"))
    return en_cache(("index_croise", str(racine())), fichiers + [racine()], _index_croise)


def _index_croise():
    idx = {}
    for f in racine().glob("*/selecteurs.csv"):
        if f.parent.name.startswith("formation-"):
            continue
        for l in lire_csv(f):
            if l.get("statut") == "ecarte":
                continue
            idx.setdefault((l["type"], normaliser_valeur(l["type"], l["valeur"])), {})[f.parent.name] = l["id"]
    return idx


def coffres_verrouilles():
    return [c["slug"] for c in index_coffres() if coffre_verrouille(c["slug"])]


def croisements(d, idx=None):
    """{id de piste: [enquêtes où la même valeur apparaît]} pour l'enquête d."""
    idx = idx if idx is not None else index_croise()
    res = {}
    for l in selecteurs(d):
        autres = sorted(set(idx.get((l["type"], normaliser_valeur(l["type"], l["valeur"])), {})) - {d.name})
        if autres:
            res[l["id"]] = autres
    return res


def cmd_croiser(a):
    idx = index_croise()
    fermes = coffres_verrouilles()
    if a.toutes:
        communs = sorted(((k, v) for k, v in idx.items() if len(v) > 1), key=lambda kv: (-len(kv[1]), kv[0]))
        if not communs:
            ok("Aucune piste commune entre vos enquêtes.")
        for (t, val), enq in communs:
            print(f"  {coul(t, '1'):<20} {val:<40} → " + ", ".join(f"{s} ({i})" for s, i in sorted(enq.items())))
    else:
        d, meta = resoudre(a.enquete)
        res = croisements(d, idx)
        if not res:
            ok(f"Aucune piste de « {meta['nom']} » n'apparaît dans une autre enquête.")
        sels = {l["id"]: l for l in selecteurs(d)}
        for i, autres in res.items():
            print(f"  {coul(i, '1')} {sels[i]['type']} « {sels[i]['valeur']} » → aussi dans : {', '.join(autres)}")
    if fermes:
        info(f"{len(fermes)} enquête(s) chiffrée(s) verrouillée(s) non consultée(s) : {', '.join(fermes)} "
             "(déverrouillez-les pour les inclure).")


TEXTE_EXT = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".xml", ".log", ".eml", ".tsv", ".yaml", ".yml", ".ndjson"}


def _texte_de(f):
    try:
        if f.stat().st_size > 30 * 1024 * 1024:
            return ""
        t = f.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if f.suffix.lower() in (".html", ".htm"):
        liens = sorted(set(html.unescape(x) for x in re.findall(r"""(?i)\bhref\s*=\s*["']([^"'#][^"']*)""", t)))
        t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", t)
        t = re.sub(r"(?s)<br\s*/?>|</(p|div|li|tr|h\d)>", "\n", t)
        t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t)) + "".join(f"\nlien : {u}" for u in liens)
    return t


def rechercher(dossiers, motif, regex=False, limite=300):
    """Recherche plein texte dans les enquêtes (notes, journal, pistes, scans, captures, preuves textuelles)."""
    rx = re.compile(motif if regex else re.escape(motif), re.I)
    res = []
    for d in dossiers:
        for f in sorted(d.rglob("*")):
            rel = f.relative_to(d)
            if not f.is_file() or rel.parts[0] in ("navigateur",) or f.suffix.lower() not in TEXTE_EXT:
                continue
            for n, ligne in enumerate(_texte_de(f).splitlines(), 1):
                m = rx.search(ligne)
                if not m:
                    continue
                ligne = re.sub(r"\s+", " ", ligne)
                m = rx.search(ligne)
                debut = max(0, m.start() - 70)
                res.append({"enquete": d.name, "fichier": rel.as_posix(), "ligne": n,
                            "extrait": ("…" if debut else "") + ligne[debut:m.end() + 90].strip(),
                            "trouve": m.group(0)})
                if len(res) >= limite:
                    return res
    return res


def cmd_chercher(a):
    if a.toutes:
        dossiers = sorted(f.parent for f in racine().glob("*/enquete.json"))
    else:
        dossiers = [resoudre(a.enquete)[0]]
    try:
        res = rechercher(dossiers, a.texte, a.regex)
    except re.error as e:
        erreur(f"Expression régulière invalide : {e}")
    for r in res:
        ext = r["extrait"].replace(r["trouve"], coul(r["trouve"], "1;31"))
        print(f"  {coul(r['enquete'] + '/' + r['fichier'], '36')}:{r['ligne']}  {ext}")
    print(f"\n  {len(res)} résultat(s)" + (" (limite atteinte)" if len(res) >= 300 else "") + ".")
    if a.toutes and coffres_verrouilles():
        info("Enquêtes chiffrées verrouillées non incluses : " + ", ".join(coffres_verrouilles()))


def marquer_selecteur(d, ident, statut):
    lignes = selecteurs(d)
    for l in lignes:
        if l["id"].lower() == ident.lower() or l["valeur"].lower() == ident.lower():
            l["statut"] = statut
            ecrire_csv(d / "selecteurs.csv", SEL_CHAMPS, lignes)
            journal(d, f"Sélecteur {l['id']} ({l['valeur']}) → {STATUTS[statut]}")
            return l
    return None


def cmd_ajouter(a):
    d, meta = resoudre(a.enquete)
    l, nouveau = ajouter_selecteur(d, a.type, a.valeur, a.source or "", (a.lien or "").upper(), a.note or "")
    if nouveau:
        ok(f"{l['id']} ajouté : {l['type']} « {l['valeur']} »   → enquete scan {l['type']} {l['valeur']!r}"
           if l["type"] in SCANS else f"{l['id']} ajouté : {l['type']} « {l['valeur']} »")
    else:
        info(f"Déjà connu : {l['id']} ({STATUTS.get(l['statut'], l['statut'])}).")


def cmd_pistes(a):
    d, meta = resoudre(a.enquete)
    lignes = selecteurs(d)
    if not a.tout:
        lignes = [l for l in lignes if l["statut"] in ("a_explorer", "en_cours")]
    if not lignes:
        info("Aucune piste ouverte." + ("" if a.tout else " (--tout pour tout voir)"))
        return
    tetes = ("ID", "TYPE", "VALEUR", "STATUT", "LIÉ À", "SOURCE")
    rangs = [(l["id"], l["type"], l["valeur"], STATUTS.get(l["statut"], l["statut"]), l["lie_a"] or "-",
              (l["source"] or "-")[:50]) for l in lignes]
    larg = [max(len(x[i]) for x in rangs + [tetes]) for i in range(len(tetes))]
    for r in [tetes] + rangs:
        print("  ".join(v.ljust(larg[i]) for i, v in enumerate(r)))
    a_faire = [l for l in lignes if l["statut"] == "a_explorer" and l["type"] in SCANS]
    if a_faire:
        print(f"\n  Suggestion : enquete scan {a_faire[0]['type']} {a_faire[0]['valeur']!r}")


def cmd_marquer(a):
    d, _ = resoudre(a.enquete)
    l = marquer_selecteur(d, a.ident, a.statut)
    if not l:
        erreur(f"Sélecteur « {a.ident} » introuvable.")
    ok(f"{l['id']} → {STATUTS[a.statut]}")


# --------------------------------------------------------------------------- chronologie
def cmd_chrono(a):
    d, _ = resoudre(a.enquete)
    f = d / "chronologie.csv"
    lignes = lire_csv(f)
    if a.date:
        if not a.texte:
            erreur("Usage : enquete chrono DATE \"événement\" [-s SOURCE]   (DATE au format AAAA-MM-JJ[ HH:MM])")
        if not re.match(r"^\d{4}(-\d{2}(-\d{2})?)?([ T]\d{2}:\d{2})?$", a.date):
            avert("Date hors format AAAA-MM-JJ[ HH:MM] : le tri chronologique risque d'être faux.")
        lignes.append({"date": a.date, "evenement": " ".join(a.texte), "source": a.source or "",
                       "ajoute_le": horodatage()})
        lignes.sort(key=lambda l: l["date"])
        ecrire_csv(f, CHRONO_CHAMPS, lignes)
        journal(d, f"Chronologie : {a.date} — {' '.join(a.texte)}")
        ok("Événement ajouté.")
        return
    if not lignes:
        info("Chronologie vide. Ajouter : enquete chrono 2024-05-12 \"Création du compte X\" -s URL")
    for l in lignes:
        print(f"  {l['date']:<17} {l['evenement']}" + (f"   [{l['source']}]" if l["source"] else ""))
