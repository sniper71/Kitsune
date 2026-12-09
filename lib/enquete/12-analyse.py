# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — géolocalisation, IA locale, style des rapports, recherche universelle, tâches, profil horaire, variantes, photos
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- aide à la géolocalisation
import math


def position_soleil(lat, lon, quand_utc):
    """Azimut (depuis le nord, sens horaire) et élévation du soleil, en degrés (précision ~0,5°, hors ligne)."""
    n = quand_utc.timestamp() / 86400 + 2440587.5 - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * n)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    gmst = (18.697374558 + 24.06570982441908 * n) % 24
    ha = math.radians((gmst * 15 + lon) % 360) - ra
    la = math.radians(lat)
    elev = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    az = math.atan2(-math.sin(ha), math.tan(dec) * math.cos(la) - math.sin(la) * math.cos(ha))
    e = math.degrees(elev)
    e += 1.02 / math.tan(math.radians(e + 10.3 / (e + 5.11))) / 60 if e > -1 else 0   # réfraction atmosphérique
    return math.degrees(az) % 360, e


def table_soleil(lat, lon, jour, fuseau, pas_min=30, heure=None):
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(fuseau)
    instants = ([dt.datetime.combine(jour, heure, tzinfo=tz)] if heure else
                [dt.datetime.combine(jour, dt.time(0, 0), tzinfo=tz) + dt.timedelta(minutes=m) for m in range(0, 1440, pas_min)])
    res = []
    for t_ in instants:
        az, el = position_soleil(lat, lon, t_.astimezone(dt.timezone.utc))
        if el <= 0 and not heure:
            continue
        res.append({"heure": t_.strftime("%H:%M"), "azimut": round(az, 1), "elevation": round(el, 1),
                    "ombre_dir": round((az + 180) % 360, 1), "ombre_1m": round(1 / math.tan(math.radians(el)), 2) if el > 0.5 else None})
    return res


POINTS_CARDINAUX = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO"]


def cardinal(deg):
    return POINTS_CARDINAUX[int((deg % 360) / 22.5 + 0.5) % 16]


def cmd_soleil(a):
    try:
        jour = dt.date.fromisoformat(a.date)
        heure = dt.time.fromisoformat(a.heure) if a.heure else None
        lignes = table_soleil(a.lat, a.lon, jour, a.fuseau, heure=heure)
    except (ValueError, KeyError) as e:
        erreur(f"Paramètres invalides : {e}")
    print(coul(f"Soleil à {a.lat}, {a.lon} le {jour} ({a.fuseau})", "1"))
    print(f"  {'heure':<7}{'azimut soleil':<16}{'élévation':<12}{'ombre vers':<16}{'ombre pour 1 m'}")
    for l in lignes:
        if a.ombre is not None and abs(((l["ombre_dir"] - a.ombre + 180) % 360) - 180) > 8:
            continue
        print(f"  {l['heure']:<7}{l['azimut']:>6}° {cardinal(l['azimut']):<8}{l['elevation']:>6}°     "
              f"{l['ombre_dir']:>6}° {cardinal(l['ombre_dir']):<8}{(str(l['ombre_1m']) + ' m') if l['ombre_1m'] else '—'}")
    if a.ombre is not None:
        info(f"Heures où les ombres pointent vers {a.ombre}° ({cardinal(a.ombre)}) à ±8°. Mesurez la direction de l'ombre sur une vue satellite orientée nord.")
    info("Méthode : comparez la direction et la longueur des ombres de la photo (objet de hauteur connue) à cette table. Précision ~0,5°.")


