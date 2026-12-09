# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — 2.1 : feuille de route, session sans réseau, fiches entreprises, QR codes, adresses sur la carte,
# comparaison d'écriture, chemin entre deux pistes, archivage public, import depuis d'autres outils
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- feuille de route par type de cible
def _journal_contient(d, *mots):
    f = d / "journal.md"
    if not f.is_file():
        return False
    t = f.read_text(encoding="utf-8", errors="replace").lower()
    return any(m.lower() in t for m in mots)


def _scan_fait(d, *types):
    s_ = d / "exports" / "scans"
    return s_.is_dir() and any(re.match(r"^\d{8}T\d{6}Z_(" + "|".join(types) + r")_", x.name) for x in s_.iterdir())


def _pistes(d, *types):
    return [x for x in selecteurs(d) if x["type"] in types]


def _fichiers(d, motif):
    return any((d / "exports").glob(motif)) if (d / "exports").is_dir() else False


ETAPES_COMMUNES_DEBUT = [
    ("objectif", "Objectif et cadre écrits", "Ce que vous cherchez, pour qui, sur quelle base légale (Réglages de l'enquête).", "reglages",
     lambda d, m: bool((m.get("description") or "").strip())),
    ("checklist", "Checklist OPSEC passée", "Avant la première session : enquete checklist.", "pistes",
     lambda d, m: _journal_contient(d, "Checklist OPSEC")),
]
ETAPES_COMMUNES_FIN = [
    ("croiser", "Croisement avec vos autres enquêtes", "Les pastilles « aussi dans » de l'onglet Pistes, ou enquete croiser.", "pistes",
     lambda d, m: _journal_contient(d, "Croisement")),
    ("coter", "Sources cotées", "Fiabilité de la source × crédibilité de l'information (A1–F6) sur les pistes importantes.", "pistes",
     lambda d, m: any(x.get("cotation") for x in selecteurs(d))),
    ("hypotheses", "Hypothèses concurrentes", "Au moins deux explications confrontées aux éléments (onglet Hypothèses).", "hypotheses",
     lambda d, m: len((charger_json(d / "hypotheses.json", {}) or {}).get("hypotheses", [])) >= 2),
    ("synthese", "Note de synthèse", "Conclusion et niveau de confiance (onglet Hypothèses).", "hypotheses",
     lambda d, m: (d / "synthese.json").is_file()),
    ("rapport", "Rapport produit", "Rapport HTML ou PDF, signé si possible (onglet Rapports).", "rapports",
     lambda d, m: _fichiers(d, "rapport_*")),
]
ETAPES_TYPE = {
    "pseudo": [
        ("scan", "Comptes au même pseudo", "Scanner le pseudo (Sherlock, Maigret…).", "pistes", lambda d, m: _scan_fait(d, "pseudo")),
        ("variantes", "Variantes du pseudo", "Les écritures proches (enquete variantes).", "pistes", lambda d, m: _journal_contient(d, "variantes")),
        ("visiter", "Profils visités et capturés", "Ouvrir les comptes trouvés dans le navigateur de l'enquête (capture automatique).", "preuves",
         lambda d, m: (d / "captures" / "auto").is_dir() and any((d / "captures" / "auto").iterdir())),
        ("avatars", "Même photo de profil", "Comparer les photos des comptes (bouton Photos de profil).", "preuves",
         lambda d, m: _journal_contient(d, "photo de profil")),
        ("dater", "Dater les identifiants", "Date de création cachée dans les identifiants (onglet Chronologie).", "chrono",
         lambda d, m: _journal_contient(d, "Identifiant daté")),
        ("horaire", "Profil horaire", "Au moins une dizaine d'événements datés avec l'heure (onglet Chronologie).", "chrono",
         lambda d, m: (d / "chronologie.csv").is_file() and len(lire_csv(d / "chronologie.csv")) >= 10),
        ("style", "Comparer l'écriture de deux comptes", "Si deux comptes semblent tenus par la même personne (onglet Hypothèses).", "hypotheses",
         lambda d, m: _journal_contient(d, "Comparaison d'écriture")),
    ],
    "email": [
        ("scan", "Services liés à l'e-mail", "Scanner l'e-mail (holehe, fuites, Gravatar…).", "pistes", lambda d, m: _scan_fait(d, "email")),
        ("domaine", "Domaine de l'adresse", "Si ce n'est pas un webmail : qui le possède ?", "pistes",
         lambda d, m: bool(_pistes(d, "domaine")) or _scan_fait(d, "domaine")),
        ("pseudo", "Pseudo tiré de l'adresse", "La partie avant @ sert souvent de pseudo ailleurs.", "pistes", lambda d, m: bool(_pistes(d, "pseudo"))),
        ("historique", "Anciennes traces", "Wayback, moteurs de recherche, pages capturées.", "preuves", lambda d, m: _journal_contient(d, "Historique")),
    ],
    "telephone": [
        ("numero", "Analyse du numéro", "Pays, type, opérateur d'origine, écritures à rechercher (enquete numero).", "pistes",
         lambda d, m: _journal_contient(d, "Numéro analysé")),
        ("scan", "Comptes liés au numéro", "Scanner le numéro.", "pistes", lambda d, m: _scan_fait(d, "telephone")),
        ("ecritures", "Recherche des différentes écritures", "+33 6…, 06…, 06 12… dans les moteurs.", "recherche",
         lambda d, m: _journal_contient(d, "écritures")),
    ],
    "domaine": [
        ("scan", "Domaine scanné", "WHOIS, DNS, certificats, sous-domaines.", "pistes", lambda d, m: _scan_fait(d, "domaine")),
        ("historique", "Historique Wayback", "Anciennes versions et anciennes adresses du site.", "preuves", lambda d, m: _journal_contient(d, "Historique")),
        ("traceurs", "Identifiants publicitaires", "Sites qui partagent un même Analytics/AdSense (enquete traceurs).", "preuves",
         lambda d, m: _journal_contient(d, "Identifiants publicitaires")),
        ("favicon", "Empreinte de l'icône", "Serveurs de la même infrastructure (enquete favicon).", "preuves", lambda d, m: _journal_contient(d, "Empreinte d'icône")),
        ("sosies", "Domaines sosies", "Domaines qui imitent celui-ci (enquete sosies).", "pistes", lambda d, m: _journal_contient(d, "sosies")),
        ("auteurs", "Auteurs des documents", "Métadonnées des PDF et documents du site (enquete auteurs).", "preuves",
         lambda d, m: _journal_contient(d, "Métadonnées des documents")),
        ("entreprise", "Société éditrice", "Mentions légales → SIREN → fiche entreprise.", "pistes",
         lambda d, m: _journal_contient(d, "Fiche entreprise") or bool(_pistes(d, "organisation"))),
    ],
    "image": [
        ("exif", "Métadonnées", "EXIF, GPS, appareil (scan image).", "preuves", lambda d, m: _scan_fait(d, "image")),
        ("authenticite", "Authenticité", "C2PA, marques d'IA, analyse ELA (enquete authenticite).", "preuves", lambda d, m: _journal_contient(d, "Authenticité")),
        ("inverse", "Recherche inversée", "Google Lens, Yandex, Bing, TinEye.", "preuves", lambda d, m: _journal_contient(d, "Recherche inversée")),
        ("lieu", "Lieu identifié", "Coordonnées ajoutées à la carte.", "carte", lambda d, m: bool(_pistes(d, "coordonnees"))),
        ("date", "Date et heure vérifiées", "Soleil, ombres, météo du jour (enquete meteo, enquete soleil).", "chrono",
         lambda d, m: _journal_contient(d, "Météo historique", "soleil")),
        ("texte", "Texte de l'image", "Enseignes, plaques, panneaux (OCR).", "preuves", lambda d, m: _journal_contient(d, "OCR")),
    ],
    "personne": [
        ("scan", "Nom recherché", "Scanner le nom (moteurs, réseaux).", "pistes", lambda d, m: _scan_fait(d, "personne")),
        ("comptes", "Comptes en ligne", "Au moins un compte ou une page rattachés.", "pistes", lambda d, m: bool(_pistes(d, "url", "pseudo"))),
        ("entreprises", "Mandats et entreprises", "Dirigeant d'une société ? (fiche entreprise).", "pistes",
         lambda d, m: _journal_contient(d, "Fiche entreprise") or bool(_pistes(d, "organisation"))),
        ("lieux", "Lieux", "Adresses placées sur la carte.", "carte", lambda d, m: bool(_pistes(d, "coordonnees"))),
        ("chrono", "Chronologie", "Les événements datés de la vie publique de la personne.", "chrono",
         lambda d, m: (d / "chronologie.csv").is_file() and len(lire_csv(d / "chronologie.csv")) >= 3),
    ],
    "organisation": [
        ("fiche", "Fiche entreprise", "Dirigeants, siège, établissements, statut (enquete entreprise).", "pistes",
         lambda d, m: _journal_contient(d, "Fiche entreprise")),
        ("dirigeants", "Dirigeants explorés", "Chaque dirigeant devient une piste personne.", "pistes", lambda d, m: bool(_pistes(d, "personne"))),
        ("site", "Site web analysé", "Domaine, mentions légales, historique.", "pistes", lambda d, m: bool(_pistes(d, "domaine"))),
        ("siege", "Siège sur la carte", "Vérifier l'adresse (domiciliation ? bureau réel ?).", "carte", lambda d, m: bool(_pistes(d, "coordonnees"))),
    ],
}


