# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — exports, clés API, traduction, réglages, temps, contrôle qualité
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- échanges : Gephi / yEd / Maltego / MISP
MISP_TYPES = {"domaine": ("domain", "Network activity"), "url": ("url", "Network activity"), "ip": ("ip-dst", "Network activity"),
              "email": ("email-src", "Payload delivery"), "telephone": ("phone-number", "Other"),
              "personne": ("full-name", "Person"), "pseudo": ("text", "Other"), "organisation": ("text", "Other"),
              "adresse": ("text", "Other"), "coordonnees": ("text", "Other")}


def cmd_exporter(a):
    d, meta = resoudre(a.enquete)
    if a.format in ("kml", "gpx"):
        f, n = exporter_carte(d, meta, a.format)
        journal(d, f"Export {a.format} : `{f.relative_to(d)}` ({n} lieu(x))")
        ok(f"Export {a.format} : {f} ({n} lieu(x))")
        return info("Google Earth : Fichier → Ouvrir ; QGIS : glisser le fichier dans la carte." if a.format == "kml"
                    else "GPX : ouvrable dans OsmAnd, QGIS, Garmin BaseCamp…")
    sels = [s for s in selecteurs(d) if s["statut"] != "ecarte" or a.avec_ecartees]
    dest = d / "exports" / "echanges"
    dest.mkdir(parents=True, exist_ok=True)
    base = dest / f"{horodatage_fichier()}_{meta['slug']}"
    e = html.escape
    if a.format == "graphml":
        f = base.with_suffix(".graphml")
        cles = ["type", "valeur", "statut", "cotation", "source"]
        noeuds = "".join(f'  <node id="{e(s["id"])}">' + "".join(f'<data key="{k}">{e(s.get(k) or "")}</data>' for k in cles)
                         + f'<data key="label">{e(s["valeur"])}</data></node>\n' for s in sels)
        ids = {s["id"] for s in sels}
        aretes = "".join(f'  <edge source="{e(s["lie_a"])}" target="{e(s["id"])}"/>\n' for s in sels if s["lie_a"] in ids)
        f.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<graphml xmlns="http://graphml.graphdrawing.org/xmlns">\n'
                     + "".join(f'  <key id="{k}" for="node" attr.name="{k}" attr.type="string"/>\n' for k in cles + ["label"])
                     + f'  <graph id="{e(meta["slug"])}" edgedefault="directed">\n{noeuds}{aretes}  </graph>\n</graphml>\n',
                     encoding="utf-8")
    elif a.format == "maltego":
        f = base.with_suffix(".csv")
        par_id = {s["id"]: s for s in sels}
        with open(f, "w", newline="", encoding="utf-8") as h_:
            w = csv.writer(h_)
            w.writerow(["type_source", "valeur_source", "type_cible", "valeur_cible", "source_information"])
            for s in sels:
                p = par_id.get(s["lie_a"])
                w.writerow([p["type"], p["valeur"], s["type"], s["valeur"], s["source"]] if p
                           else [s["type"], s["valeur"], "", "", s["source"]])
    else:  # MISP
        import uuid
        f = base.with_suffix(".misp.json")
        attributs = []
        for s in sels:
            t = s["type"]
            if t == "crypto":
                typ, cat = ("btc", "Financial fraud") if not s["valeur"].lower().startswith("0x") else ("text", "Financial fraud")
            elif t in MISP_TYPES:
                typ, cat = MISP_TYPES[t]
            else:
                continue
            attributs.append({"uuid": str(uuid.uuid4()), "type": typ, "category": cat, "value": s["valeur"], "to_ids": False,
                              "comment": f"Kitsune {s['id']} ({t})" + (f" — cotation {s['cotation']}" if s.get("cotation") else "")
                              + (f" — source : {s['source']}" if s.get("source") else "")})
        evt = {"Event": {"uuid": str(uuid.uuid4()), "info": f"{meta['nom']} — {meta.get('description') or 'enquête OSINT'}",
                         "date": maintenant().strftime("%Y-%m-%d"), "threat_level_id": "4", "analysis": "1",
                         "distribution": "0", "Tag": [{"name": f"tlp:{a.tlp}"}], "Attribute": attributs}}
        f.write_text(json.dumps(evt, ensure_ascii=False, indent=1), encoding="utf-8")
    journal(d, f"Export {a.format} : `{f.relative_to(d)}` ({len(sels)} piste(s))")
    ok(f"Export {a.format} : {f}")
    conseils = {"graphml": "Gephi : Fichier → Ouvrir ; yEd : File → Open.",
                "maltego": "Maltego : Import → Import a 3rd Party Table, puis associez les colonnes aux entités.",
                "misp": f"MISP : Events → Add Event → Populate from → MISP JSON (TLP:{a.tlp.upper()})."}
    info(conseils[a.format])