OVERPASS_MODELES = {
    "eglise-pont": ("Église à moins de 200 m d'un pont",
                    'nwr["amenity"="place_of_worship"]({{bbox}})->.a;\nway["bridge"="yes"](around.a:200)->.b;\nnwr.a(around.b:200);\nout center;'),
    "station-rondpoint": ("Station-service à moins de 100 m d'un rond-point",
                          'way["junction"="roundabout"]({{bbox}})->.r;\nnwr["amenity"="fuel"](around.r:100);\nout center;'),
    "pharmacie-ecole": ("Pharmacie à moins de 100 m d'une école",
                        'nwr["amenity"="school"]({{bbox}})->.e;\nnwr["amenity"="pharmacy"](around.e:100);\nout center;'),
    "eolienne-rail": ("Éolienne à moins de 500 m d'une voie ferrée",
                      'way["railway"="rail"]({{bbox}})->.v;\nnode["generator:source"="wind"](around.v:500);\nout;'),
    "chateau-eau-stade": ("Château d'eau à moins de 300 m d'un stade",
                          'nwr["leisure"="stadium"]({{bbox}})->.s;\nnwr["man_made"="water_tower"](around.s:300);\nout center;'),
    "enseigne": ("Commerce dont le nom contient un texte (enseigne lue sur la photo)",
                 'nwr["name"~"{texte}",i]["shop"]({{bbox}});\nnwr["name"~"{texte}",i]["amenity"]({{bbox}});\nout center;'),
    "arret-bus": ("Arrêt de bus portant un nom (panneau lu sur la photo)",
                  'node["highway"="bus_stop"]["name"~"{texte}",i]({{bbox}});\nout;'),
}


def lien_overpass(cle, texte="", centre=None):
    requete = OVERPASS_MODELES[cle][1].replace("{texte}", re.sub(r'["\\\\]', "", texte or "")) 
    url = "https://overpass-turbo.eu/?Q=" + urllib.parse.quote(requete) + "&R"
    if centre:
        url += f"&C={centre[0]};{centre[1]};14"
    return url


def cmd_overpass(a):
    if not a.modele:
        print(coul("Modèles de requêtes Overpass (combinaisons d'éléments visibles sur une photo)", "1"))
        for k, (lib, _q) in OVERPASS_MODELES.items():
            print(f"  {k:<20} {lib}")
        info("Lien : enquete overpass MODELE [--texte X] [--centre LAT,LON] — à ouvrir dans le navigateur de l'ENQUÊTE.")
        return
    if a.modele not in OVERPASS_MODELES:
        erreur(f"Modèle inconnu : {', '.join(OVERPASS_MODELES)}")
    centre = tuple(x.strip() for x in a.centre.split(",")) if a.centre else None
    print(lien_overpass(a.modele, a.texte, centre))
    info("Ouvrez ce lien dans le navigateur de l'enquête, placez la carte sur la zone suspectée : la requête cherche dans la vue affichée.")


# --------------------------------------------------------------------------- recherche inversée d'image
MOTEURS_IMAGE = [("Google Lens", "https://lens.google.com/"), ("Yandex Images", "https://yandex.com/images/"),
                 ("Bing Visual Search", "https://www.bing.com/visualsearch"), ("TinEye", "https://tineye.com/")]


def preparer_recherche_image(d, fichier):
    src = Path(fichier)
    if not src.is_absolute():
        src = d / src
    if not src.is_file() or src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"):
        raise RuntimeError("image introuvable (jpg, png, webp, gif)")
    dest = d / "navigateur" / "Downloads" / "recherche-inversee"
    dest.mkdir(parents=True, exist_ok=True)
    cible = dest / src.name
    if not cible.exists():
        shutil.copy2(src, cible)
    journal(d, f"Recherche inversée préparée pour `{src.name}` (Google Lens, Yandex, Bing, TinEye).")
    return cible


def cmd_recherche_image(a):
    d, _ = resoudre(a.enquete)
    try:
        cible = preparer_recherche_image(d, a.fichier)
    except RuntimeError as e:
        erreur(str(e))
    ok(f"Image prête dans le navigateur de l'enquête : Téléchargements/recherche-inversee/{cible.name}")
    print("  Dans le navigateur de l'ENQUÊTE, ouvrez chaque moteur et déposez l'image (icône appareil photo) :")
    for nom, url in MOTEURS_IMAGE:
        print(f"    {nom:<20} {url}")
    info("Comparez : Yandex excelle sur les visages et les lieux, TinEye donne la première apparition, Lens les objets et les textes.")


# --------------------------------------------------------------------------- résumé par IA locale (Ollama)
OLLAMA = "http://127.0.0.1:11434"
CONSIGNE_IA = (
    "Tu es un analyste OSINT rigoureux. Réponds en français. N'invente RIEN : n'utilise que le texte fourni, "
    "et écris « non précisé » quand une information manque. Distingue les faits des suppositions.\n"
    "Produis :\n1. Un résumé en 5 à 10 lignes.\n2. Les entités citées, par catégories : personnes, pseudonymes et comptes, "
    "e-mails, téléphones, organisations, lieux, dates, sites web.\n3. Les éléments qui mériteraient une vérification.\n")


