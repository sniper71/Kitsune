# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — identifiants publicitaires, icônes, auteurs, numéros, authenticité, météo, import/export, sauvegarde automatique
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- 1.8 : identifiants publicitaires partagés
TRACEURS = [
    ("Google Analytics (Universal)", re.compile(r"\b(UA-\d{4,10})-\d{1,4}\b")),
    ("Google Analytics 4", re.compile(r"""(?:gtag\(\s*['"]config['"]\s*,\s*['"]|[?&]id=|['"])(G-[A-Z0-9]{8,12})\b""")),
    ("Google Tag Manager", re.compile(r"\b(GTM-[A-Z0-9]{4,9})\b")),
    ("Google AdSense", re.compile(r"\b(?:ca-)?(pub-\d{16})\b")),
    ("Facebook Pixel", re.compile(r"""fbq\(\s*['"]init['"]\s*,\s*['"](\d{12,17})['"]""")),
    ("Yandex Metrica", re.compile(r"""(?:ym\(\s*|mc\.yandex\.ru/watch/)(\d{6,10})""")),
    ("Hotjar", re.compile(r"""hjid\s*[:=]\s*(\d{5,9})""")),
    ("Microsoft Clarity", re.compile(r"""clarity\.ms/tag/([a-z0-9]{8,12})""")),
    ("Amazon Partenaires", re.compile(r"""[?&]tag=([a-z0-9-]{3,30}-2[01])\b""")),
    ("TikTok Pixel", re.compile(r"""ttq\.load\(\s*['"]([A-Z0-9]{18,22})['"]""")),
]
PIVOTS_TRACEUR = [("PublicWWW", "https://publicwww.com/websites/%22{q}%22/"), ("DNSlytics", "https://search.dnslytics.com/search?q={q}&d=domains"),
                  ("BuiltWith", "https://builtwith.com/relationships/tag/{q}"), ("Moteur (guillemets)", "https://duckduckgo.com/?q=%22{q}%22")]


def traceurs_dossier(d):
    """{identifiant: {"service", "sites": {domaine: [fichiers]}}} repérés dans les pages capturées de l'enquête."""
    res = {}
    for f in sorted((d / "captures").rglob("*.htm*")):
        try:
            t = f.read_text(encoding="utf-8", errors="replace")[:5_000_000]
        except OSError:
            continue
        m = re.search(r"adresse : (\S+)", t[:600])
        hote = (urllib.parse.urlsplit(m.group(1)).hostname or "").removeprefix("www.") if m else ""
        hote = hote or f.parent.name
        for service, rx in TRACEURS:
            for ident in set(rx.findall(t)):
                x = res.setdefault(ident, {"service": service, "sites": {}})
                x["sites"].setdefault(hote, []).append(f"{d.name}/{f.relative_to(d)}")
    return res


def traceurs_communs(dossiers):
    tous = {}
    for d in dossiers:
        for ident, x in traceurs_dossier(d).items():
            y = tous.setdefault(ident, {"service": x["service"], "sites": {}, "enquetes": set()})
            for site, fs in x["sites"].items():
                y["sites"].setdefault(site, []).extend(fs)
            y["enquetes"].add(d.name)
    for y in tous.values():
        y["enquetes"] = sorted(y["enquetes"])
        y["pivots"] = [(n, u.replace("{q}", "")) for n, u in PIVOTS_TRACEUR]
    return tous


def cmd_traceurs(a):
    d, _meta = resoudre(a.enquete)
    dossiers = sorted(f.parent for f in racine().glob("*/enquete.json")) if a.toutes else [d]
    tous = traceurs_communs(dossiers)
    if not tous:
        return info("Aucun identifiant publicitaire dans les pages capturées. Visitez les sites dans le navigateur de l'enquête, puis relancez.")
    print(coul("Identifiants publicitaires et de mesure d'audience", "1"))
    partages = 0
    for ident, x in sorted(tous.items(), key=lambda kv: -len(kv[1]["sites"])):
        commun = len(x["sites"]) > 1
        partages += commun
        print(f"  {coul(ident, '1;31' if commun else '1')}  {x['service']}  — {len(x['sites'])} site(s) : {', '.join(sorted(x['sites']))}"
              + (f"  [{', '.join(x['enquetes'])}]" if a.toutes and len(x["enquetes"]) > 1 else ""))
    if partages:
        journal(d, f"Identifiants publicitaires partagés entre sites : {partages}")
        info("Un même identifiant sur plusieurs sites désigne très souvent un même propriétaire ou gestionnaire (indice fort, à recouper).")
    info("Chercher d'autres sites qui portent un identifiant : " + " · ".join(u.replace("{q}", "IDENTIFIANT") for _n, u in PIVOTS_TRACEUR[:2]))
    if a.ajouter:
        n = 0
        for ident, x in tous.items():
            if len(x["sites"]) > 1 or a.tous:
                _s, nouveau = ajouter_selecteur(d, "autre", ident, source=f"{x['service']} repéré sur {', '.join(sorted(x['sites']))}",
                                                note="identifiant publicitaire (pivot)")
                n += bool(nouveau)
        ok(f"{n} identifiant(s) ajouté(s) aux pistes.")


# --------------------------------------------------------------------------- 1.8 : empreinte d'icône de site (Shodan, Censys, FOFA)
def murmur3_32(donnees, graine=0):
    """MurmurHash3 x86 32 bits signé, comme mmh3.hash (utilisé par Shodan pour http.favicon.hash)."""
    c1, c2, longueur = 0xcc9e2d51, 0x1b873593, len(donnees)
    h1 = graine & 0xFFFFFFFF
    fin_blocs = longueur - longueur % 4
    for i in range(0, fin_blocs, 4):
        k1 = int.from_bytes(donnees[i:i + 4], "little")
        k1 = (k1 * c1) & 0xFFFFFFFF
        k1 = ((k1 << 15) | (k1 >> 17)) & 0xFFFFFFFF
        k1 = (k1 * c2) & 0xFFFFFFFF
        h1 ^= k1
        h1 = ((h1 << 13) | (h1 >> 19)) & 0xFFFFFFFF
        h1 = (h1 * 5 + 0xe6546b64) & 0xFFFFFFFF
    k1 = 0
    reste = longueur & 3
    if reste >= 3:
        k1 ^= donnees[fin_blocs + 2] << 16
    if reste >= 2:
        k1 ^= donnees[fin_blocs + 1] << 8
    if reste >= 1:
        k1 ^= donnees[fin_blocs]
        k1 = (k1 * c1) & 0xFFFFFFFF
        k1 = ((k1 << 15) | (k1 >> 17)) & 0xFFFFFFFF
        k1 = (k1 * c2) & 0xFFFFFFFF
        h1 ^= k1
    h1 ^= longueur
    h1 ^= h1 >> 16
    h1 = (h1 * 0x85ebca6b) & 0xFFFFFFFF
    h1 ^= h1 >> 13
    h1 = (h1 * 0xc2b2ae35) & 0xFFFFFFFF
    h1 ^= h1 >> 16
    return h1 - 0x100000000 if h1 & 0x80000000 else h1