# --------------------------------------------------------------------------- coffre des clés API
CLES = "_cles"
CLES_CONNUES = {
    "shodan": ("SHODAN_API_KEY", "Shodan"), "censys_id": ("CENSYS_API_ID", "Censys (identifiant)"),
    "censys_secret": ("CENSYS_API_SECRET", "Censys (secret)"), "hunter": ("HUNTER_API_KEY", "Hunter.io"),
    "numverify": ("NUMVERIFY_API_KEY", "Numverify (PhoneInfoga)"), "intelx": ("INTELX_API_KEY", "Intelligence X"),
    "virustotal": ("VT_API_KEY", "VirusTotal"), "securitytrails": ("SECURITYTRAILS_API_KEY", "SecurityTrails"),
    "github": ("GITHUB_TOKEN", "GitHub (jeton)"), "blockchair": ("BLOCKCHAIR_API_KEY", "Blockchair"),
    "ipinfo": ("IPINFO_TOKEN", "ipinfo.io"), "hibp": ("HIBP_API_KEY", "Have I Been Pwned"),
}


def fichier_cles():
    return racine() / CLES / "cles.json"


def cles_verrouille():
    return coffre_verrouille(CLES)


def lire_cles():
    if cles_verrouille():
        return None
    return charger_json(fichier_cles(), {})


def ecrire_cles(data):
    d = racine() / CLES
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    tmp = d / "cles.json.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(fichier_cles())


def env_cles():
    """Variables d'environnement des clés (coffre déverrouillé), transmises aux outils lancés par Kitsune."""
    data = lire_cles() or {}
    return {CLES_CONNUES[k][0] if k in CLES_CONNUES else "KITSUNE_" + re.sub(r"\W", "_", k).upper(): v
            for k, v in data.items() if v}


def configs_cles(dossier):
    """Fichiers de configuration temporaires pour subfinder (-pc) et h8mail (-c) ; supprimés après le scan."""
    data = lire_cles() or {}
    if not data:
        return {}
    tmp = dossier / ".cles-temporaires"
    tmp.mkdir(mode=0o700, exist_ok=True)
    res = {}
    fournisseurs = {"shodan": data.get("shodan"), "virustotal": data.get("virustotal"),
                    "securitytrails": data.get("securitytrails"), "github": data.get("github"),
                    "censys": f"{data['censys_id']}:{data['censys_secret']}" if data.get("censys_id") and data.get("censys_secret") else None,
                    "intelx": f"2.intelx.io:{data['intelx']}" if data.get("intelx") else None}
    fournisseurs = {k: v for k, v in fournisseurs.items() if v}
    if fournisseurs:
        f = tmp / "subfinder.yaml"
        f.write_text("".join(f"{k}:\n  - {json.dumps(v)}\n" for k, v in fournisseurs.items()), encoding="utf-8")
        res["subfinder"] = ["-pc", str(f)]
    h8 = {"hunterio": data.get("hunter"), "intelx_key": data.get("intelx"), "hibp": data.get("hibp")}
    h8 = {k: v for k, v in h8.items() if v}
    if h8:
        f = tmp / "h8mail.ini"
        f.write_text("[h8mail]\n" + "".join(f"{k} = {v}\n" for k, v in h8.items()), encoding="utf-8")
        res["h8mail"] = ["-c", str(f)]
    for f in tmp.iterdir():
        os.chmod(f, 0o600)
    return res


