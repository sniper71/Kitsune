# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — 2.0 : capture défilante, images clés d'une vidéo, fusion du travail d'un collègue, audit de sa propre
# exposition, export Trace Labs, fiche imprimable d'une persona
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- capture défilante (assemblage)
HAUTEUR_MAX_IMAGE = 30000   # au-delà, l'image longue est découpée en plusieurs parties


def assembler_defilement(vues, base):
    """Assemble les vues successives d'une page défilée (extension, Alt+Maj+D) en une ou plusieurs images longues.
    vues : [{"image": data-URL PNG, "y": défilement en pixels CSS, "ratio": devicePixelRatio}]. Renvoie les fichiers écrits."""
    from PIL import Image
    import io
    images = []
    for v in vues:
        donnees = str(v.get("image") or "")
        if not donnees.startswith("data:image/png;base64,"):
            continue
        try:
            im = Image.open(io.BytesIO(base64.b64decode(donnees.split(",", 1)[1]))).convert("RGB")
        except (ValueError, OSError):
            continue
        images.append((float(v.get("y") or 0) * float(v.get("ratio") or 1), im))
    if not images:
        return []
    images.sort(key=lambda x: x[0])
    y0 = images[0][0]
    largeur = max(im.width for _y, im in images)
    hauteur = int(max(y - y0 + im.height for y, im in images))
    fichiers = []
    debut, partie = 0, 1
    while debut < hauteur:
        h_ = min(HAUTEUR_MAX_IMAGE, hauteur - debut)
        toile = Image.new("RGB", (largeur, h_), "white")
        for y, im in images:     # les vues suivantes recouvrent la partie commune (en-têtes fixes compris)
            pos = int(y - y0) - debut
            if pos < h_ and pos + im.height > 0:
                toile.paste(im, (0, pos))
        f = base.with_name(base.name + (f"_defilement-{partie}" if hauteur > HAUTEUR_MAX_IMAGE else "_defilement") + ".png")
        toile.save(f, optimize=True)
        fichiers.append(f)
        debut += h_
        partie += 1
    return fichiers