def empreintes_icone(donnees):
    h = murmur3_32(base64.encodebytes(donnees))
    md5 = hashlib.md5(donnees).hexdigest()
    return {"mmh3": h, "md5": md5, "sha256": hashlib.sha256(donnees).hexdigest(),
            "requetes": {"Shodan": f"http.favicon.hash:{h}", "Censys": f"services.http.response.favicons.md5_hash:{md5}",
                         "FOFA": f'icon_hash="{h}"', "ZoomEye": f'iconhash:"{md5}"'}}


def cmd_favicon(a):
    d, meta = resoudre(a.enquete)
    v = a.valeur.strip()
    src = Path(v).expanduser()
    if src.is_file():
        donnees, origine = src.read_bytes(), str(src)
    else:
        verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
        base = v if "://" in v else "https://" + v
        candidats = []
        try:
            req = urllib.request.Request(base, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                page = r.read(500_000).decode("utf-8", "replace")
                base = r.geturl()
            for m in re.finditer(r"<link[^>]+>", page, re.I):
                t = m.group(0)
                if re.search(r"rel=[\"'][^\"']*icon", t, re.I):
                    h_ = re.search(r"href=[\"']([^\"']+)", t, re.I)
                    if h_:
                        candidats.append(urllib.parse.urljoin(base, html.unescape(h_.group(1))))
        except (urllib.error.URLError, OSError, ValueError) as err:
            avert(f"Page d'accueil injoignable ({err}) : essai direct de /favicon.ico")
        candidats.append(urllib.parse.urljoin(base, "/favicon.ico"))
        donnees, origine = None, ""
        for u in dict.fromkeys(candidats):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30) as r:
                    donnees, origine = r.read(2_000_000), u
                    break
            except (urllib.error.URLError, OSError, ValueError):
                continue
        if not donnees:
            erreur("Aucune icône récupérée.")
        dest = d / "exports" / "favicons"
        dest.mkdir(parents=True, exist_ok=True)
        f = dest / f"{horodatage_fichier()}_{slug(urllib.parse.urlsplit(origine).hostname or 'site')[:40]}{Path(urllib.parse.urlsplit(origine).path).suffix or '.ico'}"
        f.write_bytes(donnees)
        enregistrer_preuve(d, f, source=origine, note="icône du site (favicon)")
    e_ = empreintes_icone(donnees)
    print(coul(f"Icône : {origine}", "1") + f"  ({len(donnees)} octets)")
    print(f"  mmh3 (Shodan, FOFA) : {e_['mmh3']}\n  md5 (Censys, ZoomEye) : {e_['md5']}")
    for moteur, q in e_["requetes"].items():
        print(f"  {moteur:<8} {q}")
    info("Ces requêtes listent les serveurs qui affichent la même icône : souvent la même infrastructure (ou le même logiciel : vérifiez).")
    journal(d, f"Empreinte d'icône de {origine} : mmh3 {e_['mmh3']}, md5 {e_['md5']}")
    return e_