def cmd_cles(a):
    action = a.action or "liste"
    if action == "init":
        if (racine() / CLES).exists() or est_chiffree(CLES):
            erreur("Le coffre des clés existe déjà.")
        if shutil.which("gocryptfs"):
            creer_coffre(CLES, "Coffre des clés API", lire_mdp(a, confirmer=True))
        else:
            avert("gocryptfs absent : clés stockées en clair (fichier lisible par vous seul).")
        ecrire_cles({})
        return ok("Coffre des clés API créé. Ajouter une clé : enquete cles ajouter shodan")
    if action == "deverrouiller":
        monter_coffre(CLES, lire_mdp(a))
        return ok("Coffre des clés déverrouillé : les outils lancés par Kitsune utilisent vos clés.")
    if action == "verrouiller":
        if demonter_coffre(CLES):
            ok("Coffre des clés verrouillé.")
        return
    if not (racine() / CLES).exists() and not est_chiffree(CLES):
        erreur("Aucun coffre de clés : enquete cles init")
    data = lire_cles()
    if data is None:
        erreur("Coffre des clés verrouillé : enquete cles deverrouiller")
    if action == "ajouter":
        nom = (a.nom or "").strip().lower()
        if not re.fullmatch(r"[a-z0-9_.-]{2,40}", nom):
            erreur("Nom de clé invalide (ex. shodan, hunter, censys_id).")
        valeur = a.valeur
        if valeur is None:
            valeur = sys.stdin.readline().strip() if not sys.stdin.isatty() else getpass.getpass(f"Valeur de la clé « {nom} » : ").strip()
        if not valeur:
            erreur("Valeur vide.")
        data[nom] = valeur
        ecrire_cles(data)
        return ok(f"Clé « {nom} » enregistrée" + (f" ({CLES_CONNUES[nom][1]})." if nom in CLES_CONNUES else "."))
    if action == "retirer":
        if data.pop((a.nom or "").lower(), None) is None:
            erreur("Clé inconnue.")
        ecrire_cles(data)
        return ok("Clé retirée.")
    if action == "env":
        for k, v in env_cles().items():
            print(f"export {k}={shlex.quote(v)}")
        return
    if not data:
        info("Aucune clé. Ajouter : enquete cles ajouter NOM   (noms reconnus : " + ", ".join(CLES_CONNUES) + ")")
    for k, v in sorted(data.items()):
        lib = CLES_CONNUES.get(k, ("", "clé personnalisée"))[1]
        print(f"  {coul(k, '1'):<24} {lib:<28} {v[:4]}…{v[-3:] if len(v) > 8 else ''}")
    info("Dans un terminal : eval \"$(enquete cles env)\" rend les clés disponibles aux outils lancés à la main.")


# --------------------------------------------------------------------------- traduction locale (Argos Translate)
LANGUES = {"fr": "français", "en": "anglais", "de": "allemand", "es": "espagnol", "it": "italien", "pt": "portugais",
           "nl": "néerlandais", "pl": "polonais", "ru": "russe", "uk": "ukrainien", "ar": "arabe", "zh": "chinois",
           "ja": "japonais", "ko": "coréen", "tr": "turc", "fa": "persan", "he": "hébreu", "hi": "hindi", "el": "grec",
           "cs": "tchèque", "sv": "suédois", "da": "danois", "fi": "finnois", "hu": "hongrois", "ro": "roumain",
           "bg": "bulgare", "id": "indonésien", "vi": "vietnamien", "th": "thaï", "az": "azerbaïdjanais", "ca": "catalan"}