def feuille_de_route(d, meta):
    etat = charger_json(d / "feuille-de-route.json", {}) or {}
    res = []
    for id_, titre, aide, onglet, test in ETAPES_COMMUNES_DEBUT + ETAPES_TYPE.get(meta.get("type"), []) + ETAPES_COMMUNES_FIN:
        try:
            auto = bool(test(d, meta))
        except Exception:  # noqa: BLE001 — une étape illisible ne doit pas bloquer l'affichage
            auto = False
        manuel = etat.get(id_)
        res.append({"id": id_, "titre": titre, "aide": aide, "onglet": onglet, "auto": auto,
                    "fait": manuel == "fait" or (auto and manuel != "ignore"), "ignore": manuel == "ignore"})
    return res


def cmd_feuille(a):
    d, meta = resoudre(a.enquete)
    if a.action in ("cocher", "ignorer", "decocher"):
        if not a.etape:
            erreur("Précisez l'étape : enquete feuille cocher ID (identifiants dans la liste)")
        etat = charger_json(d / "feuille-de-route.json", {}) or {}
        if a.action == "decocher":
            etat.pop(a.etape, None)
        else:
            etat[a.etape] = "fait" if a.action == "cocher" else "ignore"
        (d / "feuille-de-route.json").write_text(json.dumps(etat, ensure_ascii=False), encoding="utf-8")
    F = feuille_de_route(d, meta)
    pris = [x for x in F if not x["ignore"]]
    print(coul(f"Feuille de route — {meta['nom']} ({TYPES.get(meta.get('type'), meta.get('type'))}) : "
               f"{sum(x['fait'] for x in pris)}/{len(pris)}", "1"))
    for x in F:
        marque = coul("✓", "32") if x["fait"] else coul("–", "2") if x["ignore"] else "☐"
        print(f"  {marque} {x['id']:<12} {x['titre']}" + ("" if x["fait"] or x["ignore"] else f" — {x['aide']}"))
    info("Étape faite autrement : enquete feuille cocher ID ; sans objet : enquete feuille ignorer ID.")