# --------------------------------------------------------------------------- 1.8 : auteurs des documents
EXT_DOCS = {".pdf", ".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".doc", ".xls", ".ppt", ".rtf"}


def _meta_ooxml(f):
    import zipfile
    import xml.etree.ElementTree as ET
    res = {}
    with zipfile.ZipFile(f) as z:
        noms = set(z.namelist())
        for part in ("docProps/core.xml", "docProps/app.xml", "meta.xml"):
            if part not in noms:
                continue
            racine_ = ET.fromstring(z.read(part)[:2_000_000])
            for el in racine_.iter():
                tag = el.tag.split("}")[-1]
                if el.text and el.text.strip():
                    res.setdefault(tag, el.text.strip())
    return {"auteur": res.get("creator") or res.get("initial-creator"), "modifie_par": res.get("lastModifiedBy"),
            "societe": res.get("Company"), "logiciel": res.get("Application") or res.get("generator"),
            "cree": res.get("created") or res.get("creation-date"), "modifie": res.get("modified") or res.get("date"),
            "titre": res.get("title")}


def _meta_pdf(f):
    t = f.read_bytes()[:20_000_000]
    res = {}
    for cle, nom in (("Author", "auteur"), ("Creator", "logiciel"), ("Producer", "producteur"), ("Title", "titre"),
                     ("CreationDate", "cree"), ("ModDate", "modifie")):
        m = re.search(rb"/" + cle.encode() + rb"\s*\((.*?)(?<!\\)\)", t, re.S)
        if m:
            brut = m.group(1)
            v = brut[2:].decode("utf-16-be", "replace") if brut.startswith(b"\xfe\xff") else brut.decode("latin-1", "replace")
            res[nom] = v.replace("\\(", "(").replace("\\)", ")").strip()
        else:
            m = re.search(rb"<(?:pdf|dc|xmp):" + {"Author": b"creator", "Creator": b"CreatorTool", "Producer": b"Producer",
                                                   "Title": b"title", "CreationDate": b"CreateDate", "ModDate": b"ModifyDate"}[cle]
                          + rb">\s*(?:<rdf:\w+>\s*<rdf:li[^>]*>)?([^<]{1,200})", t)
            if m:
                res[nom] = m.group(1).decode("utf-8", "replace").strip()
    return res


def metadonnees_document(f):
    if shutil.which("exiftool"):
        try:
            r = subprocess.run(["exiftool", "-j", "-Author", "-Creator", "-LastModifiedBy", "-Company", "-Producer", "-CreatorTool",
                                "-Software", "-Application", "-CreateDate", "-ModifyDate", "-Title", str(f)],
                               capture_output=True, text=True, timeout=60)
            j = (json.loads(r.stdout or "[]") or [{}])[0]
            pdf = f.suffix.lower() == ".pdf"
            res = {"auteur": j.get("Author") if pdf else (j.get("Author") or j.get("Creator")),
                   "modifie_par": j.get("LastModifiedBy"), "societe": j.get("Company"),
                   "logiciel": (j.get("CreatorTool") or j.get("Creator") or j.get("Producer")) if pdf
                   else (j.get("Application") or j.get("Software")),
                   "cree": j.get("CreateDate"), "modifie": j.get("ModifyDate"), "titre": j.get("Title")}
            if any(res.values()):
                return {k: str(v) for k, v in res.items() if v}
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    try:
        if f.suffix.lower() == ".pdf":
            return {k: v for k, v in _meta_pdf(f).items() if v}
        if f.suffix.lower() in (".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"):
            return {k: v for k, v in _meta_ooxml(f).items() if v}
    except Exception:  # noqa: BLE001  (document malformé ou piégé : on ne l'interprète pas plus loin)
        return {}
    return {}


def auteurs_documents(d):
    res = []
    for base in ("preuves", "captures", "exports/scans", "navigateur/Downloads"):
        for f in sorted((d / base).rglob("*")) if (d / base).is_dir() else []:
            if f.is_file() and f.suffix.lower() in EXT_DOCS and "securises" not in f.parts:
                m = metadonnees_document(f)
                if m:
                    res.append({"fichier": str(f.relative_to(d)), **m})
    return res


def cmd_auteurs(a):
    d, _meta = resoudre(a.enquete)
    docs = auteurs_documents(d)
    if not docs:
        return info("Aucune métadonnée d'auteur dans les documents de l'enquête (PDF, Word, Excel, PowerPoint, OpenDocument).")
    noms = {}
    for x in docs:
        print(coul(x["fichier"], "1"))
        for k, lib in (("auteur", "auteur"), ("modifie_par", "modifié par"), ("societe", "société"), ("logiciel", "logiciel"),
                       ("cree", "créé"), ("modifie", "modifié"), ("titre", "titre")):
            if x.get(k):
                print(f"    {lib:<12} {x[k]}")
        for k in ("auteur", "modifie_par", "societe"):
            v = (x.get(k) or "").strip()
            if v and len(v) > 2 and not re.fullmatch(r"(?i)(user|admin|administrat\w*|utilisateur|owner|unknown|auteur|author|microsoft office user)", v):
                noms.setdefault((("organisation" if k == "societe" else "personne"), v), []).append(x["fichier"])
    if noms:
        print(coul("Noms trouvés", "1"))
        for (t, v), fs in sorted(noms.items()):
            print(f"  {t:<12} {v}  ({len(fs)} document(s))")
    if a.ajouter:
        n = sum(bool(ajouter_selecteur(d, t, v, source=f"métadonnées de {fs[0]}" + (f" (+{len(fs) - 1})" if len(fs) > 1 else ""))[1])
                for (t, v), fs in noms.items())
        ok(f"{n} nom(s) ajouté(s) aux pistes.")
    journal(d, f"Métadonnées des documents : {len(docs)} document(s), {len(noms)} nom(s)")
    info("Un nom d'auteur désigne souvent le compte de l'ordinateur ou du modèle d'origine, pas forcément la personne : à recouper.")
    return docs


# --------------------------------------------------------------------------- 1.8 : numéro de téléphone (hors ligne)
INDICATIFS = {"33": "France", "32": "Belgique", "41": "Suisse", "352": "Luxembourg", "377": "Monaco", "49": "Allemagne",
              "44": "Royaume-Uni", "34": "Espagne", "39": "Italie", "351": "Portugal", "31": "Pays-Bas", "1": "États-Unis / Canada",
              "212": "Maroc", "213": "Algérie", "216": "Tunisie", "221": "Sénégal", "225": "Côte d'Ivoire", "7": "Russie / Kazakhstan",
              "380": "Ukraine", "48": "Pologne", "90": "Turquie", "86": "Chine", "91": "Inde", "81": "Japon", "61": "Australie",
              "55": "Brésil", "52": "Mexique", "971": "Émirats arabes unis", "972": "Israël", "262": "La Réunion / Mayotte",
              "590": "Guadeloupe", "594": "Guyane", "596": "Martinique", "687": "Nouvelle-Calédonie", "689": "Polynésie française"}
TYPES_FR = {"1": "fixe (Île-de-France)", "2": "fixe (Nord-Ouest)", "3": "fixe (Nord-Est)", "4": "fixe (Sud-Est)", "5": "fixe (Sud-Ouest)",
            "6": "mobile", "7": "mobile", "8": "numéro spécial (gratuit, partagé ou surtaxé)", "9": "non géographique (box, VoIP)"}


def analyser_numero(num, pays="FR"):
    """Pays, type, opérateur d'origine et formats d'un numéro, sans connexion (libphonenumber si installée)."""
    num = num.strip()
    try:
        import phonenumbers
        from phonenumbers import carrier, geocoder, timezone as tz_
        n = phonenumbers.parse(num, pays)
        types = {0: "fixe", 1: "mobile", 2: "fixe ou mobile", 3: "numéro gratuit", 4: "numéro surtaxé", 5: "coût partagé",
                 6: "VoIP", 7: "numéro personnel", 8: "bipeur", 9: "UAN", 10: "messagerie vocale", 99: "inconnu"}
        F = phonenumbers.PhoneNumberFormat
        e164 = phonenumbers.format_number(n, F.E164)
        nat = phonenumbers.format_number(n, F.NATIONAL)
        return {"valide": phonenumbers.is_valid_number(n), "possible": phonenumbers.is_possible_number(n),
                "pays": phonenumbers.region_code_for_number(n) or "?", "indicatif": f"+{n.country_code}",
                "type": types.get(phonenumbers.number_type(n), "?"),
                "operateur_origine": carrier.name_for_number(n, "fr") or "", "zone": geocoder.description_for_number(n, "fr") or "",
                "fuseaux": list(tz_.time_zones_for_number(n)), "e164": e164,
                "international": phonenumbers.format_number(n, F.INTERNATIONAL), "national": nat,
                "variantes": variantes_numero(e164, nat, phonenumbers.format_number(n, F.INTERNATIONAL)), "moteur": "libphonenumber"}
    except ImportError:
        pass
    except Exception as err:  # noqa: BLE001  (phonenumbers.NumberParseException)
        return {"valide": False, "erreur": str(err)}
    chiffres = re.sub(r"[^\d+]", "", num)
    if chiffres.startswith("00"):
        chiffres = "+" + chiffres[2:]
    if not chiffres.startswith("+"):
        if pays == "FR" and re.fullmatch(r"0[1-9]\d{8}", chiffres):
            chiffres = "+33" + chiffres[1:]
        else:
            return {"valide": False, "erreur": "numéro sans indicatif international (+…)"}
    ind = next((k for k in sorted(INDICATIFS, key=len, reverse=True) if chiffres[1:].startswith(k)), None)
    res = {"valide": None, "pays": INDICATIFS.get(ind, "?"), "indicatif": f"+{ind}" if ind else "?", "e164": chiffres,
           "moteur": "règles simplifiées (installez python3-phonenumbers pour l'analyse complète)"}
    if ind == "33":
        reste = chiffres[3:]
        res["valide"] = len(reste) == 9
        res["type"] = TYPES_FR.get(reste[:1], "?")
        res["national"] = "0" + " ".join([reste[0]] + [reste[i:i + 2] for i in range(1, 9, 2)])
        res["international"] = "+33 " + " ".join([reste[0]] + [reste[i:i + 2] for i in range(1, 9, 2)])
    res["variantes"] = variantes_numero(chiffres, res.get("national", ""), res.get("international", ""))
    return res


def variantes_numero(e164, national, international=""):
    """Écritures courantes d'un même numéro, à rechercher entre guillemets."""
    v = {e164, e164.lstrip("+"), "00" + e164.lstrip("+"), international}
    if national:
        brut = re.sub(r"\D", "", national)
        v |= {national, brut}
        if len(brut) % 2 == 0:
            paires = re.findall(r"\d{2}", brut)
            v |= {" ".join(paires), ".".join(paires), "-".join(paires)}
    return sorted(x for x in v if x and len(x) >= 8)


def interne_numero(q, _dossier):
    r = analyser_numero(q)
    return "\n".join(f"{k} : {', '.join(v) if isinstance(v, list) else v}" for k, v in r.items())


def cmd_numero(a):
    r = analyser_numero(a.numero, a.pays)
    if r.get("erreur"):
        erreur(f"Numéro non analysable : {r['erreur']}")
    print(coul(f"Numéro {r.get('international') or r['e164']}", "1"))
    for k, lib in (("valide", "valide"), ("pays", "pays"), ("indicatif", "indicatif"), ("type", "type"),
                   ("operateur_origine", "opérateur d'origine"), ("zone", "zone"), ("e164", "format E.164"), ("national", "format national")):
        if r.get(k) not in (None, ""):
            print(f"  {lib:<20} {'oui' if r[k] is True else 'non' if r[k] is False else r[k]}")
    if r.get("fuseaux"):
        print(f"  {'fuseau(x)':<20} {', '.join(r['fuseaux'])}")
    print(f"  {'à rechercher':<20} " + " · ".join(f'"{x}"' for x in r["variantes"]))
    info(f"Analyse locale ({r['moteur']}). L'opérateur est celui d'ATTRIBUTION : le numéro a pu être porté chez un autre.")
    if a.enquete or active():
        d, _m = resoudre(a.enquete)
        journal(d, f"Numéro analysé (hors ligne) : {r['e164']} — {r.get('pays')}, {r.get('type', '?')}")
    return r


# --------------------------------------------------------------------------- 1.8 : authenticité d'une image (retouche, provenance)
MARQUES_IA = ["DALL-E", "DALL·E", "Midjourney", "Stable Diffusion", "Adobe Firefly", "Firefly", "Imagen", "Ideogram", "Leonardo",
              "NovelAI", "ComfyUI", "Automatic1111", "Bing Image Creator", "Gemini", "Grok", "Flux", "Sora", "OpenAI"]


def provenance_image(f):
    """Ce que le fichier déclare de son origine : manifeste C2PA (Content Credentials), IPTC/XMP « source numérique », logiciels, paramètres d'IA."""
    donnees = f.read_bytes()[:60_000_000]
    res = {"c2pa": False, "ia": [], "logiciels": [], "elements": [], "signature_verifiee": None}
    if b"c2pa" in donnees and (b"jumb" in donnees or b"caBX" in donnees or b"jumd" in donnees):
        res["c2pa"] = True
        res["elements"].append("manifeste C2PA (Content Credentials) présent")
        for m in re.finditer(rb"claim_generator[\x00-\x20\"':]*([A-Za-z0-9_./()+ -]{3,80})", donnees):
            res["logiciels"].append("générateur : " + m.group(1).decode("ascii", "replace").strip("\"' "))
        for act in sorted({m.decode() for m in re.findall(rb"c2pa\.(?:created|edited|opened|placed|cropped|resized|filtered|color_adjustments|converted|drawing|published|repackaged|transcoded|removed)", donnees)}):
            res["elements"].append(f"action déclarée : {act}")
    for code, lib in ((b"trainedAlgorithmicMedia", "image entièrement générée par IA (trainedAlgorithmicMedia)"),
                      (b"compositeWithTrainedAlgorithmicMedia", "image composée avec des éléments générés par IA"),
                      (b"algorithmicMedia", "image produite par algorithme"),
                      (b"compositeSynthetic", "composition synthétique")):
        if code in donnees:
            res["ia"].append(lib)
            if code == b"trainedAlgorithmicMedia":
                break
    for m in re.finditer(rb"(?:<xmp:CreatorTool>|<tiff:Software>|Software\x00)([ -~]{3,80})", donnees):
        res["logiciels"].append(m.group(1).decode("ascii", "replace").split("<")[0].strip())
    if f.suffix.lower() == ".png" and (b"tEXtparameters" in donnees or b"iTXtparameters" in donnees or b"Negative prompt" in donnees):
        res["ia"].append("paramètres de génération Stable Diffusion dans le PNG")
    texte = donnees.decode("latin-1", "replace")
    for marque in MARQUES_IA:
        if re.search(r"(?<![A-Za-z])" + re.escape(marque) + r"(?![A-Za-z])", texte):
            res["ia"].append(f"mention de « {marque} » dans les métadonnées")
    if shutil.which("c2patool") and res["c2pa"]:
        try:
            r = subprocess.run(["c2patool", str(f)], capture_output=True, text=True, timeout=60)
            res["signature_verifiee"] = r.returncode == 0 and "validation_status" not in r.stdout
            res["c2patool"] = r.stdout[:4000]
        except (OSError, subprocess.SubprocessError):
            pass
    res["ia"] = list(dict.fromkeys(res["ia"]))
    res["logiciels"] = list(dict.fromkeys(x for x in res["logiciels"] if x))[:8]
    return res


def analyse_ela(f, dest, qualite=90, gain=None):
    """Analyse du niveau d'erreur (ELA) : réenregistre en JPEG et amplifie les différences. Zones collées ou retouchées = plus claires."""
    try:
        from PIL import Image, ImageChops
    except ImportError as err:
        raise RuntimeError("Pillow absent (sudo apt install python3-pil)") from err
    import io
    im = Image.open(f).convert("RGB")
    tampon = io.BytesIO()
    im.save(tampon, "JPEG", quality=qualite)
    tampon.seek(0)
    diff = ImageChops.difference(im, Image.open(tampon))
    maxi = max(e_[1] for e_ in diff.getextrema()) or 1
    gain = gain or max(1.0, 255.0 / maxi)
    ela = diff.point(lambda p: min(255, int(p * gain)))
    dest.parent.mkdir(parents=True, exist_ok=True)
    ela.save(dest)
    g = ela.convert("L")
    hist = g.histogram()
    total = sum(hist) or 1
    claires = sum(hist[128:]) / total
    moyenne = sum(i * c for i, c in enumerate(hist)) / total
    return {"fichier": str(dest), "difference_max": maxi, "moyenne": round(moyenne, 1), "part_claire": round(claires * 100, 2),
            "jpeg": f.suffix.lower() in (".jpg", ".jpeg")}


def cmd_authenticite(a):
    d, _meta = resoudre(a.enquete)
    f = Path(a.fichier).expanduser()
    if not f.is_absolute():
        f = d / f
    if not f.is_file():
        erreur(f"Image introuvable : {f}")
    p = provenance_image(f)
    dest = d / "exports" / "authenticite" / f"{horodatage_fichier()}_{slug(f.stem)[:40]}_ela.png"
    try:
        ela = analyse_ela(f, dest, a.qualite)
    except (RuntimeError, OSError) as err:
        ela = None
        avert(f"Analyse de retouche impossible : {err}")
    print(coul(f"Authenticité de {f.name}", "1"))
    print(coul("  Provenance déclarée", "1"))
    for x in p["elements"] + p["ia"] + [f"logiciel : {x}" for x in p["logiciels"]] or ["aucune information de provenance (fréquent : les réseaux sociaux retirent les métadonnées)"]:
        print(f"    · {x}")
    if p["c2pa"]:
        print("    " + ("signature C2PA vérifiée (c2patool)" if p["signature_verifiee"] else
                        "signature C2PA NON vérifiée" + ("" if shutil.which("c2patool") else " (c2patool absent : contenu lu, authenticité du manifeste non contrôlée)")))
    if ela:
        print(coul("  Analyse du niveau d'erreur (ELA)", "1"))
        print(f"    image : {ela['fichier']}\n    différence maximale {ela['difference_max']}, part de zones claires {ela['part_claire']} %")
        if not ela["jpeg"]:
            info("Image non JPEG : l'ELA est peu parlante (elle sert surtout aux photos JPEG).")
        info("Lecture : une zone nettement plus claire que le reste, avec des bords francs, a pu être collée ou retouchée. "
             "Textes, contours nets et zones très détaillées sont naturellement plus clairs. Indice, jamais preuve.")
    journal(d, f"Authenticité de {f.name} : C2PA {'oui' if p['c2pa'] else 'non'}, IA déclarée {'oui' if p['ia'] else 'non'}"
            + (f", ELA `{Path(ela['fichier']).relative_to(d)}`" if ela else ""))
    return {"provenance": p, "ela": ela}


# --------------------------------------------------------------------------- 1.8 : météo historique (Open-Meteo, via le VPN)
CODES_METEO = {0: "ciel dégagé", 1: "peu nuageux", 2: "partiellement nuageux", 3: "couvert", 45: "brouillard", 48: "brouillard givrant",
               51: "bruine légère", 53: "bruine", 55: "bruine forte", 61: "pluie faible", 63: "pluie", 65: "forte pluie",
               66: "pluie verglaçante", 67: "forte pluie verglaçante", 71: "neige faible", 73: "neige", 75: "forte neige",
               77: "grains de neige", 80: "averses faibles", 81: "averses", 82: "fortes averses", 85: "averses de neige",
               86: "fortes averses de neige", 95: "orage", 96: "orage avec grêle", 99: "orage avec forte grêle"}


def meteo_historique(lat, lon, jour):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "start_date": jour, "end_date": jour, "timezone": "auto",
                                "hourly": "temperature_2m,precipitation,rain,snowfall,cloud_cover,wind_speed_10m,weather_code",
                                "daily": "sunrise,sunset"})
    return _http_json("https://archive-api.open-meteo.com/v1/archive?" + q, timeout=60)