MOTS_OUTILS = {
    "en": {"the", "and", "of", "to", "is", "in", "that", "for", "with", "you", "this", "are"},
    "fr": {"le", "la", "les", "et", "des", "est", "une", "pour", "dans", "que", "pas", "vous"},
    "es": {"el", "los", "las", "que", "por", "una", "para", "con", "del", "está", "pero", "como"},
    "de": {"der", "die", "und", "das", "ist", "nicht", "mit", "ein", "eine", "auf", "für", "sie"},
    "it": {"il", "che", "della", "per", "una", "sono", "con", "non", "gli", "nel", "anche", "questo"},
    "pt": {"que", "não", "uma", "para", "com", "os", "das", "dos", "está", "mais", "como", "você"},
    "nl": {"de", "het", "een", "van", "en", "niet", "dat", "zijn", "voor", "met", "ook", "maar"},
    "pl": {"nie", "się", "jest", "że", "na", "do", "to", "jak", "ale", "dla", "czy", "jestem"},
    "tr": {"ve", "bir", "bu", "için", "ile", "çok", "ama", "değil", "olarak", "daha", "gibi", "ben"},
}


def detecter_langue(texte):
    echant = texte[:20000]
    comptes = {}
    for ch in echant:
        o = ord(ch)
        for nom, (a_, b_) in {"cyr": (0x400, 0x4FF), "ar": (0x600, 0x6FF), "he": (0x590, 0x5FF), "el": (0x370, 0x3FF),
                              "kana": (0x3040, 0x30FF), "ko": (0xAC00, 0xD7AF), "han": (0x4E00, 0x9FFF),
                              "th": (0xE00, 0xE7F), "hi": (0x900, 0x97F)}.items():
            if a_ <= o <= b_:
                comptes[nom] = comptes.get(nom, 0) + 1
    lettres = sum(1 for c in echant if c.isalpha()) or 1
    if comptes:
        nom, n = max(comptes.items(), key=lambda kv: kv[1])
        if n / lettres > 0.2:
            if nom == "cyr":
                return "uk" if re.search(r"[іїєґ]", echant.lower()) else "ru"
            if nom == "ar":
                return "fa" if re.search(r"[پچژگ]", echant) else "ar"
            if nom in ("kana",) or (nom == "han" and comptes.get("kana")):
                return "ja"
            return {"han": "zh"}.get(nom, nom)
    mots = re.findall(r"[a-zà-ÿ]+", echant.lower())
    scores = {l: sum(1 for m in mots if m in s) for l, s in MOTS_OUTILS.items()}
    meilleur = max(scores.items(), key=lambda kv: kv[1])
    return meilleur[0] if meilleur[1] >= 3 else None


def assurer_modele_traduction(de, vers):
    """Installe (au premier usage, via le VPN) les modèles nécessaires : direct, ou en passant par l'anglais."""
    installes = subprocess.run(["argospm", "list"], capture_output=True, text=True, errors="replace").stdout
    paires = [(de, vers)] if f"translate-{de}_{vers}" in installes else None
    if paires:
        return
    subprocess.run(["argospm", "update"], capture_output=True, timeout=300)
    dispo = subprocess.run(["argospm", "search"], capture_output=True, text=True, errors="replace").stdout
    if f"translate-{de}_{vers}" in dispo:
        voulus = [f"translate-{de}_{vers}"]
    else:
        voulus = [f"translate-{de}_en", f"translate-en_{vers}"] if "en" not in (de, vers) else []
        if not voulus or any(p not in dispo for p in voulus):
            raise RuntimeError(f"aucun modèle {de} → {vers} disponible (argospm search pour la liste)")
    for p in voulus:
        if p not in installes:
            info(f"Téléchargement du modèle de traduction {p} (première utilisation)…")
            r = subprocess.run(["argospm", "install", p], capture_output=True, text=True, errors="replace", timeout=1800)
            if r.returncode != 0:
                raise RuntimeError(r.stderr.strip()[-200:] or f"installation de {p} impossible")