# --------------------------------------------------------------------------- images clés d'une vidéo
def _duree_video(f):
    s_ = sortie_de(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=creation_time", "-of", "json", str(f)])
    try:
        j = json.loads(s_ or "{}").get("format", {})
    except ValueError:
        return None, None
    try:
        quand = dt.datetime.fromisoformat(j.get("tags", {}).get("creation_time", "").replace("Z", "+00:00"))
    except ValueError:
        quand = None
    try:
        return float(j.get("duration")), quand
    except (TypeError, ValueError):
        return None, quand


def minutage(t):
    t = max(0.0, float(t))
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"


def images_cles(video, dossier, seuil=0.3, maximum=40):
    """Extrait les changements de plan (ffmpeg) : [(fichier, secondes)]. Toujours au moins la première image."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg absent (sudo apt install ffmpeg)")
    dossier.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(video), "-vf",
                        f"select='eq(n\\,0)+gt(scene\\,{seuil})',showinfo", "-fps_mode", "vfr", "-q:v", "2",
                        str(dossier / "image_%04d.jpg")], capture_output=True, text=True, errors="replace", timeout=1800)
    temps = [float(x) for x in re.findall(r"pts_time:\s*([\d.]+)", r.stderr)]
    fichiers = sorted(dossier.glob("image_*.jpg"))
    if not fichiers:
        raise RuntimeError(f"aucune image extraite : {r.stderr.strip().splitlines()[-1:] or '?'}")
    paires = list(zip(fichiers, temps + [0.0] * (len(fichiers) - len(temps))))
    if len(paires) > maximum:            # garde des images réparties sur toute la vidéo
        pas = len(paires) / maximum
        garder = {int(i * pas) for i in range(maximum)}
        for i, (f, _t) in enumerate(paires):
            if i not in garder:
                f.unlink()
        paires = [p for i, p in enumerate(paires) if i in garder]
    res = []
    for f, t in paires:
        nouveau = f.with_name(f"{minutage(t).replace(':', '-')}.jpg")
        f.rename(nouveau)
        res.append((nouveau, t))
    return res


def planche_contact(paires, sortie, colonnes=4, largeur=360):
    from PIL import Image, ImageDraw
    vignettes = []
    for f, t in paires:
        im = Image.open(f).convert("RGB")
        im.thumbnail((largeur, largeur))
        vignettes.append((im, minutage(t)))
    colonnes = max(1, min(colonnes, len(vignettes)))
    h_v = max(im.height for im, _ in vignettes) + 22
    lignes = (len(vignettes) + colonnes - 1) // colonnes
    toile = Image.new("RGB", (colonnes * (largeur + 8) + 8, lignes * (h_v + 8) + 8), "#16181e")
    dessin = ImageDraw.Draw(toile)
    for i, (im, txt) in enumerate(vignettes):
        x, y = 8 + (i % colonnes) * (largeur + 8), 8 + (i // colonnes) * (h_v + 8)
        toile.paste(im, (x, y))
        dessin.text((x + 2, y + im.height + 4), txt, fill="#e6e6e6")
    toile.save(sortie, quality=88)
    return sortie


def cmd_images_cles(a):
    d, _meta = resoudre(a.enquete)
    f = Path(a.video).expanduser()
    f = f if f.is_absolute() else d / f
    if not f.is_file():
        erreur(f"Vidéo introuvable : {f}")
    duree, quand = _duree_video(f) if shutil.which("ffprobe") else (None, None)
    dossier = d / "captures" / "images-cles" / f"{horodatage_fichier()}_{slug(f.stem)[:40] or 'video'}"
    info("Recherche des changements de plan (quelques secondes à quelques minutes)…")
    try:
        paires = images_cles(f, dossier, a.seuil, a.max)
    except (RuntimeError, subprocess.SubprocessError) as e:
        shutil.rmtree(dossier, ignore_errors=True)
        erreur(str(e))
    lignes = ["minutage,image" + (",date_estimee_utc" if quand else "")]
    for g, t in paires:
        lignes.append(f"{minutage(t)},{g.name}" + (f",{(quand + dt.timedelta(seconds=t)).strftime('%Y-%m-%d %H:%M:%S')}" if quand else ""))
    (dossier / "index.csv").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    try:
        planche_contact(paires, dossier / "planche.jpg")
    except (ImportError, OSError) as e:
        avert(f"Planche contact impossible : {e}")
    source = f"images clés de {f.name}" + (f" (durée {minutage(duree)})" if duree else "")
    for g in sorted(dossier.iterdir()):
        enregistrer_preuve(d, g, source=source, note="image clé extraite (ffmpeg, détection des changements de plan)")
    if a.chrono:
        if quand:
            for g, t in paires:
                ajouter_chrono(d, (quand + dt.timedelta(seconds=t)).strftime("%Y-%m-%d %H:%M:%S"),
                               f"Vidéo {f.name}, image {minutage(t)}", f"métadonnées de la vidéo (creation_time) + minutage")
            info("Dates ajoutées à la chronologie à partir de la date d'enregistrement déclarée par le fichier (à vérifier : "
                 "elle peut être celle d'un réencodage).")
        else:
            avert("La vidéo ne déclare pas de date d'enregistrement : chronologie non complétée (minutage dans index.csv).")
    journal(d, f"Images clés de `{f.name}` : {len(paires)} image(s) → `{dossier.relative_to(d)}`")
    ok(f"{len(paires)} image(s) clé(s) : {dossier.relative_to(d)} (planche.jpg pour un aperçu, index.csv pour le minutage)")
    print("  Suite : recherche inversée (enquete recherche-image FICHIER), géolocalisation, texte lu automatiquement (OCR).")


def ajouter_chrono(d, date, evenement, source):
    f = d / "chronologie.csv"
    lignes = lire_csv(f) if f.is_file() else []
    if any(l["date"] == date and l["evenement"] == evenement for l in lignes):
        return False
    lignes.append({"date": date, "evenement": evenement, "source": source, "ajoute_le": horodatage()})
    lignes.sort(key=lambda x: x["date"])
    ecrire_csv(f, CHRONO_CHAMPS, lignes)
    return True


# --------------------------------------------------------------------------- fusionner le travail d'un collègue
def ouvrir_paquet(f, a, t):
    """Déchiffre un paquet .kitsune dans le dossier temporaire t. Renvoie (manifeste, dossier extrait, message signature)."""
    tgz = Path(t) / "e.tar.gz"
    args = ["gpg", "--homedir", str(gnupg_kitsune()), "--batch", "--yes", "--pinentry-mode", "loopback", "--status-fd", "2"]
    pass_fds = ()
    if getattr(a, "mdp_stdin", False) or (sys.stdin.isatty() and getattr(a, "avec_mdp", False)):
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
    with tarfile.open(tgz, "r:gz") as tar:
        try:
            manifeste = json.loads(tar.extractfile("manifeste.json").read())
        except (KeyError, ValueError, AttributeError):
            erreur("Paquet invalide (manifeste absent).")
        membres = [m for m in tar.getmembers() if m.name.startswith(manifeste["slug"] + "/")]
        tar.extractall(Path(t) / "x", members=membres, filter="data")
    sig = (f"signature valide de « {manifeste.get('par')} »" if valide and valide.group(1) == manifeste.get("empreinte_expediteur")
           else "signature NON VÉRIFIÉE (clé de l'expéditeur inconnue : enquete signature importer CLE.asc)")
    return manifeste, Path(t) / "x" / manifeste["slug"], sig


def fusionner_dossier(d, src, par):
    """Ajoute à l'enquête d les pistes, la chronologie, les preuves et les notes du dossier src (enquête d'un collègue)."""
    bilan = {"pistes": 0, "liens": 0, "chrono": 0, "preuves": 0, "preuves_deja": 0}
    quand = horodatage()
    etiquette = slug(par)[:30] or "collegue"
    # pistes (les liens « découle de » sont recréés avec les nouveaux numéros)
    correspondance = {}
    for s_ in lire_csv(src / "selecteurs.csv") if (src / "selecteurs.csv").is_file() else []:
        existant = next((x for x in selecteurs(d) if x["type"] == s_["type"]
                         and normaliser_valeur(x["type"], x["valeur"]) == normaliser_valeur(s_["type"], s_["valeur"])), None)
        if existant:
            correspondance[s_["id"]] = existant["id"]
            continue
        lie = correspondance.get(s_.get("lie_a") or "", "")
        nouveau, cree = ajouter_selecteur(d, s_["type"], s_["valeur"], source=f"{par} : {s_.get('source') or ''}".strip(" :"),
                                          lie_a=lie, note=s_.get("note") or "", statut=s_.get("statut") or "a_explorer")
        correspondance[s_["id"]] = nouveau["id"]
        if cree:
            bilan["pistes"] += 1
            bilan["liens"] += bool(lie)
            if s_.get("cotation"):
                L = selecteurs(d)
                for x in L:
                    if x["id"] == nouveau["id"]:
                        x["cotation"] = s_["cotation"]
                ecrire_csv(d / "selecteurs.csv", SEL_CHAMPS, L)
    # chronologie
    for c in lire_csv(src / "chronologie.csv") if (src / "chronologie.csv").is_file() else []:
        bilan["chrono"] += ajouter_chrono(d, c["date"], c["evenement"], f"{par} : {c.get('source') or ''}".strip(" :"))
    # preuves : copiées avec leur origine, sans doublon (même empreinte)
    connus = {l["sha256"] for l in registre_lignes(d)}
    dest = d / "preuves" / "recues" / f"{horodatage_fichier()}_{etiquette}"
    for l in registre_lignes(src):
        f = src / l["fichier"]
        if l["sha256"] in connus:
            bilan["preuves_deja"] += 1
            continue
        if not f.is_file() or sha256_fichier(f) != l["sha256"]:
            continue
        cible = dest / l["fichier"]
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, cible)
        enregistrer_preuve(d, cible, source=l.get("source") or "", note=f"apportée par {par} (collectée le {l['horodatage_utc']}) — {l.get('note') or ''}")
        connus.add(l["sha256"])
        bilan["preuves"] += 1
    # notes
    n_src = src / "notes" / "notes.md"
    if n_src.is_file() and n_src.read_text(encoding="utf-8").strip():
        n = d / "notes" / "notes.md"
        n.parent.mkdir(parents=True, exist_ok=True)
        ancien = n.read_text(encoding="utf-8") if n.is_file() else ""
        n.write_text(ancien.rstrip() + f"\n\n## Notes de {par} (fusionnées le {quand})\n\n" + n_src.read_text(encoding="utf-8").strip() + "\n",
                     encoding="utf-8")
    meta = json.loads((d / "enquete.json").read_text(encoding="utf-8"))
    meta.setdefault("fusions", []).append({"par": par, "le": quand, **bilan})
    sauver_meta(d, meta)
    journal(d, f"Fusion du travail de {par} : {bilan['pistes']} piste(s), {bilan['chrono']} événement(s), "
               f"{bilan['preuves']} preuve(s) ({bilan['preuves_deja']} déjà présente(s)).")
    return bilan


def cmd_fusionner(a):
    d, meta = resoudre(a.enquete)
    if a.depuis_enquete:
        src, _m = charger_meta(a.depuis_enquete)
        if src.resolve() == d.resolve():
            erreur("Une enquête ne peut pas être fusionnée avec elle-même.")
        par = a.par or _m["nom"]
        _l, problemes = verifier_registre(src)
        if problemes:
            avert(f"Registre de « {_m['nom']} » non conforme ({len(problemes)} anomalie(s)) : seules les preuves intactes sont reprises.")
        bilan = fusionner_dossier(d, src, par)
    else:
        if not a.paquet:
            erreur("Précisez un paquet .kitsune reçu, ou --depuis-enquete NOM.")
        f = Path(a.paquet).expanduser()
        if not f.is_file():
            erreur(f"Fichier introuvable : {f}")
        assurer_sous_cle_chiffrement()
        with tempfile.TemporaryDirectory() as t:
            manifeste, src, sig = ouvrir_paquet(f, a, t)
            (ok if sig.startswith("signature valide") else avert)(sig[0].upper() + sig[1:] + ".")
            lignes, problemes = verifier_registre(src)
            if problemes or (lignes[-1]["chaine"] if lignes else "") != manifeste.get("tete_registre", ""):
                avert("Registre du paquet NON conforme : il a pu être modifié. Seules les preuves dont l'empreinte correspond sont reprises.")
            bilan = fusionner_dossier(d, src, a.par or manifeste.get("par") or "collègue")
    ok(f"Fusion terminée dans « {meta['nom']} » : {bilan['pistes']} piste(s) nouvelle(s) ({bilan['liens']} lien(s)), "
       f"{bilan['chrono']} événement(s), {bilan['preuves']} preuve(s) (+{bilan['preuves_deja']} déjà présente(s)).")
    info("Chaque élément repris indique son auteur (colonne source des pistes, note des preuves, notes).")


# --------------------------------------------------------------------------- audit de sa propre exposition
CONSEILS_EXPOSITION = {
    "pseudo": "Comptes trouvés à votre pseudo : fermez ceux que vous n'utilisez plus, rendez privés les autres, "
              "et n'utilisez jamais ce pseudo pour une persona.",
    "email": "Adresse présente sur des services ou dans des fuites : changez les mots de passe concernés, activez la double "
             "authentification, et gardez une adresse distincte pour vos inscriptions.",
    "telephone": "Numéro visible : retirez-le des profils publics et des annuaires ; demandez son retrait aux annuaires "
                 "inversés (droit d'opposition, RGPD).",
    "domaine": "Domaine : vérifiez que le WHOIS est anonymisé et que l'historique DNS et les certificats ne révèlent pas "
               "d'adresse personnelle ou de serveur à domicile.",
    "personne": "Nom : recherchez-le aussi dans les moteurs et les sites de recherche de personnes ; demandez la suppression "
                "(formulaires de retrait, droit à l'effacement).",
}


def bilan_exposition(d):
    """Écrit notes/bilan-exposition.md : ce qui a été trouvé pour chaque identifiant analysé, et quoi nettoyer."""
    sels = selecteurs(d)
    blocs, total = [], 0
    for dossier in sorted((d / "exports" / "scans").glob("*")) if (d / "exports" / "scans").is_dir() else []:
        contexte, valeur, _l = contexte_dossier(d, dossier)
        if not valeur:
            continue
        try:
            ents = extraire_entites(dossier, contexte, valeur if contexte == "domaine" else None)
        except Exception:  # noqa: BLE001
            ents = []
        urls = {e["valeur"] for e in ents if e["type"] == "url"}
        cle = valeur.split("@")[0].lower() if contexte == "email" else valeur.lower()
        for f in dossier.rglob("*.txt"):     # adresses de profils qui contiennent l'identifiant (sorties de sherlock, maigret…)
            try:
                t = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for m in RE_URL.finditer(t):
                u = m.group(0).rstrip(".,;:!?)]}'\"")
                if cle and cle in u.lower() and len(u) < 300:
                    urls.add(u)
        vus_ = {}
        for u in sorted(urls, key=len):     # une seule forme par adresse (http/https, www, / final)
            k = re.sub(r"^https?://(www\.)?", "", u.lower()).rstrip("/")
            vus_.setdefault(k, u)
        urls = sorted(vus_.values())
        autres = [e for e in ents if e["type"] in ("email", "telephone", "pseudo") and e["valeur"].lower() != valeur.lower()]
        total += len(urls)
        blocs.append((contexte, valeur, urls, autres))
    L = [f"# Bilan d'exposition — {horodatage()}", "",
         "Ce que les outils de Kitsune trouvent sur **vous**, depuis l'extérieur. Rien n'a été publié ni signalé.", ""]
    if not blocs:
        L += ["Aucun résultat d'analyse pour l'instant : lancez les analyses (enquete moi sans --sans-scan) puis "
              "régénérez ce bilan (enquete moi --bilan).", ""]
    for contexte, valeur, urls, autres in blocs:
        L += [f"## {valeur} ({contexte})", ""]
        L += [f"- [ ] {u}" for u in urls[:80]] or ["- rien de public trouvé par les outils"]
        if autres:
            L += ["", "Autres identifiants qui vous sont associés publiquement : "
                  + ", ".join(f"{e['valeur']} ({e['type']})" for e in autres[:15])]
        L += ["", f"> {CONSEILS_EXPOSITION.get(contexte, '')}", ""]
    types = {s_["type"] for s_ in sels}
    L += ["## À faire dans tous les cas", "",
          "- [ ] Vos pseudos, e-mails, numéros et photos personnels ne servent **jamais** à une persona.",
          "- [ ] Réglez la visibilité de vos réseaux (liste d'amis, photos, employeur).",
          "- [ ] Relancez cet audit tous les 6 mois, et après chaque changement de situation."]
    if "personne" not in types:
        L.append("- [ ] Ajoutez votre nom (enquete moi --nom \"Prénom Nom\") pour couvrir les sites de recherche de personnes.")
    f = d / "notes" / "bilan-exposition.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(L) + "\n", encoding="utf-8")
    return f, total, len(blocs)


def cmd_moi(a):
    if a.bilan:
        d, meta = resoudre(a.enquete)
        f, total, n = bilan_exposition(d)
        return ok(f"Bilan régénéré : {f.relative_to(d)} ({total} adresse(s) à examiner sur {n} analyse(s)).")
    elements = [("pseudo", v) for v in a.pseudo or []] + [("email", v) for v in a.email or []] + \
               [("telephone", v) for v in a.telephone or []] + [("domaine", v) for v in a.domaine or []] + \
               [("personne", v) for v in a.nom or []]
    if not elements:
        erreur("Indiquez au moins un identifiant : --pseudo, --email, --telephone, --domaine, --nom")
    nom = f"Mon exposition {dt.date.today().isoformat()}"
    s_ = slug(nom)
    args = ["nouvelle", nom, "-t", elements[0][0] if elements[0][0] in TYPES else "personne", "-p", "", "--pays", "", "--vpn", "",
            "-d", "Audit de ma propre exposition (identifiants personnels de l'analyste)", "-s", "",
            "--chiffrer" if a.chiffrer else "--en-clair"]
    if not (racine() / s_).exists():
        r = subprocess.run([sys.executable, str(WS_HOME / "bin" / "enquete")] + args)
        if r.returncode != 0:
            erreur("Création de l'enquête d'audit impossible.")
    d = racine() / s_
    for t_, v in elements:
        ajouter_selecteur(d, t_, v, source="moi (identifiant personnel)")
    journal(d, "Audit d'exposition personnelle : ne jamais relier cette enquête à une persona.")
    ok(f"Enquête d'audit : « {nom} » ({len(elements)} identifiant(s)). Elle n'utilise aucune persona.")
    if not a.sans_scan:
        for t_, v in elements:
            if t_ not in SCANS or t_ in SCAN_FICHIER:
                continue
            print()
            subprocess.run([sys.executable, str(WS_HOME / "bin" / "enquete"), "scan", t_, v, "-e", s_])
    f, total, n = bilan_exposition(d)
    ok(f"Bilan : {f.relative_to(d)} — {total} adresse(s) publique(s) à examiner.")
    info("Ouvrez-le dans l'onglet Notes de l'interface ; cochez au fur et à mesure du nettoyage.")


# --------------------------------------------------------------------------- export Trace Labs (CTF Search Party)
# Catégories de la plateforme Search Party. Barème indicatif (juin 2026) : il change d'un CTF à l'autre, vérifiez-le.
TL_CATEGORIES = {
    "amis": ("Friends", 10), "famille": ("Family", 10), "emploi": ("Employment", 50),
    "info-base": ("Basic Subject Info", None), "info-avancee": ("Advanced Subject Info", 250),
    "dernier-jour": ("Day Last Seen", 250), "chronologie": ("Advancing the Timeline", 1000),
    "dark-web": ("Dark Web", None), "localisation": ("Location", None),
}


def tl_charger(d):
    return charger_json(d / "tracelabs.json", {"elements": []}) or {"elements": []}


def tl_sauver(d, data):
    (d / "tracelabs.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def tl_ajouter(d, ref, categorie, pertinence, url="", capture=""):
    if categorie not in TL_CATEGORIES:
        raise ValueError("catégorie inconnue : " + ", ".join(TL_CATEGORIES))
    ref = ref.strip()
    info_, source = ref, url
    if re.fullmatch(r"S\d{3,}", ref, re.I):
        s_ = next((x for x in selecteurs(d) if x["id"].upper() == ref.upper()), None)
        if not s_:
            raise ValueError(f"piste {ref} inconnue")
        info_ = s_["valeur"]
        source = source or (s_["valeur"] if s_["type"] == "url" else "")
    elif re.fullmatch(r"P\d+", ref, re.I):
        L = registre_lignes(d)
        n = int(ref[1:])
        if not 1 <= n <= len(L):
            raise ValueError(f"preuve {ref} inconnue")
        info_ = L[n - 1].get("note") or L[n - 1]["fichier"]
        source = source or L[n - 1].get("source") or ""
        capture = capture or L[n - 1]["fichier"]
    data = tl_charger(d)
    num = max([e["n"] for e in data["elements"]] + [0]) + 1
    data["elements"].append({"n": num, "ref": ref, "categorie": categorie, "information": info_, "pertinence": pertinence,
                             "url": source, "capture": capture, "soumis": False, "ajoute_le": horodatage()})
    tl_sauver(d, data)
    return num


def tl_exporter(d, meta):
    data = tl_charger(d)
    dest = d / "exports"
    dest.mkdir(exist_ok=True)
    base = dest / f"tracelabs_{horodatage_fichier()}"
    ordre = list(TL_CATEGORIES)
    E_ = sorted(data["elements"], key=lambda e: (ordre.index(e["categorie"]) if e["categorie"] in ordre else 99, e["n"]))
    with open(base.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "category", "points", "information", "relevance", "supporting_url", "screenshot", "submitted"])
        for e in E_:
            cat, pts = TL_CATEGORIES.get(e["categorie"], (e["categorie"], None))
            w.writerow([e["n"], cat, pts or "", e["information"], e["pertinence"], e["url"], e["capture"], "yes" if e["soumis"] else "no"])
    L = [f"# Trace Labs — {meta['nom']} — {horodatage()}", "",
         "Un bloc par élément, prêt à copier dans la plateforme Search Party. Barème indicatif : vérifiez celui du CTF.", ""]
    for e in E_:
        cat, pts = TL_CATEGORIES.get(e["categorie"], (e["categorie"], None))
        L += [f"## #{e['n']} — {cat}" + (f" ({pts} pts)" if pts else "") + (" ✓ soumis" if e["soumis"] else ""), "",
              f"**Information :** {e['information']}", "", f"**Relevance :** {e['pertinence']}", "",
              f"**Supporting evidence :** {e['url'] or '—'}", ""] + ([f"**Screenshot :** `{e['capture']}`", ""] if e["capture"] else [])
    base.with_suffix(".md").write_text("\n".join(L), encoding="utf-8")
    for f in (base.with_suffix(".csv"), base.with_suffix(".md")):
        enregistrer_preuve(d, f, source="export Trace Labs", note="éléments à soumettre (CTF Search Party)")
    return base, len(E_)


def cmd_tracelabs(a):
    d, meta = resoudre(a.enquete)
    action = a.action or "liste"
    try:
        if action == "ajouter":
            if not a.ref or not a.categorie:
                erreur("Usage : enquete tracelabs ajouter S003|P12|\"texte\" CATEGORIE --pertinence \"…\"")
            n = tl_ajouter(d, a.ref, a.categorie, a.pertinence or "", a.url or "", a.capture or "")
            journal(d, f"Trace Labs : élément #{n} ({TL_CATEGORIES[a.categorie][0]}) ajouté")
            return ok(f"Élément #{n} ajouté ({TL_CATEGORIES[a.categorie][0]}).")
        if action in ("soumis", "retirer"):
            data = tl_charger(d)
            e = next((x for x in data["elements"] if str(x["n"]) == str(a.ref).lstrip("#")), None)
            if not e:
                erreur(f"Élément {a.ref} inconnu.")
            if action == "soumis":
                e["soumis"] = True
            else:
                data["elements"].remove(e)
            tl_sauver(d, data)
            return ok(f"Élément #{e['n']} {'marqué comme soumis' if action == 'soumis' else 'retiré'}.")
        if action == "exporter":
            base, n = tl_exporter(d, meta)
            return ok(f"Export Trace Labs : {base.with_suffix('.md').relative_to(d)} et .csv ({n} élément(s)).")
    except ValueError as e:
        erreur(str(e))
    data = tl_charger(d)
    if not data["elements"]:
        info("Aucun élément. Ajoutez une piste ou une preuve : enquete tracelabs ajouter S003 amis --pertinence \"…\"")
        print("  Catégories : " + ", ".join(f"{k} ({v[0]})" for k, v in TL_CATEGORIES.items()))
        return
    total = 0
    for e in data["elements"]:
        cat, pts = TL_CATEGORIES.get(e["categorie"], (e["categorie"], None))
        total += pts or 0
        print(f"  #{e['n']:<3} {'✓' if e['soumis'] else ' '} {cat:<24} {e['information'][:50]:<50} {e['url'][:40]}")
    info(f"{len(data['elements'])} élément(s), {sum(1 for e in data['elements'] if e['soumis'])} soumis — "
         f"environ {total} points au barème indicatif.")


# --------------------------------------------------------------------------- fiche imprimable d'une persona
REGLES_PERSONA = [
    "Toujours depuis le navigateur de son enquête, jamais depuis un appareil personnel.",
    "Toujours depuis la même sortie VPN (même pays), aux heures de son fuseau.",
    "Ne jamais interagir avec la cible (ni abonnement, ni « j'aime », ni message) sans cadre qui l'autorise.",
    "Ne jamais réutiliser une photo, un e-mail ou un numéro d'une autre persona.",
    "Une activité banale régulière (lire, s'abonner à des comptes publics sans lien avec la cible) garde le compte vivant.",
    "Au moindre doute (blocage, vérification demandée, contact inattendu) : griller la persona.",
]


def fiche_persona_html(data, p):
    enq = enquetes_de(p)
    al = [x for x in alertes_personas(data) if x["persona"] == p["id"]]
    fermeture = int(CFG.get("fermeture_compte_apres_jours", 90))
    e_ = html.escape
    lignes_comptes = []
    for c in p["comptes"]:
        age = _age_jours(c.get("cree_le"))
        inactif = _age_jours(c.get("derniere_utilisation") or c.get("cree_le"))
        risque = c["statut"] == "actif" and inactif is not None and inactif > fermeture
        lignes_comptes.append(
            f"<tr{' class=risque' if risque else ''}><td>{e_(c['plateforme'])}</td><td>{e_(c.get('identifiant') or '—')}</td>"
            f"<td>{e_(c.get('url') or '')}</td><td>{e_(STATUTS_COMPTE.get(c['statut'], c['statut']))}</td>"
            f"<td>{age if age is not None else '?'} j</td><td>{e_(c.get('derniere_utilisation') or '—')}"
            + (f"<br><b>inactif depuis {inactif} j : risque de fermeture</b>" if risque else "") + "</td>"
            f"<td>{e_(c.get('keepass') or '—')}</td></tr>")
    champs = [("Naissance", p.get("naissance")), ("Ville", p.get("ville")), ("Pays / sortie VPN", p.get("pays")),
              ("Interface VPN", p.get("vpn")), ("E-mail", p.get("email")), ("Téléphone", p.get("telephone")),
              ("Photo de profil", (p.get("photo") or "") + (" (vérifiée)" if p.get("photo_verifiee") else " (NON vérifiée)" if p.get("photo") else "")),
              ("Statut", STATUTS_PERSONA.get(p["statut"], p["statut"])), ("Créée le", p.get("cree_le"))]
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Fiche persona — {e_(p['nom'])}</title>
<style>body{{font:13px/1.5 system-ui,sans-serif;max-width:900px;margin:24px auto;color:#111}}h1{{margin:0}}
.bandeau{{background:#c8102e;color:#fff;padding:6px 12px;font-weight:600;letter-spacing:.05em}}
table{{border-collapse:collapse;width:100%;margin:8px 0}}td,th{{border:1px solid #bbb;padding:4px 6px;text-align:left;vertical-align:top}}
th{{background:#eee}}tr.risque td{{background:#fde2e2}}.alerte{{color:#a40000}}.rappel{{color:#8a5a00}}
@media print{{.bandeau{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}</style></head><body>
<div class="bandeau">CONFIDENTIEL — IDENTITÉ FICTIVE D'ENQUÊTE — NE PAS DIFFUSER</div>
<h1>{e_(p['nom'])} <small style="color:#666">{e_(p['id'])}</small></h1>
<p style="color:#555">Fiche éditée le {horodatage()} — Kitsune {VERSION}. Les mots de passe ne figurent jamais ici : voir l'entrée du coffre KeePassXC.</p>
<h2>Identité</h2><table>{''.join(f'<tr><th style="width:200px">{k}</th><td>{e_(v or "—")}</td></tr>' for k, v in champs)}</table>
<h2>Récit de couverture</h2><p>{e_(p.get('recit') or '— (à écrire : métier, études, centres d’intérêt, ce que la persona ne sait pas)').replace(chr(10), '<br>')}</p>
{f"<h2>Notes</h2><p>{e_(p['notes']).replace(chr(10), '<br>')}</p>" if p.get('notes') else ''}
<h2>Comptes</h2>{'<table><tr><th>Plateforme</th><th>Identifiant</th><th>Adresse</th><th>Statut</th><th>Âge</th><th>Dernière utilisation</th><th>Coffre</th></tr>' + ''.join(lignes_comptes) + '</table>' if lignes_comptes else '<p>Aucun compte.</p>'}
<h2>Enquêtes</h2><p>{e_(', '.join(m['nom'] for m in enq) or 'aucune')}</p>
<h2>Alertes et rappels</h2>{''.join(f'<p class="{x["niveau"]}">• {e_(x["message"])}</p>' for x in al) or '<p>Aucune.</p>'}
<h2>Règles d'usage</h2><ul>{''.join(f'<li>{e_(r)}</li>' for r in REGLES_PERSONA)}</ul>
</body></html>"""


def ecrire_fiche_persona(data, p, pdf=False):
    dest = dossier_personas() / "fiches"
    dest.mkdir(parents=True, exist_ok=True)
    f = dest / f"{p['id']}_{slug(p['nom'])}.html"
    f.write_text(fiche_persona_html(data, p), encoding="utf-8")
    os.chmod(f, 0o600)
    if pdf and shutil.which("weasyprint"):
        r = subprocess.run(["weasyprint", str(f), str(f.with_suffix(".pdf"))], capture_output=True, text=True)
        if r.returncode == 0:
            os.chmod(f.with_suffix(".pdf"), 0o600)
            return f.with_suffix(".pdf")
    return f