def table_meteo(data):
    h = data.get("hourly") or {}
    lignes = []
    for i, t in enumerate(h.get("time") or []):
        lignes.append({"heure": t[11:16], "temperature": h["temperature_2m"][i], "precipitations": h["precipitation"][i],
                       "neige": h["snowfall"][i], "nuages": h["cloud_cover"][i], "vent": h["wind_speed_10m"][i],
                       "temps": CODES_METEO.get(h["weather_code"][i], str(h["weather_code"][i]))})
    jour = data.get("daily") or {}
    return {"fuseau": data.get("timezone"), "lever": (jour.get("sunrise") or [""])[0][11:16],
            "coucher": (jour.get("sunset") or [""])[0][11:16], "heures": lignes}


def cmd_meteo(a):
    meta = None
    if a.enquete or active():
        _d, meta = resoudre(a.enquete)
    verifier_reseau(meta or {}, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    try:
        dt.date.fromisoformat(a.date)
    except ValueError:
        erreur("Date : AAAA-MM-JJ")
    try:
        t = table_meteo(meteo_historique(a.lat, a.lon, a.date))
    except (urllib.error.URLError, OSError, ValueError, KeyError) as err:
        erreur(f"Service météo injoignable : {err}")
    print(coul(f"Météo du {a.date} à {a.lat}, {a.lon} (heure locale {t['fuseau']}) — lever {t['lever']}, coucher {t['coucher']}", "1"))
    for x in t["heures"]:
        marque = a.heure and x["heure"][:2] == a.heure[:2]
        ligne = (f"  {x['heure']}  {x['temperature']:>5} °C  {x['precipitations']:>4} mm  nuages {x['nuages']:>3} %  "
                 f"vent {x['vent']:>4} km/h  {x['temps']}")
        print(coul(ligne, "1;33") if marque else ligne)
    info("Réanalyse Open-Meteo (ERA5, maille d'environ 10 à 25 km) : une averse très locale peut ne pas apparaître.")
    if meta:
        d, _m = resoudre(a.enquete)
        journal(d, f"Météo historique consultée : {a.lat}, {a.lon} le {a.date}")
    return t


# --------------------------------------------------------------------------- 1.8 : fuseau probable (profil horaire)
def fuseau_probable(heures):
    """Suppose que les heures sont en UTC et que la cible dort vers 1 h–7 h locales : creux d'activité de 6 h → décalage."""
    n = sum(heures)
    if n < 12:
        return {"fiable": False, "n": n, "texte": f"trop peu d'événements horodatés ({n}, 12 au moins)"}
    sommes = [sum(heures[(s + k) % 24] for k in range(6)) for s in range(24)]
    meilleur = min(sommes)
    # plusieurs fenêtres aussi calmes : on prend le milieu de la plus longue suite (nuit la plus probable)
    suites, cour = [], []
    for s in list(range(24)) * 2:
        if sommes[s] == meilleur:
            cour.append(s)
        else:
            if cour:
                suites.append(cour)
            cour = []
    suites.append(cour)
    plus_longue = max(suites, key=len)[:24] or [sommes.index(meilleur)]
    debut = plus_longue[len(plus_longue) // 2] % 24
    centre_utc = (debut + 3) % 24          # milieu du creux, en heure saisie
    decalage = (4 - centre_utc + 12) % 24 - 12   # le milieu de la nuit locale est supposé vers 4 h
    part_creux = meilleur / n
    return {"fiable": part_creux <= 0.1, "n": n, "decalage": decalage, "creux": f"{debut:02d} h–{(debut + 6) % 24:02d} h",
            "texte": f"creux d'activité {debut:02d} h–{(debut + 6) % 24:02d} h (heures saisies) : si elles sont en UTC, "
                     f"cohérent avec UTC{decalage - 1:+d} à UTC{decalage + 1:+d}"
                     + ("" if part_creux <= 0.1 else " — creux peu marqué, indice faible")}


# --------------------------------------------------------------------------- 1.8 : annexe de reproductibilité
def reproductibilite(d):
    """Chaque outil lancé (commande, date, code retour, bac à sable) et sa version connue."""
    versions = {r["nom"]: r.get("detail", "") for r in (lire_sante() or {}).get("resultats", [])}
    lignes = []
    for f in sorted((d / "exports" / "scans").glob("*/*.txt")) if (d / "exports" / "scans").is_dir() else []:
        try:
            tete = f.read_text(encoding="utf-8", errors="replace")[:1500].splitlines()[:2]
        except OSError:
            continue
        if not tete or not tete[0].startswith("# "):
            continue
        integre = "(intégré)" in tete[0]
        commande = tete[0][2:]
        m = re.search(r"début (\S+ \S+(?: UTC)?)", "\n".join(tete))
        code = re.search(r"code retour (-?\d+)", "\n".join(tete))
        sab = re.search(r"bac à sable : (\w+)", "\n".join(tete))
        outil = f.stem
        lignes.append({"date": m.group(1) if m else "", "outil": outil, "version": "Kitsune " + VERSION if integre else versions.get(outil, ""),
                       "commande": commande, "code": code.group(1) if code else ("0" if integre else ""),
                       "bac_a_sable": sab.group(1) if sab else ("—" if integre else ""), "resultat": str(f.relative_to(d))})
    jr = (d / "journal.md").read_text(encoding="utf-8") if (d / "journal.md").is_file() else ""
    autres = [l.strip("- ").strip().replace("`", "") for l in jr.splitlines()
              if re.search(r"(Capture|Historique|Lien déplié|Empreinte d'icône|Météo|Identifiant daté|Horodatage|Traduction|Métadonnées des documents|Identifiants publicitaires|Authenticité)", l)]
    return {"kitsune": VERSION, "outils": lignes, "autres": autres[-200:]}


def section_reproductibilite(d, e, t):
    r = reproductibilite(d)
    if not r["outils"] and not r["autres"]:
        return ""
    lignes = "".join(f"<tr><td>{e(x['date'])}</td><td><b>{e(x['outil'])}</b><br><span class='meta'>{e(x['version'])}</span></td>"
                     f"<td><code>{e(x['commande'])}</code></td><td>{e(x['code'])}</td><td>{e(x['bac_a_sable'])}</td></tr>" for x in r["outils"])
    return (f"<h2>{t('Annexe — reproductibilité')}</h2><p class='meta'>{t('Outils lancés, commande exacte, date, code retour et version : un autre analyste peut refaire le même chemin. Kitsune')} {e(r['kitsune'])}.</p>"
            + (f"<table><thead><tr><th>{t('Date')}</th><th>{t('Outil (version)')}</th><th>{t('Commande')}</th><th>{t('Code')}</th><th>{t('Bac à sable')}</th></tr></thead><tbody>{lignes}</tbody></table>" if lignes else "")
            + (f"<h3>{t('Autres opérations')}</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in r["autres"]) + "</ul>" if r["autres"] else ""))


# --------------------------------------------------------------------------- 1.8 : import (CSV, KML, GPX) et export de cartes (KML, GPX)
def lire_points_geo(f):
    """[(nom, lat, lon, description)] d'un fichier KML ou GPX."""
    import xml.etree.ElementTree as ET
    racine_ = ET.parse(f).getroot()
    pts = []
    loc = lambda el: el.tag.split("}")[-1]  # noqa: E731
    if f.suffix.lower() == ".gpx":
        for el in racine_.iter():
            if loc(el) in ("wpt", "trkpt", "rtept"):
                nom = next((c.text for c in el if loc(c) == "name" and c.text), "")
                desc = next((c.text for c in el if loc(c) in ("desc", "cmt") and c.text), "")
                pts.append((nom, float(el.get("lat")), float(el.get("lon")), desc))
    else:
        for pm in racine_.iter():
            if loc(pm) != "Placemark":
                continue
            nom = next((c.text for c in pm.iter() if loc(c) == "name" and c.text), "")
            desc = next((c.text for c in pm.iter() if loc(c) == "description" and c.text), "")
            for c in pm.iter():
                if loc(c) == "coordinates" and c.text:
                    for triplet in c.text.split()[:1]:
                        lon, lat = (float(x) for x in triplet.split(",")[:2])
                        pts.append((nom, lat, lon, desc))
    return pts


def cmd_importer(a):
    d, _meta = resoudre(a.enquete)
    f = Path(a.fichier).expanduser()
    if not f.is_file():
        erreur(f"Fichier introuvable : {f}")
    n = 0
    if f.suffix.lower() in (".kml", ".gpx"):
        try:
            pts = lire_points_geo(f)
        except Exception as err:  # noqa: BLE001
            erreur(f"Fichier illisible : {err}")
        for nom, lat, lon, desc in pts[: a.limite]:
            _s, nouveau = ajouter_selecteur(d, "coordonnees", f"{lat:.6f}, {lon:.6f}", source=f"import {f.name}",
                                            lie_a=a.lien or "", note=" — ".join(x for x in (nom, (desc or "")[:200]) if x))
            n += bool(nouveau)
        if len(pts) > a.limite:
            avert(f"{len(pts)} points dans le fichier : seuls les {a.limite} premiers sont importés (--limite).")
    elif f.suffix.lower() in (".csv", ".tsv", ".txt"):
        texte = f.read_text(encoding="utf-8-sig", errors="replace")
        dialecte = csv.Sniffer().sniff(texte[:4000], delimiters=",;\t") if texte.strip() else csv.excel
        lignes = list(csv.DictReader(texte.splitlines(), dialect=dialecte))
        if not lignes or not {"type", "valeur"} <= {k.strip().lower() for k in lignes[0]}:
            erreur("Le CSV doit avoir au moins les colonnes « type » et « valeur » (et si besoin source, lie_a, note).")
        for l in lignes:
            l = {k.strip().lower(): (v or "").strip() for k, v in l.items() if k}
            t_ = l.get("type", "autre").lower()
            if not l.get("valeur"):
                continue
            _s, nouveau = ajouter_selecteur(d, t_ if t_ in SEL_TYPES else "autre", l["valeur"], source=l.get("source") or f"import {f.name}",
                                            lie_a=l.get("lie_a", ""), note=l.get("note", ""))
            n += bool(nouveau)
    else:
        erreur("Formats acceptés : CSV (colonnes type, valeur…), KML, GPX.")
    copie = d / "preuves" / f"{horodatage_fichier()}_{f.name}"
    shutil.copy2(f, copie)
    enregistrer_preuve(d, copie, source=str(f), note="fichier importé")
    journal(d, f"Import de {f.name} : {n} piste(s) ajoutée(s)")
    ok(f"{n} piste(s) ajoutée(s) depuis {f.name} (le fichier est versé aux preuves).")


def exporter_carte(d, meta, fmt):
    e = html.escape
    pts = points_carte(d)
    dest = d / "exports" / "echanges"
    dest.mkdir(parents=True, exist_ok=True)
    f = dest / f"{horodatage_fichier()}_{meta['slug']}.{fmt}"
    if fmt == "kml":
        corps = "".join(f"<Placemark><name>{e(p['id'])}</name><description>{e((p['note'] or '') + ' — ' + (p['source'] or ''))}</description>"
                        f"<Point><coordinates>{p['lon']},{p['lat']},0</coordinates></Point></Placemark>\n" for p in pts)
        f.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>{e(meta["nom"])}</name>\n'
                     f"{corps}</Document></kml>\n", encoding="utf-8")
    else:
        corps = "".join(f'<wpt lat="{p["lat"]}" lon="{p["lon"]}"><name>{e(p["id"])}</name><desc>{e((p["note"] or "") + " — " + (p["source"] or ""))}</desc></wpt>\n'
                        for p in pts)
        f.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="Kitsune" xmlns="http://www.topografix.com/GPX/1/1">\n'
                     f"<metadata><name>{e(meta['nom'])}</name></metadata>\n{corps}</gpx>\n", encoding="utf-8")
    return f, len(pts)


# --------------------------------------------------------------------------- 1.8 : sauvegarde automatique (chiffrée pour votre clé)
FICHIER_CLE_SECOURS = "kitsune-cle-de-secours.asc.gpg"


def config_sauvegarde_auto():
    return CFG.get("sauvegarde_auto") or {}


def ecrire_sauvegarde_cle(slugs, sortie, empreinte):
    elements = contenu_sauvegarde(slugs, avec_repertoires=True)
    if not elements:
        raise RuntimeError("rien à sauvegarder")
    tmp = sortie.with_suffix(".tmp")

    def filtre(ti):
        return None if set(Path(ti.name).parts) & IGNORER_SAUVEGARDE else ti
    p = subprocess.Popen(["gpg", "--homedir", str(gnupg_kitsune()), "--batch", "--yes", "--trust-model", "always", "--encrypt",
                          "-r", empreinte, "--compress-algo", "none", "--output", str(tmp)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=p.stdin, mode="w|gz") as t:
            for chemin, nom in elements:
                t.add(chemin, arcname=nom, filter=filtre)
        p.stdin.close()
    except BrokenPipeError:
        pass
    if p.wait() != 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(p.stderr.read().decode(errors="replace").strip()[-300:])
    tmp.replace(sortie)
    empreinte_f = sha256_fichier(sortie)
    Path(str(sortie) + ".sha256").write_text(f"{empreinte_f}  {sortie.name}\n", encoding="utf-8")
    return empreinte_f


def sauvegarde_auto_si_due(forcer=False):
    c = config_sauvegarde_auto()
    if not c.get("vers"):
        return None
    dest = Path(c["vers"]).expanduser()
    if not dest.is_dir():
        return None                     # support non branché : on réessaiera
    derniere = charger_json(FICHIER_SAUVEGARDE, {}) or {}
    try:
        age = (maintenant() - dt.datetime.strptime(derniere.get("date", ""), "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=dt.timezone.utc)).days
    except ValueError:
        age = 9999
    if age < int(c.get("jours") or 7) and not forcer:
        return None
    slugs = sorted({f.parent.name for f in racine().glob("*/enquete.json")} | {x["slug"] for x in index_coffres()} - {PERSONAS, CLES})
    sortie = dest / f"kitsune-sauvegarde-auto-{horodatage_fichier()}.tar.gpg"
    h_ = ecrire_sauvegarde_cle(slugs, sortie, c["empreinte"])
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    FICHIER_SAUVEGARDE.write_text(json.dumps({"date": horodatage(), "fichier": str(sortie), "enquetes": slugs, "auto": True},
                                             ensure_ascii=False), encoding="utf-8")
    garder = int(c.get("garder") or 4)
    anciennes = sorted(dest.glob("kitsune-sauvegarde-auto-*.tar.gpg"))[:-garder]
    for x in anciennes:
        x.unlink(missing_ok=True)
        Path(str(x) + ".sha256").unlink(missing_ok=True)
    notifier("Kitsune : sauvegarde automatique faite", f"{sortie.name} ({len(slugs)} enquête(s))")
    return sortie, h_


def cmd_sauvegarde_auto(a):
    c = config_sauvegarde_auto()
    if a.action == "activer":
        if not a.vers:
            erreur("Usage : enquete sauvegarde-auto activer --vers /media/osint/CLE [--jours 7]")
        dest = Path(a.vers).expanduser()
        if not dest.is_dir():
            erreur(f"Dossier introuvable : {dest} (branchez le support)")
        if not cle_signature():
            creer_cle_signature("Analyste OSINT")
        cle = assurer_sous_cle_chiffrement()
        info("Les sauvegardes automatiques sont chiffrées pour VOTRE clé Kitsune : aucun mot de passe à taper à chaque fois.\n"
             "     Pour les restaurer sur un autre poste, il faut cette clé : une copie protégée par un mot de passe est écrite sur le support.")
        mdp = lire_mdp(a, confirmer=True)
        if len(mdp) < 10:
            erreur("Mot de passe trop court (10 caractères minimum).")
        secrete = _gpg(["--export-secret-keys", "--armor", cle["empreinte"]]).stdout
        if "PRIVATE KEY" not in secrete:
            erreur("Export de la clé impossible.")
        p = _gpg_symetrique(["--symmetric", "--cipher-algo", "AES256", "--output", str(dest / FICHIER_CLE_SECOURS)], mdp, entree_flux=True)
        p.stdin.write(secrete.encode())
        p.stdin.close()
        if p.wait() != 0:
            erreur("Écriture de la clé de secours impossible.")
        cfg = charger_json(FICHIER_CONFIG_UTIL, {})
        cfg["sauvegarde_auto"] = {"vers": str(dest), "jours": a.jours, "garder": a.garder, "empreinte": cle["empreinte"]}
        FICHIER_CONFIG_UTIL.parent.mkdir(parents=True, exist_ok=True)
        FICHIER_CONFIG_UTIL.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        CFG["sauvegarde_auto"] = cfg["sauvegarde_auto"]
        ok(f"Sauvegarde automatique activée : tous les {a.jours} jours vers {dest}, dès que le support est branché ({a.garder} gardées).")
        ok(f"Clé de secours : {dest / FICHIER_CLE_SECOURS} — gardez aussi le mot de passe dans KeePassXC.")
        r = sauvegarde_auto_si_due(forcer=True)
        if r:
            ok(f"Première sauvegarde : {r[0]}")
        return
    if a.action == "desactiver":
        cfg = charger_json(FICHIER_CONFIG_UTIL, {})
        cfg.pop("sauvegarde_auto", None)
        FICHIER_CONFIG_UTIL.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        return ok("Sauvegarde automatique désactivée (les sauvegardes existantes sont conservées).")
    if a.action == "lancer":
        try:
            r = sauvegarde_auto_si_due(forcer=True)
        except RuntimeError as err:
            erreur(f"Sauvegarde impossible : {err}")
        return ok(f"Sauvegarde : {r[0]}") if r else avert("Support absent ou sauvegarde automatique non activée.")
    if not c:
        return info("Sauvegarde automatique non activée : enquete sauvegarde-auto activer --vers /media/osint/CLE")
    derniere = charger_json(FICHIER_SAUVEGARDE, {}) or {}
    print(f"Sauvegarde automatique : tous les {c.get('jours')} jours vers {c.get('vers')} "
          f"({'branché' if Path(c['vers']).is_dir() else 'support absent'}) ; dernière : {derniere.get('date', 'jamais')}")


def type_chiffrement(f):
    """'cle' (chiffré pour une clé publique) ou 'mdp' (mot de passe), d'après le premier paquet OpenPGP."""
    b = f.read_bytes()[:1]
    if not b:
        return "mdp"
    o = b[0]
    tag = (o & 0x3F) if o & 0x40 else ((o >> 2) & 0x0F)
    return "cle" if tag == 1 else "mdp"