def ia_disponible():
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(OLLAMA + "/api/tags", timeout=3) as r:
            return [m["name"] for m in json.loads(r.read()).get("models", [])]
    except (OSError, ValueError):
        return None


def generer_ia(consigne, texte, modele):
    corps = json.dumps({"model": modele, "prompt": f"{consigne}\n--- TEXTE ---\n{texte}\n--- FIN ---", "stream": False,
                        "options": {"temperature": 0.2, "num_ctx": 8192}}).encode()
    req = urllib.request.Request(OLLAMA + "/api/generate", data=corps, headers={"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=1800) as r:
        return json.loads(r.read()).get("response", "").strip()


def cmd_resumer(a):
    d, meta = resoudre(a.enquete)
    modeles = ia_disponible()
    if modeles is None:
        erreur("IA locale indisponible : installez-la avec « sudo bash install.sh --avec-ia » (Ollama, ~2 Go).")
    modele = a.modele or CFG.get("modele_ia", "qwen2.5:3b")
    if modele not in modeles and f"{modele}:latest" not in modeles:
        erreur(f"Modèle « {modele} » absent. Installés : {', '.join(modeles) or 'aucun'} (sudo ollama pull {modele}).")
    if a.source:
        f = Path(a.source).expanduser()
        if not f.is_absolute() and (d / f).is_file():
            f = d / f
        if not f.is_file():
            erreur(f"Fichier introuvable : {a.source}")
        texte, nom, consigne = _texte_de(f), f.stem, CONSIGNE_IA
    else:
        sels = selecteurs(d)
        notes = (d / "notes" / "notes.md").read_text(encoding="utf-8") if (d / "notes" / "notes.md").is_file() else ""
        chrono = lire_csv(d / "chronologie.csv")
        texte = (f"ENQUÊTE : {meta['nom']} — {meta.get('description') or ''}\n\nNOTES :\n{notes}\n\nPISTES :\n"
                 + "\n".join(f"- {s['id']} {s['type']} {s['valeur']} (statut {s['statut']}, cotation {s.get('cotation') or '—'}, "
                             f"source {s['source'] or '—'}, liée à {s['lie_a'] or '—'})" for s in sels)
                 + "\n\nCHRONOLOGIE :\n" + "\n".join(f"- {c['date']} : {c['evenement']}" for c in chrono))
        nom = "synthese-enquete"
        consigne = ("Tu es un analyste OSINT rigoureux. Réponds en français. À partir UNIQUEMENT des éléments fournis, rédige un "
                    "brouillon de synthèse d'enquête : ce qui est établi (avec les identifiants de pistes S00X), ce qui reste hypothétique, "
                    "les contradictions, et les prochaines pistes à explorer. N'invente rien.\n")
    texte = texte.strip()[:24000]
    if not texte:
        erreur("Rien à résumer.")
    info(f"Résumé par l'IA locale ({modele}) : rien ne quitte la machine. Patience, sur processeur cela prend une à quelques minutes…")
    try:
        resultat = generer_ia(consigne, texte, modele)
    except (OSError, ValueError) as e:
        erreur(f"IA locale : {e}")
    dest = d / "exports" / "resumes"
    dest.mkdir(parents=True, exist_ok=True)
    sortie = dest / f"{horodatage_fichier()}_{slug(nom)[:40] or 'texte'}.md"
    sortie.write_text(f"> **Brouillon produit par une IA locale ({modele}) le {horodatage()}.** À vérifier point par point : "
                      f"une IA peut se tromper ou omettre. Ce n'est pas une preuve.\n> Source : {a.source or 'enquête entière'}\n\n{resultat}\n",
                      encoding="utf-8")
    journal(d, f"Résumé par IA locale ({modele}) : `{sortie.relative_to(d)}`")
    print("\n" + resultat + "\n")
    ok(f"Brouillon : {sortie}")


# --------------------------------------------------------------------------- rapports à votre image
FICHIER_CONFIG_UTIL = Path.home() / ".config/kitsune/config.json"


def style_rapport():
    s = dict(CFG.get("rapport") or {})
    logo = Path(os.path.expanduser(s.get("logo") or ""))
    s["logo_data"] = ""
    if s.get("logo") and logo.is_file() and logo.stat().st_size < 3_000_000:
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".webp": "image/webp"}.get(logo.suffix.lower())
        if mime:
            s["logo_data"] = f"data:{mime};base64," + base64.b64encode(logo.read_bytes()).decode()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s.get("couleur") or ""):
        s["couleur"] = "#c8102e"
    return s