def traduire_texte(texte, de, vers):
    morceaux, courant = [], ""
    for para in re.split(r"\n\s*\n", texte):
        if len(courant) + len(para) > 3000 and courant:
            morceaux.append(courant)
            courant = ""
        courant += para + "\n\n"
    if courant.strip():
        morceaux.append(courant)
    sortie = []
    for m in morceaux:
        r = subprocess.run(["argos-translate", "--from-lang", de, "--to-lang", vers], input=m, capture_output=True,
                           text=True, errors="replace", timeout=900)
        if r.returncode != 0:
            raise RuntimeError(r.stderr.strip()[-300:] or "échec de la traduction")
        sortie.append(r.stdout.strip())
    return "\n\n".join(sortie)


def cmd_traduire(a):
    d, meta = resoudre(a.enquete)
    if not shutil.which("argos-translate"):
        erreur("Argos Translate n'est pas installé (relancez install.sh).")
    if a.texte:
        texte, nom = a.source, "texte"
    else:
        f = Path(a.source).expanduser()
        if not f.is_absolute():
            f = (d / f) if (d / f).is_file() else f
        if not f.is_file():
            erreur(f"Fichier introuvable : {a.source}")
        texte, nom = _texte_de(f), f.stem
        if f.suffix.lower() == ".eml":
            texte = re.split(r"\n\s*\n", texte, 1)[-1]
    texte = texte.strip()
    if not texte:
        erreur("Rien à traduire (texte vide).")
    de = a.de or detecter_langue(texte)
    if not de:
        erreur("Langue d'origine non reconnue : précisez --de (ex. --de ru).")
    if de == a.vers:
        erreur(f"Le texte est déjà en {LANGUES.get(de, de)}.")
    info(f"Traduction {LANGUES.get(de, de)} → {LANGUES.get(a.vers, a.vers)} (locale, rien n'est envoyé en ligne)…")
    try:
        assurer_modele_traduction(de, a.vers)
        resultat = traduire_texte(texte, de, a.vers)
    except RuntimeError as e:
        erreur(f"Traduction impossible : {e}")
    dest = d / "exports" / "traductions"
    dest.mkdir(parents=True, exist_ok=True)
    sortie = dest / f"{horodatage_fichier()}_{slug(nom)[:40] or 'texte'}.{de}-{a.vers}.txt"
    sortie.write_text(f"# Traduction automatique {de} → {a.vers} (Argos Translate, hors ligne) — {horodatage()}\n"
                      f"# Source : {a.source if not a.texte else 'texte saisi'}\n"
                      f"# À VÉRIFIER par un traducteur avant tout usage probant.\n\n{resultat}\n", encoding="utf-8")
    enregistrer_preuve(d, sortie, source=a.source if not a.texte else "texte saisi",
                       note=f"traduction automatique {de}→{a.vers} (à vérifier)")
    journal(d, f"Traduction {de}→{a.vers} : `{sortie.relative_to(d)}`")
    print("\n" + resultat[:3000] + ("\n…" if len(resultat) > 3000 else ""))
    ok(f"Traduction : {sortie}")