# --------------------------------------------------------------------------- session d'analyse sans réseau
FICHIER_HORS_LIGNE = STATE_DIR / "hors-ligne.json"


def etat_hors_ligne():
    return charger_json(FICHIER_HORS_LIGNE, None)


def cmd_hors_ligne(a):
    action = a.action or "etat"
    if action == "etat":
        e_ = etat_hors_ligne()
        return info(f"Réseau coupé depuis {e_['depuis']}." if e_ else "Réseau actif (pas de session sans réseau).")
    if not shutil.which("nmcli"):
        erreur("NetworkManager (nmcli) absent : coupure impossible ici.")
    if action == "activer":
        r = subprocess.run(["nmcli", "networking", "off"], capture_output=True, text=True)
        if r.returncode != 0:
            erreur(f"Coupure refusée : {(r.stderr or r.stdout).strip()[:200]}")
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        FICHIER_HORS_LIGNE.write_text(json.dumps({"depuis": horodatage()}), encoding="utf-8")
        act_ = active()
        if act_:
            journal(racine() / act_["slug"], "Session d'analyse sans réseau : toutes les connexions coupées.")
        ok("Réseau coupé : rien ne peut entrer ni sortir. Ouvrez les documents douteux, analysez, puis : enquete hors-ligne desactiver")
        return
    if action == "desactiver":
        subprocess.run(["nmcli", "networking", "on"], capture_output=True)
        FICHIER_HORS_LIGNE.unlink(missing_ok=True)
        info("Réseau rétabli ; attente du VPN…")
        for _ in range(30):
            if interfaces_vpn():
                break
            time.sleep(1)
        vpns = interfaces_vpn()
        (ok if vpns else avert)(f"VPN actif : {', '.join(vpns)}." if vpns else
                                "VPN pas encore actif : le kill-switch bloque tout en attendant. enquete vpn activer NOM si besoin.")
        act_ = active()
        if act_:
            journal(racine() / act_["slug"], "Fin de la session sans réseau.")
        return
    erreur("Actions : etat, activer, desactiver")


# --------------------------------------------------------------------------- entreprises françaises (API publique)
def luhn_ok(chiffres):
    s_ = 0
    for i, c in enumerate(reversed(chiffres)):
        n = int(c) * (2 if i % 2 else 1)
        s_ += n - 9 if n > 9 else n
    return s_ % 10 == 0


def siren_valide(v):
    c = re.sub(r"\D", "", v)
    return len(c) in (9, 14) and luhn_ok(c) and len(set(c)) > 2 and (len(c) == 9 or luhn_ok(c[:9]) or c[:9] == "356000000")


def iban_valide(v):
    c = re.sub(r"\s", "", v).upper()
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", c):
        return False
    n = "".join(str(int(x, 36)) for x in c[4:] + c[:4])
    return int(n) % 97 == 1


RE_SIREN_TEXTE = re.compile(r"(?i)\b(?:SIREN|SIRET|RCS(?:\s+[A-ZÀ-ÿ' -]{2,30})?|n°\s*TVA[^0-9]{0,10}FR\s?\d{2})\D{0,12}"
                            r"(\d{3}[\s.]?\d{3}[\s.]?\d{3}(?:[\s.]?\d{5})?)\b")
RE_IBAN_TEXTE = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){2,7}(?:[ ]?[A-Z0-9]{1,4})?\b")


def identifiants_legaux(texte):
    """SIREN/SIRET (précédés de leur mention, clé valide) et IBAN (clé valide) trouvés dans un texte."""
    res = []
    for m in RE_SIREN_TEXTE.finditer(texte):
        c = re.sub(r"\D", "", m.group(1))
        if siren_valide(c):
            res.append(("organisation", f"SIREN {c[:9]}"))
    for m in RE_IBAN_TEXTE.finditer(texte):
        if iban_valide(m.group(0)):
            res.append(("autre", "IBAN " + re.sub(r"\s", "", m.group(0))))
    return res


def fiche_entreprise(q):
    q = q.strip()
    c = re.sub(r"\D", "", q)
    if len(c) in (9, 14) and siren_valide(c):
        q = c[:9]
    data = _http_json("https://recherche-entreprises.api.gouv.fr/search?per_page=5&q=" + urllib.parse.quote(q))
    R = data.get("results") or []
    exacts = [r for r in R if r.get("siren") == q]
    return (exacts or R), data.get("total_results", len(R))