def enregistrer_style(organisation=None, mentions=None, couleur=None, logo=None, reinitialiser=False):
    cfg = charger_json(FICHIER_CONFIG_UTIL, {})
    r = {} if reinitialiser else dict(cfg.get("rapport") or {})
    if organisation is not None:
        r["organisation"] = organisation.strip()[:120]
    if mentions is not None:
        r["mentions"] = mentions.strip()[:300]
    if couleur is not None:
        if couleur and not re.fullmatch(r"#[0-9a-fA-F]{6}", couleur):
            raise ValueError("couleur attendue au format #RRGGBB")
        r["couleur"] = couleur
    if logo:
        src = Path(logo).expanduser()
        if not src.is_file() or src.suffix.lower() not in (".png", ".jpg", ".jpeg", ".svg", ".webp"):
            raise ValueError("logo : fichier png, jpg, svg ou webp")
        dest = FICHIER_CONFIG_UTIL.parent / f"logo-rapport{src.suffix.lower()}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        for ancien in dest.parent.glob("logo-rapport.*"):
            ancien.unlink()
        shutil.copy2(src, dest)
        r["logo"] = str(dest)
    cfg["rapport"] = r
    FICHIER_CONFIG_UTIL.parent.mkdir(parents=True, exist_ok=True)
    FICHIER_CONFIG_UTIL.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CFG["rapport"] = r
    return r


def cmd_style_rapport(a):
    try:
        r = enregistrer_style(a.organisation, a.mentions, a.couleur, a.logo, a.reinitialiser)
    except ValueError as e:
        erreur(str(e))
    ok("Style des rapports : " + (", ".join(f"{k} = {v}" for k, v in r.items()) or "par défaut (Kitsune)"))


# --------------------------------------------------------------------------- recherche universelle
TLD_COURANTS = {"com", "net", "org", "info", "biz", "edu", "gov", "mil", "int", "xyz", "app", "dev", "io", "tech", "online", "site",
                "store", "shop", "cloud", "live", "blog", "news", "agency", "email", "pro", "name", "mobi", "top", "club", "art",
                "media", "group", "company", "solutions", "services", "network", "digital", "world", "today", "space", "website",
                "link", "click", "icu", "vip", "work", "life", "page", "one", "global", "studio", "design", "academy", "paris", "bzh",
                "alsace", "corsica", "eus", "cat", "museum", "travel", "aero", "coop", "jobs", "tel", "asia", "onion", "example", "test"}
RE_DOMAINE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$", re.I)


def detecter_type(valeur):
    """Devine le type d'une valeur collée : (type, valeur normalisée, explication)."""
    v = (valeur or "").strip().strip("<>\"'")
    if not v:
        return None, v, "valeur vide"
    if re.fullmatch(r"https?://\S+", v, re.I):
        return "url", v, "adresse web"
    if RE_EMAIL.fullmatch(v):
        return "email", v, "adresse e-mail"
    try:
        ipaddress.ip_address(v)
        return "ip", v, "adresse IP"
    except ValueError:
        pass
    if adresses_crypto(v) == [v]:
        return "crypto", v, "adresse de cryptomonnaie (somme de contrôle valide)"
    chiffres = re.sub(r"\D", "", v)
    if re.fullmatch(r"\d{3}[ .]?\d{3}[ .]?\d{3}(?:[ .]?\d{5})?", v) and not v.startswith("0") and siren_valide(chiffres):
        return "organisation", f"SIREN {chiffres[:9]}", "numéro SIREN/SIRET (clé valide) : fiche avec enquete entreprise"
    if iban_valide(v):
        return "autre", "IBAN " + re.sub(r"\s", "", v).upper(), "IBAN (clé valide)"
    if re.fullmatch(r"\+?[\d .()-]{8,22}", v) and 9 <= len(chiffres) <= 15:
        return "telephone", v, "numéro de téléphone"
    if RE_DOMAINE.fullmatch(v.removeprefix("www.")) and (len(v.rsplit(".", 1)[-1]) == 2 or v.rsplit(".", 1)[-1].lower() in TLD_COURANTS):
        return "domaine", v.lower().removeprefix("www."), "nom de domaine"
    if re.fullmatch(r"@?[A-Za-z0-9_.-]{2,40}", v):
        return "pseudo", v.lstrip("@"), "pseudonyme"
    if re.fullmatch(r"[A-Za-zÀ-ÿ'’ -]{3,80}", v) and " " in v.strip():
        return "personne", v, "nom de personne"
    return "autre", v, "type non reconnu"