# --------------------------------------------------------------------------- réglages d'une enquête existante
def cmd_modifier(a):
    d, meta = resoudre(a.enquete)
    avant = dict(meta)
    if a.nom_affiche:
        meta["nom"] = a.nom_affiche.strip()
    if a.description is not None:
        meta["description"] = a.description.strip()
    if a.pays is not None:
        meta["pays"] = a.pays.strip().upper() or None
    if a.vpn is not None:
        meta["vpn"] = a.vpn.strip() or None
    if a.vpn_isole is not None:
        v_ = a.vpn_isole.strip().lower()
        if v_ and not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,19}", v_):
            erreur("Nom de tunnel isolé invalide (celui donné à : sudo kitsune-netns importer FICHIER.conf NOM).")
        meta["vpn_isole"] = v_ or None
    if a.empreinte:
        meta["empreinte"] = a.empreinte
    if a.sortie:
        meta["sortie"] = "tor" if a.sortie == "tor" else None
        if meta["sortie"] == "tor" and meta.get("vpn_isole"):
            erreur("Sortie Tor et VPN isolé ne se combinent pas : retirez d'abord le VPN isolé (--vpn-isole \"\").")
    if a.flou:
        meta["flou"] = a.flou == "oui"
    if a.langue:
        meta["langue"] = a.langue
    if a.fuseau:
        meta["fuseau"] = a.fuseau
    if a.couleur:
        meta["couleur"], meta["couleur_hex"] = a.couleur, COULEURS[a.couleur]
    if a.persona is not None:
        p_nom = a.persona.strip()
        meta["persona"], meta["persona_id"] = (p_nom or None), None
        if p_nom and not personas_verrouille() and (dossier_personas() / "personas.json").is_file():
            p_ = trouver_persona(charger_personas(), p_nom)
            if p_:
                meta["persona"], meta["persona_id"] = p_["nom"], p_["id"]
                if p_["statut"] == "grillee":
                    avert(f"La persona {p_['nom']} est grillée : l'ouverture de session sera refusée.")
    if meta.get("empreinte") == "persona" and avant.get("empreinte") != "persona" and not (a.langue and a.fuseau):
        avert("Mode « persona » : précisez aussi --langue (ex. fr-FR) et --fuseau (ex. Europe/Paris).")
    def fmt(v):
        return "oui" if v is True else ("—" if v in (None, False, "") else str(v))
    changes = [f"{k} : {fmt(avant.get(k))} → {fmt(meta.get(k))}"
               for k in ("nom", "description", "pays", "vpn", "vpn_isole", "sortie", "flou", "empreinte", "langue", "fuseau", "couleur", "persona")
               if fmt(avant.get(k)) != fmt(meta.get(k))]
    if not changes:
        return info("Aucun changement.")
    sauver_meta(d, meta)
    if est_chiffree(meta["slug"]):
        f = dossier_coffres() / f"{meta['slug']}.json"
        idx = charger_json(f, {})
        idx.update({"nom": meta["nom"], "couleur": meta["couleur"]})
        f.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
    journal(d, "Réglages modifiés : " + " ; ".join(changes))
    ok("Réglages modifiés : " + " ; ".join(changes))
    if (active() or {}).get("slug") == meta["slug"]:
        avert("Session ouverte : les changements s'appliqueront à la prochaine ouverture.")