def cmd_entreprise(a):
    d, meta = resoudre(a.enquete)
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    try:
        R, total = fiche_entreprise(a.requete)
    except (urllib.error.URLError, OSError, ValueError) as e:
        erreur(f"Annuaire des entreprises injoignable : {e}")
    if not R:
        erreur("Aucune entreprise trouvée.")
    if len(R) > 1 and a.choix is None and not re.fullmatch(r"\d{9}", a.requete.strip()):
        print(coul(f"{total} résultat(s) — précisez avec --choix N (ou le SIREN) :", "1"))
        for i, r in enumerate(R, 1):
            print(f"  {i}. {r.get('nom_complet')} — SIREN {r.get('siren')} — {(r.get('siege') or {}).get('libelle_commune') or '?'}"
                  f" — créée le {r.get('date_creation') or '?'}{' — FERMÉE' if r.get('etat_administratif') == 'C' else ''}")
        return
    r = R[(a.choix or 1) - 1] if a.choix and a.choix <= len(R) else R[0]
    siege = r.get("siege") or {}
    siren = r.get("siren")
    sortie = d / "exports" / f"entreprise_{siren}_{horodatage_fichier()}.json"
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    enregistrer_preuve(d, sortie, source=f"https://annuaire-entreprises.data.gouv.fr/entreprise/{siren}",
                       note=f"fiche entreprise (API Recherche d'entreprises) : {r.get('nom_complet')}")
    racine_, _c = ajouter_selecteur(d, "organisation", f"{r.get('nom_complet')} (SIREN {siren})",
                                    source=f"annuaire-entreprises.data.gouv.fr/entreprise/{siren}",
                                    note=f"créée le {r.get('date_creation')}, état {'actif' if r.get('etat_administratif') == 'A' else 'fermé'}, "
                                         f"activité {r.get('activite_principale')}, {r.get('nombre_etablissements_ouverts') or '?'} établissement(s) ouvert(s)")
    n = 0
    for dg in r.get("dirigeants") or []:
        if dg.get("type_dirigeant") == "personne morale":
            nom, t_ = f"{dg.get('denomination')} (SIREN {dg.get('siren')})", "organisation"
        else:
            nom, t_ = f"{(dg.get('prenoms') or '').title()} {(dg.get('nom') or '').upper()}".strip(), "personne"
        if nom:
            _s, cree = ajouter_selecteur(d, t_, nom, source=f"dirigeant de {r.get('nom_complet')}", lie_a=racine_["id"],
                                         note=f"{dg.get('qualite') or ''}" + (f", né(e) en {dg.get('annee_de_naissance')}" if dg.get("annee_de_naissance") else ""))
            n += cree
    if siege.get("adresse"):
        ajouter_selecteur(d, "adresse", siege["adresse"], source="siège (annuaire des entreprises)", lie_a=racine_["id"])
    if siege.get("latitude") and siege.get("longitude"):
        ajouter_selecteur(d, "coordonnees", f"{siege['latitude']}, {siege['longitude']}", source="siège (annuaire des entreprises)",
                          lie_a=racine_["id"], note=siege.get("adresse") or "")
    if r.get("date_creation"):
        ajouter_chrono(d, r["date_creation"], f"Création de {r.get('nom_complet')} (SIREN {siren})", "annuaire des entreprises")
    if r.get("date_fermeture"):
        ajouter_chrono(d, r["date_fermeture"], f"Fermeture de {r.get('nom_complet')}", "annuaire des entreprises")
    journal(d, f"Fiche entreprise : {r.get('nom_complet')} (SIREN {siren}) — {n} dirigeant(s) ajouté(s) aux pistes")
    print(coul(f"{r.get('nom_complet')} — SIREN {siren}", "1"))
    print(f"  {'Active' if r.get('etat_administratif') == 'A' else 'FERMÉE'} · créée le {r.get('date_creation')} · activité {r.get('activite_principale')}")
    print(f"  Siège : {siege.get('adresse') or '?'}")
    for dg in (r.get("dirigeants") or [])[:15]:
        print(f"  - {dg.get('denomination') or (str(dg.get('prenoms') or '') + ' ' + str(dg.get('nom') or '')).strip()} ({dg.get('qualite') or '?'})")
    ok(f"Fiche versée aux preuves ; {n} dirigeant(s), le siège et sa position ajoutés aux pistes et à la carte.")


# --------------------------------------------------------------------------- QR codes dans les images
def lire_qr(f):
    """Contenu des QR codes et codes-barres d'une image (zbarimg). [] si aucun ou outil absent."""
    if not shutil.which("zbarimg"):
        return []
    r = subprocess.run(["zbarimg", "--quiet", "--raw", "-Sdisable", "-Sqrcode.enable", str(f)],
                       capture_output=True, text=True, errors="replace", timeout=60)
    return [l.strip() for l in r.stdout.splitlines() if l.strip()]


def noter_qr(d, f, contenus):
    """Ajoute les QR décodés au texte de l'image (recherche, pistes détectées) et au journal."""
    t = f.with_name(f.name + ".ocr.txt")
    ancien = t.read_text(encoding="utf-8") if t.is_file() else ""
    if "## QR codes" not in ancien:
        t.write_text(ancien.rstrip() + "\n\n## QR codes\n\n" + "\n".join(contenus) + "\n", encoding="utf-8")
    for c in contenus:
        journal(d, f"QR code dans `{f.relative_to(d)}` : {c[:200]}"
                   + (" — à déplier sans l'ouvrir (enquete deplier)" if re.match(r"https?://", c, re.I) else ""))