def cmd_analyser(a):
    type_, valeur, expl = detecter_type(a.valeur)
    if a.type:
        type_ = a.type
    info(f"« {valeur} » : {expl} → type {type_}")
    d, meta = resoudre(a.enquete)
    sel, nouveau = ajouter_selecteur(d, type_ if type_ in SEL_TYPES else "autre", valeur, source=a.source or "recherche universelle")
    if not nouveau:
        info(f"Déjà présente dans « {meta['nom']} » : {sel['id']}")
    if a.sans_scan:
        return
    if type_ in SCANS and type_ not in SCAN_FICHIER:
        cmd_scan(argparse.Namespace(enquete=meta["slug"], type=type_, valeur=valeur, source=None, sans_vpn=False,
                                    forcer=False, delai=a.delai))
    elif type_ == "url":
        info(f"Pour une page web : enquete capture {valeur} --ecran   (ou onglet Preuves → Capturer une page)")
    else:
        info(f"Pas d'outil automatique pour le type « {type_} » : suivez « enquete guide {type_} ».")


# --------------------------------------------------------------------------- tâches à faire
TACHES_CHAMPS = ["id", "texte", "echeance", "fait", "cree_le"]


def taches(d):
    return lire_csv(d / "taches.csv")


def cmd_tache(a):
    d, meta = resoudre(a.enquete)
    lignes = taches(d)
    if a.action == "ajouter":
        if not a.texte:
            erreur("Usage : enquete tache ajouter \"texte\" [--pour AAAA-MM-JJ]")
        if a.pour:
            try:
                dt.date.fromisoformat(a.pour)
            except ValueError:
                erreur("Échéance : AAAA-MM-JJ")
        nid = f"T{max([int(l['id'][1:]) for l in lignes if l['id'][1:].isdigit()] or [0]) + 1:03d}"
        lignes.append({"id": nid, "texte": a.texte.strip(), "echeance": a.pour or "", "fait": "", "cree_le": horodatage()})
        ecrire_csv(d / "taches.csv", TACHES_CHAMPS, lignes)
        journal(d, f"Tâche {nid} : {a.texte.strip()}" + (f" (pour le {a.pour})" if a.pour else ""))
        return ok(f"{nid} ajoutée.")
    if a.action in ("fait", "refaire", "retirer"):
        x = next((l for l in lignes if l["id"] == (a.texte or "").upper()), None)
        if not x:
            erreur("Tâche inconnue (ex. T001).")
        if a.action == "retirer":
            lignes.remove(x)
        else:
            x["fait"] = horodatage() if a.action == "fait" else ""
        ecrire_csv(d / "taches.csv", TACHES_CHAMPS, lignes)
        if a.action == "fait":
            journal(d, f"Tâche {x['id']} terminée : {x['texte']}")
        return ok(f"{x['id']} : {'terminée' if a.action == 'fait' else 'à faire' if a.action == 'refaire' else 'retirée'}.")
    aujourd = maintenant().date().isoformat()
    for l in lignes:
        retard = l["echeance"] and not l["fait"] and l["echeance"] < aujourd
        print(f"  {'✓' if l['fait'] else '·'} {l['id']} {l['texte']}" + (f"  — pour le {l['echeance']}" if l["echeance"] else "")
              + (coul("  EN RETARD", "1;31") if retard else ""))
    if not lignes:
        info("Aucune tâche. Ajouter : enquete tache ajouter \"Vérifier le registre\" --pour 2026-12-10")