# --------------------------------------------------------------------------- temps passé
def noter_temps(d, act):
    """Enregistre la durée de la session qui se termine (temps.csv de l'enquête)."""
    debut = float((act or {}).get("debut_epoch") or 0)
    if not debut or not d.is_dir():
        return
    fin = time.time()
    lignes = lire_csv(d / "temps.csv")
    lignes.append({"debut": dt.datetime.fromtimestamp(debut, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                   "fin": dt.datetime.fromtimestamp(fin, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                   "minutes": str(max(1, round((fin - debut) / 60)))})
    ecrire_csv(d / "temps.csv", ["debut", "fin", "minutes"], lignes)


def temps_passe(d):
    lignes = lire_csv(d / "temps.csv")
    return sum(int(l.get("minutes") or 0) for l in lignes), len(lignes)


def duree_lisible(minutes):
    h_, m = divmod(int(minutes), 60)
    return f"{h_} h {m:02d}" if h_ else f"{m} min"


# --------------------------------------------------------------------------- contrôle qualité avant rapport
def controle_qualite(d):
    res = []

    def note(niveau, message, conseil=""):
        res.append({"niveau": niveau, "message": message, "conseil": conseil})

    notes = (d / "notes" / "notes.md").read_text(encoding="utf-8") if (d / "notes" / "notes.md").is_file() else ""
    if re.search(r"^- Demandeur / finalité :\s*$", notes, re.M):
        note("alerte", "Le cadre n'est pas rempli (demandeur, finalité, périmètre).", "Onglet Notes, section « Cadre ».")
    lignes, problemes = verifier_registre(d)
    if problemes:
        note("alerte", f"Registre des preuves : {len(problemes)} anomalie(s).", "enquete verifier")
    sans_source = [i for i, l in enumerate(lignes, 1) if not l["source"].strip()]
    if sans_source:
        note("alerte", f"{len(sans_source)} preuve(s) sans source (n° {', '.join(map(str, sans_source[:8]))}{'…' if len(sans_source) > 8 else ''}).",
             "Une preuve sans source ne vaut presque rien : notez d'où elle vient.")
    dl = telechargements_non_enregistres(d)
    if dl:
        note("alerte", f"{len(dl)} téléchargement(s) pas encore versé(s) aux preuves.", "Onglet Preuves.")
    sels = [s for s in selecteurs(d) if s["statut"] != "ecarte"]
    non_cotees = [s["id"] for s in sels if not s.get("cotation")]
    if non_cotees:
        note("conseil", f"{len(non_cotees)} piste(s) non cotée(s) : {', '.join(non_cotees[:10])}{'…' if len(non_cotees) > 10 else ''}.",
             "Colonne « Cotation » de l'onglet Pistes (ex. B2).")
    restantes = [s["id"] for s in sels if s["statut"] in ("a_explorer", "en_cours")]
    if restantes:
        note("conseil", f"{len(restantes)} piste(s) encore à explorer ou en cours.", "Explorez-les, ou marquez-les « écartée » en notant pourquoi.")
    cot_p = cotations_preuves(d)
    if lignes and len(cot_p) < len(lignes) and (cot_p or any(s.get("cotation") for s in sels)):
        note("conseil", f"{len(lignes) - len(cot_p)} preuve(s) non cotée(s).", "Colonne « Cotation » du registre (onglet Preuves).")
    chrono_sans = [x for x in lire_csv(d / "chronologie.csv") if not x.get("source", "").strip()]
    if chrono_sans:
        note("conseil", f"{len(chrono_sans)} événement(s) de chronologie sans source.", "enquete chrono … -s SOURCE")
    horos = liste_horodatages(d)
    if not horos and lignes:
        note("conseil", "Le registre des preuves n'a jamais été horodaté.", "Bouton « Horodatage certifié » (onglet Preuves).")
    elif horos:
        dernier = max((h_ for h_ in horos if "registre" in h_["fichier"]), key=lambda h_: h_["fichier"], default=None)
        if dernier:
            copie = d / dernier["fichier"]
            n_copie = max(0, len(copie.read_text(encoding="utf-8").splitlines()) - 1) if copie.is_file() else 0
            recentes = len(lignes) - n_copie - sum(1 for l in lignes[n_copie:] if l["fichier"].endswith(".tsr"))
            if recentes > 0:
                note("conseil", f"{recentes} preuve(s) versée(s) depuis le dernier horodatage.", "Horodatez à nouveau avant de livrer.")
    if not cle_signature():
        note("conseil", "Aucune clé de signature : le rapport ne pourra pas être signé.", "enquete signature init")
    score = max(0, 100 - 20 * sum(1 for x in res if x["niveau"] == "alerte") - 5 * sum(1 for x in res if x["niveau"] == "conseil"))
    return {"score": score, "points": res}


def cmd_controle(a):
    d, meta = resoudre(a.enquete)
    c = controle_qualite(d)
    print(coul(f"Contrôle qualité de « {meta['nom']} » : {c['score']}/100", "1"))
    if not c["points"]:
        ok("Rien à signaler : le dossier est prêt.")
    for x in c["points"]:
        (avert if x["niveau"] == "alerte" else info)(x["message"] + (f"  → {x['conseil']}" if x["conseil"] else ""))