# --------------------------------------------------------------------------- adresses ↔ coordonnées (Nominatim, via le VPN)
def geocoder(adresse):
    q = urllib.parse.urlencode({"q": adresse, "format": "jsonv2", "limit": 3, "addressdetails": 0})
    return [{"lat": float(x["lat"]), "lon": float(x["lon"]), "nom": x.get("display_name", "")}
            for x in _http_json("https://nominatim.openstreetmap.org/search?" + q, timeout=30)]


def geocoder_inverse(lat, lon):
    q = urllib.parse.urlencode({"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 18})
    return _http_json("https://nominatim.openstreetmap.org/reverse?" + q, timeout=30).get("display_name", "")


def cmd_geocoder(a):
    d, meta = resoudre(a.enquete)
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    v = a.valeur.strip()
    m = RE_COORD.match(v)
    try:
        if m:
            nom = geocoder_inverse(float(m.group(1)), float(m.group(2)))
            if not nom:
                erreur("Aucune adresse à ces coordonnées.")
            print(f"  {v} → {nom}")
            if not a.sans_ajout:
                c, _n = ajouter_selecteur(d, "coordonnees", f"{m.group(1)}, {m.group(2)}", source="saisie")
                ajouter_selecteur(d, "adresse", nom, source="OpenStreetMap (Nominatim), géocodage inverse", lie_a=c["id"])
            journal(d, f"Géocodage inverse : {v} → {nom}")
        else:
            R = geocoder(v)
            if not R:
                erreur("Adresse introuvable dans OpenStreetMap : simplifiez-la (rue, code postal, ville).")
            for i, x in enumerate(R, 1):
                print(f"  {i}. {x['lat']:.6f}, {x['lon']:.6f} — {x['nom']}")
            x = R[0]
            if not a.sans_ajout:
                p, _n = ajouter_selecteur(d, "adresse", v, source="saisie")
                ajouter_selecteur(d, "coordonnees", f"{x['lat']:.6f}, {x['lon']:.6f}", source="OpenStreetMap (Nominatim)",
                                  lie_a=p["id"], note=x["nom"][:200])
            journal(d, f"Géocodage : {v} → {x['lat']:.6f}, {x['lon']:.6f}")
            if len(R) > 1:
                avert("Plusieurs lieux possibles : le premier a été placé, vérifiez-le sur la carte.")
    except (urllib.error.URLError, OSError, ValueError) as e:
        erreur(f"OpenStreetMap injoignable : {e}")
    ok("Ajouté aux pistes et à la carte." if not a.sans_ajout else "Rien n'a été ajouté (--sans-ajout).")


# --------------------------------------------------------------------------- comparaison d'écriture (stylométrie simple)
MOTS_OUTILS = set("""le la les un une des de du et ou mais donc car ni que qui quoi dont où ce cette ces mon ma mes ton ta tes son sa ses
notre nos votre vos leur leurs je tu il elle on nous vous ils elles me te se lui y en ne pas plus très trop bien aussi alors puis
comme si quand avec sans pour par sur sous dans chez vers entre the a an and or but so of to in on at for with without is are was
were be been it this that these those i you he she we they not no yes very just also then if when as by from""".split())
RE_EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def texte_de_fichier(f):
    t = Path(f).read_text(encoding="utf-8", errors="replace")
    if Path(f).suffix.lower() in (".html", ".htm") or "<html" in t[:500].lower():
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    t = re.sub(r"^# Texte lu par OCR.*$", "", t, flags=re.M)
    return re.sub(r"[ \t]+", " ", t).strip()


def profil_ecriture(t):
    n = max(len(t), 1)
    mots = re.findall(r"[A-Za-zÀ-ÿ']+", t.lower())
    phrases = [p for p in re.split(r"[.!?…]+\s", t) if p.strip()]
    nm = max(len(mots), 1)
    traits = {
        "mots par phrase": len(mots) / max(len(phrases), 1),
        "lettres par mot": sum(len(m) for m in mots) / nm,
        "virgules ‰": t.count(",") * 1000 / n, "points d'exclamation ‰": t.count("!") * 1000 / n,
        "points d'interrogation ‰": t.count("?") * 1000 / n, "points de suspension ‰": (t.count("...") + t.count("…")) * 1000 / n,
        "majuscules %": sum(c.isupper() for c in t) * 100 / max(sum(c.isalpha() for c in t), 1),
        "emojis ‰": len(RE_EMOJI.findall(t)) * 1000 / n,
        "espace avant ! ? %": len(re.findall(r" [!?]", t)) * 100 / max(t.count("!") + t.count("?"), 1),
        "ponctuation répétée ‰": len(re.findall(r"([!?.])\1{2,}", t)) * 1000 / n,
    }
    outils = collections.Counter(m for m in mots if m in MOTS_OUTILS)
    trigrammes = collections.Counter(t.lower()[i:i + 3] for i in range(len(t) - 2))
    mots_rares = collections.Counter(m for m in mots if m not in MOTS_OUTILS and len(m) > 2)
    return {"n": len(t), "mots": len(mots), "traits": traits, "outils": outils, "trigrammes": trigrammes, "mots_rares": mots_rares}


def _cosinus(a, b):
    commun = set(a) & set(b)
    num = sum(a[k] * b[k] for k in commun)
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


def comparer_ecriture(ta, tb):
    A, B = profil_ecriture(ta), profil_ecriture(tb)
    c_tri = _cosinus(A["trigrammes"], B["trigrammes"])
    c_out = _cosinus(A["outils"], B["outils"])
    ecarts = []
    for k in A["traits"]:
        va, vb = A["traits"][k], B["traits"][k]
        ecarts.append(abs(va - vb) / max(abs(va), abs(vb), 1e-9) if max(abs(va), abs(vb)) > 0.05 else 0.0)
    proche_traits = 1 - sum(ecarts) / len(ecarts)
    score = round(100 * (0.45 * c_tri + 0.30 * c_out + 0.25 * proche_traits))
    communs = [m for m, _n in (A["mots_rares"] & B["mots_rares"]).most_common(40)
               if A["mots_rares"][m] >= 2 and B["mots_rares"][m] >= 2][:12]
    court = min(A["n"], B["n"])
    fiab = "faible (moins de 1 500 caractères)" if court < 1500 else "moyenne" if court < 6000 else "correcte"
    lecture = ("écritures très proches" if score >= 75 else "écritures assez proches" if score >= 60 else
               "écritures différentes" if score < 45 else "ressemblance modérée, non concluante")
    return {"score": score, "lecture": lecture, "fiabilite": fiab, "trigrammes": round(c_tri, 3), "mots_outils": round(c_out, 3),
            "traits": round(proche_traits, 3), "A": A, "B": B, "communs": communs}


def cmd_style(a):
    d, meta = resoudre(a.enquete)
    textes = []
    for x in (a.texte_a, a.texte_b):
        f = Path(x).expanduser()
        f = f if f.is_absolute() else d / x
        if not f.is_file():
            erreur(f"Fichier introuvable : {x} (un fichier texte ou une page capturée de l'enquête)")
        textes.append((f, texte_de_fichier(f)))
    r = comparer_ecriture(textes[0][1], textes[1][1])
    L = [f"# Comparaison d'écriture — {horodatage()}", "",
         f"- A : `{textes[0][0].name}` ({r['A']['n']} caractères, {r['A']['mots']} mots)",
         f"- B : `{textes[1][0].name}` ({r['B']['n']} caractères, {r['B']['mots']} mots)", "",
         f"**Score de ressemblance : {r['score']}/100 — {r['lecture']}** (fiabilité {r['fiabilite']})", "",
         f"- Fréquences de groupes de 3 caractères : {r['trigrammes']}",
         f"- Mots-outils (le, de, que, the…) : {r['mots_outils']}", f"- Habitudes de ponctuation et de forme : {r['traits']}", "",
         "| Trait | A | B |", "|---|---|---|"]
    L += [f"| {k} | {r['A']['traits'][k]:.1f} | {r['B']['traits'][k]:.1f} |" for k in r["A"]["traits"]]
    if r["communs"]:
        L += ["", "Mots peu courants employés plusieurs fois par les deux : " + ", ".join(r["communs"])]
    L += ["", "> Indice statistique, jamais une preuve d'identité : un même sujet, une même communauté, un modèle de texte commun ou un "
              "texte court donnent des scores élevés ; une même personne qui écrit dans des registres différents peut obtenir un score bas. "
              "À croiser avec des éléments indépendants (horaires, comptes liés, photos)."]
    sortie = d / "exports" / f"stylometrie_{horodatage_fichier()}.md"
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text("\n".join(L) + "\n", encoding="utf-8")
    journal(d, f"Comparaison d'écriture : `{textes[0][0].name}` / `{textes[1][0].name}` → {r['score']}/100 ({r['lecture']})")
    print("\n".join(L[3:12]))
    ok(f"Détail : {sortie.relative_to(d)}")
    return r


# --------------------------------------------------------------------------- chemin entre deux pistes
def chemin_pistes(d, de, a_):
    """Plus court chemin (liens « découle de ») entre deux pistes : [ids] ou []."""
    S_ = {s_["id"]: s_ for s_ in selecteurs(d)}
    if de not in S_ or a_ not in S_:
        return []
    voisins = collections.defaultdict(set)
    for s_ in S_.values():
        p = s_.get("lie_a") or "cible"
        voisins[s_["id"]].add(p)
        voisins[p].add(s_["id"])
    prec, file_ = {de: None}, collections.deque([de])
    while file_:
        x = file_.popleft()
        if x == a_:
            break
        for v in voisins[x]:
            if v not in prec:
                prec[v] = x
                file_.append(v)
    if a_ not in prec:
        return []
    res, x = [], a_
    while x is not None:
        res.append(x)
        x = prec[x]
    return res[::-1]


def decrire_chemin(d, meta, ids):
    S_ = {s_["id"]: s_ for s_ in selecteurs(d)}

    def nom(x):
        s_ = S_.get(x)
        return f"{x} {s_['type']} « {s_['valeur']} »" if s_ else f"point de départ de l'enquête « {meta['nom']} »"

    lignes = [nom(ids[0])]
    for prec, x in zip(ids, ids[1:]):
        s_, p_ = S_.get(x), S_.get(prec)
        if s_ and (s_.get("lie_a") or "cible") == prec:
            lien = f"découle {'du point de départ' if prec == 'cible' else 'de ' + prec} : {s_.get('source') or 'lien noté'}"
        else:
            lien = f"{prec} en découle : {(p_ or {}).get('source') or 'lien noté'}"
        lignes.append(f"  → {nom(x)}   [{lien}]")
    return lignes


def cmd_chemin(a):
    d, meta = resoudre(a.enquete)
    ids = chemin_pistes(d, a.de.upper(), a.vers.upper())
    if not ids:
        erreur("Aucun chemin entre ces deux pistes (vérifiez les numéros, onglet Pistes).")
    print("\n".join(decrire_chemin(d, meta, ids)))
    ok(f"{len(ids) - 1} lien(s). Dans l'interface : onglet Graphe, « Montrer le chemin ».")


# --------------------------------------------------------------------------- archivage public (Wayback Machine, archive.today)
def archiver_publiquement(url):
    req = urllib.request.Request("https://web.archive.org/save/" + url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        final = r.geturl()
        loc = r.headers.get("Content-Location") or ""
    if loc.startswith("/web/"):
        final = "https://web.archive.org" + loc
    return final if "/web/" in final else ""


def cmd_archive_publique(a):
    d, meta = resoudre(a.enquete)
    url = a.url
    if re.fullmatch(r"P\d+", url, re.I):
        L = registre_lignes(d)
        n = int(url[1:])
        if not 1 <= n <= len(L) or not re.match(r"https?://", L[n - 1].get("source") or ""):
            erreur(f"La preuve {url} n'a pas d'adresse web d'origine.")
        url = L[n - 1]["source"]
    if not re.match(r"https?://", url):
        erreur("Adresse http(s) attendue, ou numéro de preuve (P12).")
    avert("Archiver publiquement signale à un tiers (Internet Archive) que cette page vous intéresse, et rend la copie consultable par tous. "
          "La cible peut le voir si elle surveille ses archives. Ne le faites que si la conservation publique prime sur la discrétion.")
    if not a.oui:
        if not sys.stdin.isatty() or input("  Confirmer l'archivage public ? (oui/non) ").strip().lower() not in ("oui", "o", "yes", "y"):
            return info("Archivage public annulé.")
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    try:
        lien = archiver_publiquement(url)
    except (urllib.error.URLError, OSError) as e:
        lien = ""
        avert(f"Wayback Machine : {e}")
    f = d / "archives-publiques.csv"
    lignes = lire_csv(f) if f.is_file() else []
    lignes.append({"date": horodatage(), "url": url, "archive": lien or "", "service": "Wayback Machine" if lien else "échec"})
    ecrire_csv(f, ["date", "url", "archive", "service"], lignes)
    journal(d, f"Archivage public de {url} → {lien or 'échec'}")
    if lien:
        ok(f"Copie publique : {lien}")
    print(f"  archive.today (à ouvrir dans le navigateur de l'enquête, captcha possible) : https://archive.ph/?run=1&url={urllib.parse.quote(url, safe='')}")
    return lien


# --------------------------------------------------------------------------- import depuis d'autres outils
TYPES_SPIDERFOOT = {"EMAILADDR": "email", "EMAILADDR_GENERIC": "email", "PHONE_NUMBER": "telephone", "USERNAME": "pseudo",
                    "INTERNET_NAME": "domaine", "DOMAIN_NAME": "domaine", "CO_HOSTED_SITE": "domaine", "AFFILIATE_INTERNET_NAME": "domaine",
                    "IP_ADDRESS": "ip", "IPV6_ADDRESS": "ip", "HUMAN_NAME": "personne", "PHYSICAL_ADDRESS": "adresse",
                    "COMPANY_NAME": "organisation", "BITCOIN_ADDRESS": "crypto", "ETHEREUM_ADDRESS": "crypto",
                    "SOCIAL_MEDIA": "url", "ACCOUNT_EXTERNAL_OWNED": "url", "LINKED_URL_EXTERNAL": "url", "PHYSICAL_COORDINATES": "coordonnees"}
NOMS_SPIDERFOOT = {"email address": "email", "generic email address": "email", "phone number": "telephone", "username": "pseudo",
                   "internet name": "domaine", "domain name": "domaine", "co-hosted site": "domaine", "affiliate - internet name": "domaine",
                   "ip address": "ip", "ipv6 address": "ip", "human name": "personne", "physical address": "adresse",
                   "company name": "organisation", "bitcoin address": "crypto", "ethereum address": "crypto",
                   "social media presence": "url", "account on external site": "url", "linked url - external": "url",
                   "physical coordinates": "coordonnees"}
TYPES_MALTEGO = {"emailaddress": "email", "phonenumber": "telephone", "alias": "pseudo", "domain": "domaine", "dnsname": "domaine",
                 "website": "domaine", "ipv4address": "ip", "ipv6address": "ip", "url": "url", "person": "personne",
                 "organization": "organisation", "company": "organisation", "location": "adresse", "image": "image",
                 "affiliation": "url", "twitter": "url", "facebook": "url", "cryptocurrencyaddress": "crypto"}
EXT_HUNCHLY = {".png", ".jpg", ".jpeg", ".mhtml", ".mht", ".html", ".htm", ".pdf", ".txt", ".json", ".csv", ".warc", ".gz"}


def _valeur_spiderfoot(t, v):
    m = re.search(r"<SFURL>(.*?)</SFURL>", v)
    return m.group(1) if m else v.split("\n")[0]


def importer_csv_outil(d, f, format_=None):
    with open(f, encoding="utf-8-sig", errors="replace", newline="") as h_:
        lignes = list(csv.reader(h_))
    if not lignes:
        return "vide", 0, 0
    entete = [c.strip().lower() for c in lignes[0]]
    n = ignores = 0
    if format_ == "spiderfoot" or (not format_ and "module" in entete and "data" in entete):
        it, iv = entete.index("type"), entete.index("data")
        ifp = entete.index("f/p") if "f/p" in entete else None
        isrc = entete.index("module")
        for l in lignes[1:]:
            if len(l) <= max(it, iv) or (ifp is not None and len(l) > ifp and l[ifp].strip() == "1"):
                ignores += 1
                continue
            t_ = l[it].strip().upper().replace(" ", "_")
            type_ = TYPES_SPIDERFOOT.get(t_) or NOMS_SPIDERFOOT.get(l[it].strip().lower())
            if not type_:
                ignores += 1
                continue
            _s, cree = ajouter_selecteur(d, type_, _valeur_spiderfoot(type_, l[iv]).strip()[:500], source=f"SpiderFoot ({l[isrc]})")
            n += cree
        return "SpiderFoot", n, ignores
    # Maltego : colonnes « type d'entité » + « valeur » (export en table), ou cellules maltego.Type suivies de la valeur
    for l in lignes[1:] if any(("type" in c) for c in entete) else lignes:
        paires = []
        if any("type" in c for c in entete) and any(c in ("value", "valeur", "entity value", "label") for c in entete):
            it = next(i for i, c in enumerate(entete) if "type" in c)
            iv = next(i for i, c in enumerate(entete) if c in ("value", "valeur", "entity value", "label"))
            if len(l) > max(it, iv):
                paires.append((l[it], l[iv]))
        else:
            paires += [(l[i], l[i + 1]) for i in range(len(l) - 1) if l[i].lower().startswith("maltego.")]
        if not paires:
            ignores += 1
        for t_, v in paires:
            cle = t_.lower().replace("maltego.", "").replace(" ", "")
            type_ = TYPES_MALTEGO.get(cle)
            if not type_ or not v.strip():
                ignores += 1
                continue
            _s, cree = ajouter_selecteur(d, type_, v.strip()[:500], source=f"Maltego ({t_})")
            n += cree
    return "Maltego", n, ignores


def importer_dossier_captures(d, src, outil="Hunchly"):
    """Verse aux preuves les pages et captures d'un export (dossier ou .zip), avec l'adresse d'origine si un CSV la donne."""
    with tempfile.TemporaryDirectory() as t:
        racine_src = Path(src)
        if racine_src.is_file() and zipfile.is_zipfile(racine_src):
            with zipfile.ZipFile(racine_src) as z:
                for m in z.infolist():
                    cible = (Path(t) / m.filename).resolve()
                    if not str(cible).startswith(str(Path(t).resolve())) or m.is_dir() or m.file_size > 500_000_000:
                        continue
                    cible.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(m) as a_, open(cible, "wb") as b_:
                        shutil.copyfileobj(a_, b_)
            racine_src = Path(t)
        urls = {}
        for c in racine_src.rglob("*.csv"):
            try:
                for l in csv.DictReader(open(c, encoding="utf-8-sig", errors="replace")):
                    u = next((v for k, v in l.items() if k and "url" in k.lower() and v and v.startswith("http")), None)
                    for k, v in l.items():
                        if v and u and k and any(x in k.lower() for x in ("file", "fichier", "screenshot", "capture", "page")):
                            urls[Path(v).name] = u
            except (csv.Error, UnicodeDecodeError, OSError):
                continue
        dest = d / "preuves" / "importees" / f"{horodatage_fichier()}_{slug(outil)}"
        connus = {l["sha256"] for l in registre_lignes(d)}
        n = deja = 0
        for f in sorted(racine_src.rglob("*")):
            if not f.is_file() or f.suffix.lower() not in EXT_HUNCHLY:
                continue
            if sha256_fichier(f) in connus:
                deja += 1
                continue
            cible = dest / f.relative_to(racine_src)
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, cible)
            enregistrer_preuve(d, cible, source=urls.get(f.name, ""), note=f"importée de {outil} ({f.name})")
            n += 1
        return n, deja, dest


def cmd_importer_outil(a):
    d, _meta = resoudre(a.enquete)
    f = Path(a.fichier).expanduser()
    if not f.exists():
        erreur(f"Introuvable : {f}")
    if f.is_dir() or zipfile.is_zipfile(f) or a.format == "hunchly":
        n, deja, dest = importer_dossier_captures(d, f, "Hunchly" if a.format in (None, "hunchly") else a.format)
        journal(d, f"Import de captures ({f.name}) : {n} fichier(s) versé(s) aux preuves")
        return ok(f"{n} fichier(s) versé(s) aux preuves dans {dest.relative_to(d)}" + (f" ({deja} déjà présent(s))" if deja else "") + ".")
    if f.suffix.lower() != ".csv":
        erreur("Formats : CSV de SpiderFoot ou de Maltego, dossier ou .zip d'export (Hunchly…).")
    outil, n, ign = importer_csv_outil(d, f, a.format)
    copie = d / "materiel" / f"import_{slug(outil)}_{f.name}"
    copie.parent.mkdir(exist_ok=True)
    shutil.copy2(f, copie)
    enregistrer_preuve(d, copie, source=f"export {outil}", note="fichier importé tel quel")
    journal(d, f"Import {outil} ({f.name}) : {n} piste(s) ajoutée(s), {ign} ligne(s) ignorée(s)")
    ok(f"{outil} : {n} piste(s) nouvelle(s), {ign} ligne(s) ignorée(s) (types non repris ou faux positifs). Le fichier d'origine est versé aux preuves.")