def taches_proches(jours=7):
    """Tâches non faites, en retard ou dues dans les prochains jours, toutes enquêtes lisibles confondues."""
    limite = (maintenant().date() + dt.timedelta(days=jours)).isoformat()
    aujourd = maintenant().date().isoformat()
    res = []
    for f in racine().glob("*/taches.csv"):
        for l in lire_csv(f):
            if not l["fait"] and l["echeance"] and l["echeance"] <= limite:
                res.append({**l, "enquete": f.parent.name, "retard": l["echeance"] < aujourd})
    return sorted(res, key=lambda x: x["echeance"])


# --------------------------------------------------------------------------- profil horaire
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def profil_horaire(d):
    heures, jours, n = [0] * 24, [0] * 7, 0
    for c in lire_csv(d / "chronologie.csv"):
        m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}):(\d{2})", c.get("date", ""))
        if not m:
            continue
        try:
            jours[dt.date.fromisoformat(m.group(1)).weekday()] += 1
        except ValueError:
            continue
        heures[int(m.group(2)) % 24] += 1
        n += 1
    return {"heures": heures, "jours": jours, "n": n, "fuseau": fuseau_probable(heures)}


def cmd_profil_horaire(a):
    d, _ = resoudre(a.enquete)
    p = profil_horaire(d)
    if p["n"] < 3:
        erreur("Pas assez d'événements datés avec une heure (enquete chrono \"2024-05-26 09:12\" \"Publication…\").")
    m = max(p["heures"]) or 1
    print(coul(f"Heures d'activité ({p['n']} événements, heures telles que saisies dans la chronologie)", "1"))
    for h_, c in enumerate(p["heures"]):
        print(f"  {h_:02d} h {'█' * round(c / m * 30)} {c or ''}")
    print("  " + " · ".join(f"{j[:3]} {c}" for j, c in zip(JOURS, p["jours"])))
    calme = min(range(24), key=lambda h_: sum(p["heures"][(h_ + k) % 24] for k in range(6)))
    info(f"Période la plus calme sur 6 h : {calme:02d} h – {(calme + 6) % 24:02d} h (probablement la nuit de la cible : "
         "comparez avec le fuseau horaire supposé). Notez toujours dans quel fuseau vous saisissez les heures.")
    info("Fuseau probable : " + p["fuseau"]["texte"] + ". Un indice de plus, jamais une conclusion (travail de nuit, voyages, publications programmées).")


# --------------------------------------------------------------------------- variantes de pseudos
RE_JETON = re.compile(r"(?<![\w@.])[A-Za-z][A-Za-z0-9_.-]{3,29}(?![\w@])")


def _levenshtein(a_, b_):
    if abs(len(a_) - len(b_)) > 2:
        return 9
    prec = list(range(len(b_) + 1))
    for i, ca in enumerate(a_, 1):
        cour = [i]
        for j, cb in enumerate(b_, 1):
            cour.append(min(prec[j] + 1, cour[j - 1] + 1, prec[j - 1] + (ca != cb)))
        prec = cour
    return prec[-1]


def variantes_pseudos(d):
    sels = selecteurs(d)
    connus = {s["valeur"].lstrip("@"): s["id"] for s in sels if s["type"] == "pseudo" and s["statut"] != "ecarte"}
    deja = {s["valeur"].lower().lstrip("@") for s in sels}
    if not connus:
        return []
    base = lambda x: re.sub(r"[\d_.-]", "", x.lower())  # noqa: E731
    jetons = {}
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if not f.is_file() or rel.parts[0] == "navigateur" or f.suffix.lower() not in TEXTE_EXT or f.stat().st_size > 5_000_000:
            continue
        for t in set(RE_JETON.findall(_texte_de(f))):
            t = t.strip(".-_")
            if len(t) >= 4 and t.lower() not in deja:
                jetons.setdefault(t, set()).add(rel.as_posix())
        if len(jetons) > 50000:
            break
    res = []
    for t, fichiers in jetons.items():
        tl = t.lower()
        for p_, sid in connus.items():
            pl = p_.lower()
            meme_base = len(base(pl)) >= 4 and base(tl) == base(pl)
            if meme_base or (len(pl) >= 6 and _levenshtein(tl, pl) <= 2):
                res.append({"variante": t, "de": p_, "piste": sid, "raison": "même racine" if meme_base else "orthographe proche",
                            "fichiers": sorted(fichiers)[:5], "occurrences": len(fichiers)})
                break
    return sorted(res, key=lambda x: (-x["occurrences"], x["variante"].lower()))[:200]


def cmd_variantes(a):
    d, _ = resoudre(a.enquete)
    res = variantes_pseudos(d)
    if not res:
        return ok("Aucune variante des pseudos suivis dans les fichiers de l'enquête.")
    for x in res:
        print(f"  {coul(x['variante'], '1'):<32} proche de {x['de']} ({x['piste']}, {x['raison']}) — {x['occurrences']} fichier(s) : {', '.join(x['fichiers'][:2])}")
    info("Ajouter : enquete ajouter pseudo VARIANTE --lien S00X  (vérifiez d'abord : une variante peut appartenir à quelqu'un d'autre)")


# --------------------------------------------------------------------------- photos similaires (empreinte perceptuelle)
EXT_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}


def empreinte_image(f):
    from PIL import Image
    with Image.open(f) as im:
        if min(im.size) < 48:
            return None
        g = im.convert("L").resize((9, 8))
        px = list(g.tobytes())
    bits = 0
    for r_ in range(8):
        for c_ in range(8):
            bits = (bits << 1) | (px[r_ * 9 + c_] > px[r_ * 9 + c_ + 1])
    return bits


def empreintes_images(d):
    cache_f = d / ".empreintes-images.json"
    cache = charger_json(cache_f, {})
    res, change = [], False
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if not f.is_file() or f.suffix.lower() not in EXT_IMAGES or rel.parts[:2] == ("captures", "auto") \
                or (rel.parts[0] == "navigateur" and "Downloads" not in rel.parts):
            continue
        cle = f"{rel.as_posix()}|{f.stat().st_size}|{int(f.stat().st_mtime)}"
        if cle not in cache:
            try:
                h_ = empreinte_image(f)
            except Exception:  # noqa: BLE001 — fichier illisible ou PIL absente
                h_ = None
            cache[cle], change = h_, True
        if cache[cle] is not None:
            res.append((d.name, rel.as_posix(), cache[cle]))
    if change:
        cache_f.write_text(json.dumps(cache), encoding="utf-8")
    return res


def photos_similaires(dossiers, seuil=10):
    try:
        import PIL  # noqa: F401
    except ImportError:
        raise RuntimeError("bibliothèque Pillow absente (sudo apt install python3-pil)")
    imgs = [x for d in dossiers for x in empreintes_images(d)]
    paires = []
    for i in range(len(imgs)):
        for j in range(i + 1, len(imgs)):
            dist = bin(imgs[i][2] ^ imgs[j][2]).count("1")
            if dist == 0 and imgs[i][0] == imgs[j][0] and sha256_fichier(racine() / imgs[i][0] / imgs[i][1]) == \
                    sha256_fichier(racine() / imgs[j][0] / imgs[j][1]):
                continue   # simple copie du même fichier dans la même enquête : rien à apprendre
            if dist <= seuil:
                paires.append({"a": {"enquete": imgs[i][0], "fichier": imgs[i][1]}, "b": {"enquete": imgs[j][0], "fichier": imgs[j][1]},
                               "distance": dist, "identiques": dist == 0})
    return sorted(paires, key=lambda x: x["distance"])[:300], len(imgs)


def cmd_similaires(a):
    dossiers = sorted(f.parent for f in racine().glob("*/enquete.json")) if a.toutes else [resoudre(a.enquete)[0]]
    try:
        paires, n = photos_similaires(dossiers, a.seuil)
    except RuntimeError as e:
        erreur(str(e))
    print(coul(f"Photos similaires : {n} image(s) comparée(s)", "1"))
    for p in paires:
        print(f"  {'identiques' if p['identiques'] else 'distance ' + str(p['distance']):<12} {p['a']['enquete']}/{p['a']['fichier']}  ↔  {p['b']['enquete']}/{p['b']['fichier']}")
    if not paires:
        ok("Aucune paire d'images semblables.")
    info("Distance 0 = même image ; 1 à 10 = très ressemblante (recadrée, recompressée, légèrement retouchée). Vérifiez toujours à l'œil.")
