# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — dater, historique Wayback, photos de profil, déplier
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- 1.7 : dater un identifiant (hors ligne)
_B64_IG = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
_B32_TID = "234567abcdefghijklmnopqrstuvwxyz"
# plateforme : (nom, conversion identifiant numérique → millisecondes Unix, date des premiers identifiants de ce format)
DECODEURS_ID = {
    "x": ("X / Twitter", lambda n: (n >> 22) + 1288834974657, "2010-11-04"),
    "discord": ("Discord", lambda n: (n >> 22) + 1420070400000, "2015-01-01"),
    "tiktok": ("TikTok", lambda n: (n >> 32) * 1000, "2016-06-01"),
    "instagram": ("Instagram", lambda n: (n >> 23) + 1314220021721, "2011-08-24"),
    "mastodon": ("Mastodon", lambda n: n >> 16, "2016-03-01"),
    "linkedin": ("LinkedIn", lambda n: n >> 22, "2008-01-01"),
}
NOTES_ID = {
    "x": "date de publication du message, ou de création du compte pour les comptes créés depuis fin 2013",
    "discord": "date de création du compte, du serveur, du salon ou du message selon l'identifiant",
    "tiktok": "date de publication de la vidéo (ou de création du compte)",
    "instagram": "date de publication de la publication",
    "mastodon": "date de publication du message (identifiants Mastodon récents uniquement)",
    "linkedin": "date de publication du post",
    "bluesky": "date de publication du post",
}


def _shortcode_instagram(code):
    n = 0
    for ch in code[:11]:
        if ch not in _B64_IG:
            raise ValueError("code Instagram invalide")
        n = n * 64 + _B64_IG.index(ch)
    return n


def identifiant_de_lien(v):
    """(plateforme ou None, identifiant) extrait d'un lien ou d'une valeur brute."""
    v = v.strip()
    u = urllib.parse.urlsplit(v if "://" in v else ("https://" + v if "/" in v and "." in v.split("/")[0] else v))
    hote = (u.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    chemin = u.path or ""
    m = re.search(r"urn:li:(?:activity|ugcPost|share):(\d{18,20})|(?:activity|ugcPost|share)[-:](\d{18,20})", v)
    if m:
        return "linkedin", m.group(1) or m.group(2)
    if hote in ("x.com", "twitter.com", "mobile.twitter.com"):
        m = re.search(r"/status(?:es)?/(\d{5,20})", chemin)
        if m:
            return "x", m.group(1)
    if hote.endswith("discord.com") or hote.endswith("discordapp.com"):
        nums = re.findall(r"\d{16,20}", chemin)
        if nums:
            return "discord", nums[-1]
    if hote.endswith("tiktok.com"):
        m = re.search(r"/(?:video|photo)/(\d{15,20})", chemin)
        if m:
            return "tiktok", m.group(1)
    if hote.endswith("instagram.com"):
        m = re.search(r"/(?:p|reel|reels|tv)/([A-Za-z0-9_-]{5,})", chemin)
        if m:
            return "instagram", m.group(1)
    if hote == "bsky.app":
        m = re.search(r"/post/([2-7a-z]{13})", chemin)
        if m:
            return "bluesky", m.group(1)
    m = re.search(r"/@[\w.]+(?:@[\w.-]+)?/(\d{15,19})$", chemin)
    if hote and m:
        return "mastodon", m.group(1)
    if re.fullmatch(r"[2-7a-z]{13}", v):
        return "bluesky", v
    return None, v


def dater_identifiant(valeur, plateforme=None):
    """Dates possibles d'un identifiant ou d'un lien (calcul local, rien n'est envoyé)."""
    p_lien, ident = identifiant_de_lien(valeur)
    plateforme = plateforme or p_lien
    maintenant_ = maintenant()
    res = []

    def ajouter(p, ms_or_dt):
        quand = ms_or_dt if isinstance(ms_or_dt, dt.datetime) else dt.datetime.fromtimestamp(ms_or_dt / 1000, dt.timezone.utc)
        debut = dt.datetime.fromisoformat(DECODEURS_ID.get(p, ("", None, "2023-01-01"))[2]).replace(tzinfo=dt.timezone.utc)
        if p == "bluesky":
            debut = dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc)
        if debut <= quand <= maintenant_ + dt.timedelta(days=1):
            res.append({"plateforme": p, "nom": DECODEURS_ID.get(p, ("Bluesky",))[0], "identifiant": ident,
                        "date_utc": quand.strftime("%Y-%m-%d %H:%M:%S"), "note": NOTES_ID.get(p, "")})

    try:
        if plateforme == "bluesky":
            n = 0
            for ch in ident:
                n = n * 32 + _B32_TID.index(ch)
            ajouter("bluesky", dt.datetime.fromtimestamp((n >> 10) / 1e6, dt.timezone.utc))
        elif plateforme == "instagram" and not ident.isdigit():
            ajouter("instagram", DECODEURS_ID["instagram"][1](_shortcode_instagram(ident)))
        elif plateforme in DECODEURS_ID:
            ajouter(plateforme, DECODEURS_ID[plateforme][1](int(ident)))
        elif ident.isdigit() and 15 <= len(ident) <= 20:
            for p, (_n, f, _d) in DECODEURS_ID.items():
                ajouter(p, f(int(ident)))
    except (ValueError, OverflowError, OSError):
        pass
    return res


def cmd_dater(a):
    res = dater_identifiant(a.valeur, a.plateforme)
    if not res:
        erreur("Aucune date plausible : identifiant non reconnu (X, Discord, TikTok, Instagram, Mastodon, LinkedIn, Bluesky).")
    if len(res) > 1:
        info("Identifiant numérique sans lien : plusieurs plateformes possibles. Précisez avec --plateforme ou donnez le lien.")
    for r in res:
        print(f"  {r['nom']:<12} {r['date_utc']} UTC   {coul(r['note'], '2')}")
    if a.ajouter is not None:
        if len(res) > 1:
            erreur("Plusieurs plateformes possibles : précisez --plateforme avant d'ajouter à la chronologie.")
        d, _meta = resoudre(a.enquete)
        r = res[0]
        texte = a.ajouter or f"{r['nom']} : {r['identifiant']} ({r['note']})"
        lignes = lire_csv(d / "chronologie.csv")
        lignes.append({"date": r["date_utc"][:16], "evenement": texte,
                       "source": f"{a.valeur} — date calculée à partir de l'identifiant (Kitsune)"})
        lignes.sort(key=lambda x: x["date"])
        ecrire_csv(d / "chronologie.csv", ["date", "evenement", "source"], lignes)
        journal(d, f"Identifiant daté : {a.valeur} → {r['date_utc']} UTC ({r['nom']})")
        ok("Ajouté à la chronologie (heure UTC).")


# --------------------------------------------------------------------------- 1.7 : historique d'une page (Wayback Machine)
def wayback_versions(url, limite=3000):
    q = urllib.parse.urlencode({"url": url, "output": "json", "fl": "timestamp,original,statuscode,digest,mimetype",
                                "collapse": "digest", "limit": limite})
    data = _http_json("https://web.archive.org/cdx/search/cdx?" + q, timeout=120)
    return [dict(zip(data[0], r)) for r in data[1:]] if data else []


def wayback_pages(domaine, limite=5000):
    q = urllib.parse.urlencode({"url": domaine, "matchType": "domain", "output": "json", "fl": "original,timestamp",
                                "collapse": "urlkey", "limit": limite})
    data = _http_json("https://web.archive.org/cdx/search/cdx?" + q, timeout=180)
    return [dict(zip(data[0], r)) for r in data[1:]] if data else []


def _date_wb(ts):
    return f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]} {ts[8:10]}:{ts[10:12]}" if len(ts) >= 12 else ts


def wayback_contenu(url, ts):
    req = urllib.request.Request(f"https://web.archive.org/web/{ts}id_/{url}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        reel = re.search(r"/web/(\d{14})", r.geturl())
        return (reel.group(1) if reel else ts), r.read(8 * 1024 * 1024).decode("utf-8", "replace")


def comparer_textes(a_txt, b_txt, titre_a, titre_b):
    import difflib
    return difflib.HtmlDiff(wrapcolumn=100).make_file(a_txt.splitlines(), b_txt.splitlines(), titre_a, titre_b,
                                                      context=True, numlines=2)


def cmd_historique(a):
    d, meta = resoudre(a.enquete)
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    cible = a.valeur.strip()
    est_domaine = "://" not in cible and "/" not in cible
    url = cible if not est_domaine else cible + "/"
    dossier = d / "exports" / "historique" / f"{horodatage_fichier()}_{slug(cible)[:50] or 'page'}"
    dossier.mkdir(parents=True)
    if a.comparer:
        ts1, ts2 = (re.sub(r"\D", "", x)[:14] for x in a.comparer)
        if not ts1 or not ts2:
            erreur("--comparer AAAAMMJJ AAAAMMJJ (ex. 2019 2024 ou 20190101 20240601)")
        info("Récupération des deux versions archivées…")
        try:
            r1, c1 = wayback_contenu(url, ts1)
            r2, c2 = wayback_contenu(url, ts2)
        except (urllib.error.URLError, OSError) as err:
            erreur(f"Wayback Machine injoignable : {err}")
        versions = []
        for r, c in ((r1, c1), (r2, c2)):
            f = dossier / f"version_{r}.html"
            f.write_text(c, encoding="utf-8")
            enregistrer_preuve(d, f, source=f"https://web.archive.org/web/{r}/{url}", note=f"version archivée du {_date_wb(r)}")
            versions.append((r, texte_visible(c)))
        diff = dossier / f"differences_{r1}_{r2}.html"
        diff.write_text(comparer_textes(versions[0][1], versions[1][1], f"{url} — {_date_wb(r1)}", f"{url} — {_date_wb(r2)}"),
                        encoding="utf-8")
        enregistrer_preuve(d, diff, source=url, note=f"différences entre les versions archivées {_date_wb(r1)} et {_date_wb(r2)}")
        journal(d, f"Historique : versions {_date_wb(r1)} et {_date_wb(r2)} de {url} comparées")
        ok(f"Versions réellement archivées : {_date_wb(r1)} et {_date_wb(r2)}")
        ok(f"Différences : {diff}")
        return
    info(f"Interrogation de la Wayback Machine (Internet Archive) pour {url}…")
    try:
        vs = wayback_versions(url)
    except (urllib.error.URLError, OSError, ValueError) as err:
        erreur(f"Wayback Machine injoignable : {err}")
    lignes = [f"{_date_wb(v['timestamp'])}  {v['statuscode']:>3}  https://web.archive.org/web/{v['timestamp']}/{v['original']}"
              for v in vs]
    (dossier / "versions.txt").write_text(f"Versions distinctes archivées de {url} ({len(vs)})\n\n" + "\n".join(lignes) + "\n",
                                          encoding="utf-8")
    print(coul(f"Historique de {url}", "1"))
    if vs:
        print(f"  {len(vs)} version(s) distincte(s), de {_date_wb(vs[0]['timestamp'])} à {_date_wb(vs[-1]['timestamp'])}")
        for l in (lignes[:5] + (["  …"] if len(lignes) > 10 else []) + lignes[-5:] if len(lignes) > 10 else lignes):
            print("   " + l)
        info(f"Comparer deux versions : enquete historique {cible} --comparer {vs[0]['timestamp'][:8]} {vs[-1]['timestamp'][:8]}")
    else:
        avert("Aucune version archivée.")
    if est_domaine:
        try:
            pages = wayback_pages(cible)
            (dossier / "pages-archivees.txt").write_text("\n".join(f"{_date_wb(p['timestamp'])}  {p['original']}" for p in pages) + "\n",
                                                        encoding="utf-8")
            ok(f"{len(pages)} adresse(s) du domaine connues des archives : pages-archivees.txt (anciennes pages, fichiers oubliés…)")
        except (urllib.error.URLError, OSError, ValueError) as err:
            avert(f"Liste des pages du domaine indisponible : {err}")
    journal(d, f"Historique Wayback de {url} : {len(vs)} version(s) — `{dossier.relative_to(d)}`")
    ok(f"Résultats : {dossier}")


# --------------------------------------------------------------------------- 1.7 : même photo de profil
RE_IMG_META = [
    re.compile(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src|:url)?["\'][^>]*?content=["\']([^"\']+)', re.I),
    re.compile(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*?(?:property|name)=["\'](?:og:image|twitter:image)(?::src|:url)?["\']', re.I),
]
RE_IMG_AVATAR = [
    re.compile(r'<img[^>]+(?:class|alt|id|data-testid)=["\'][^"\']*(?:avatar|profile|profil)[^"\']*["\'][^>]*?\ssrc=["\']([^"\']+)', re.I),
    re.compile(r'<img[^>]+\ssrc=["\']([^"\']+)["\'][^>]*?(?:class|alt|id|data-testid)=["\'][^"\']*(?:avatar|profile|profil)', re.I),
]


def avatars_candidats(d):
    """(adresse de la page, adresse de l'image de profil) repérées dans les pages capturées de l'enquête."""
    vus, res = set(), []
    for f in sorted((d / "captures").rglob("*.htm*")):
        try:
            t = f.read_text(encoding="utf-8", errors="replace")[:3_000_000]
        except OSError:
            continue
        m = re.search(r"adresse : (\S+)", t[:600])
        page = m.group(1) if m else ""
        img = None
        for rx in RE_IMG_META + RE_IMG_AVATAR:
            m = rx.search(t)
            if m:
                img = html.unescape(m.group(1))
                break
        if not img:
            continue
        img = urllib.parse.urljoin(page, img) if page else img
        if not img.startswith(("http://", "https://")) or (page, img) in vus:
            continue
        vus.add((page, img))
        res.append({"page": page, "image": img, "capture": str(f.relative_to(d))})
    return res


def comparer_avatars(dossiers, seuil=10):
    elems = []
    for d in dossiers:
        index = charger_json(d / "captures" / "avatars" / "index.json", {})
        for nom, info_ in index.items():
            f = d / "captures" / "avatars" / nom
            h = empreinte_image(f) if f.is_file() else None
            if h is not None:
                elems.append({"enquete": d.name, "fichier": f"captures/avatars/{nom}", "page": info_.get("page", ""), "h": h})
    paires = []
    for i in range(len(elems)):
        for j in range(i + 1, len(elems)):
            a_, b_ = elems[i], elems[j]
            if a_["page"] and a_["page"] == b_["page"]:
                continue
            dist = bin(a_["h"] ^ b_["h"]).count("1")
            if dist <= seuil:
                paires.append({"distance": dist, "a": {k: a_[k] for k in ("enquete", "fichier", "page")},
                               "b": {k: b_[k] for k in ("enquete", "fichier", "page")}})
    return sorted(paires, key=lambda p: p["distance"]), len(elems)


def cmd_avatars(a):
    d, meta = resoudre(a.enquete)
    cands = avatars_candidats(d)
    dest = d / "captures" / "avatars"
    index = charger_json(dest / "index.json", {})
    connues = {v.get("image") for v in index.values()}
    nouvelles = [c for c in cands if c["image"] not in connues]
    if nouvelles and not a.sans_telechargement:
        verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
        dest.mkdir(parents=True, exist_ok=True)
        for c in nouvelles:
            try:
                req = urllib.request.Request(c["image"], headers={"User-Agent": UA, "Referer": c["page"] or c["image"]})
                with urllib.request.urlopen(req, timeout=30) as r:
                    donnees = r.read(10 * 1024 * 1024)
                    typ = r.headers.get_content_type()
            except (urllib.error.URLError, OSError, ValueError) as err:
                avert(f"Image de profil non récupérée ({c['image'][:80]}) : {err}")
                continue
            ext = {"image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}.get(typ, ".jpg")
            hote = (urllib.parse.urlsplit(c["page"]).hostname or "page").removeprefix("www.")
            nom = f"{slug(hote)[:30]}_{hashlib.sha256(c['image'].encode()).hexdigest()[:10]}{ext}"
            (dest / nom).write_bytes(donnees)
            enregistrer_preuve(d, dest / nom, source=c["image"], note=f"image de profil de {c['page'] or '?'}")
            index[nom] = {"page": c["page"], "image": c["image"], "date": horodatage()}
        (dest / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    dossiers = sorted(f.parent for f in racine().glob("*/enquete.json")) if a.toutes else [d]
    try:
        paires, n = comparer_avatars(dossiers, a.seuil)
    except RuntimeError as err:
        erreur(str(err))
    print(coul(f"Images de profil : {len(cands)} repérée(s) dans les pages capturées, {n} comparée(s)", "1"))
    for p in paires:
        print(f"  distance {p['distance']:<3} {p['a']['page'] or p['a']['fichier']}  ↔  {p['b']['page'] or p['b']['fichier']}"
              + (f"  [{p['b']['enquete']}]" if p['b']['enquete'] != d.name else ""))
    if paires:
        journal(d, f"Même photo de profil : {len(paires)} paire(s) de comptes")
        info("Même photo de profil = indice fort que les comptes sont liés, pas une preuve : une photo peut être reprise par un tiers.")
    elif n:
        ok("Aucune photo de profil commune.")
    else:
        info("Visitez d'abord les profils dans le navigateur de l'enquête (capture automatique), puis relancez.")


# --------------------------------------------------------------------------- 1.7 : déplier un lien sans l'ouvrir
ENVELOPPES = [
    (r"(^|\.)google\.[a-z.]+$", ("q", "url")), (r"^l[m]?\.facebook\.com$", ("u",)), (r"^l\.instagram\.com$", ("u",)),
    (r"safelinks\.protection\.outlook\.com$", ("url",)), (r"(^|\.)youtube\.com$", ("q",)), (r"^out\.reddit\.com$", ("url",)),
    (r"^slack-redir\.net$", ("url",)), (r"(^|\.)linkedin\.com$", ("url",)), (r"^t\.umblr\.com$", ("z",)),
    (r"^(www\.)?bing\.com$", ("u",)), (r"^href\.li$", ()), (r"^steamcommunity\.com$", ("url",)),
]
RACCOURCISSEURS = {"bit.ly", "t.co", "tinyurl.com", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly", "cutt.ly",
                   "shorturl.at", "rb.gy", "tiny.cc", "lnkd.in", "s.id", "t.ly", "bl.ink", "short.io", "qrco.de", "linktr.ee"}


def deballer_lien(url):
    """Retire les enveloppes de redirection connues (Google, Facebook, Outlook…) sans rien contacter."""
    etapes = []
    for _ in range(6):
        u = urllib.parse.urlsplit(url)
        hote = (u.hostname or "").lower()
        nouveau = None
        for rx, params in ENVELOPPES:
            if re.search(rx, hote):
                if hote == "href.li" and u.query:
                    nouveau = u.query
                q = urllib.parse.parse_qs(u.query)
                for p in params:
                    if q.get(p) and q[p][0].startswith(("http://", "https://")):
                        nouveau = q[p][0]
                        break
        if hote.endswith("urldefense.com"):
            m = re.search(r"/v3/__(.+?)__;", url)
            nouveau = m.group(1) if m else None
        if not nouveau or nouveau == url:
            break
        etapes.append({"url": nouveau, "statut": "enveloppe", "detail": f"paramètre de redirection de {hote}"})
        url = nouveau
    return url, etapes


def alertes_lien(url):
    u = urllib.parse.urlsplit(url)
    hote = (u.hostname or "").lower()
    al = []
    if not hote:
        return ["adresse sans nom de domaine"]
    if "xn--" in hote or any(ord(ch) > 127 for ch in hote):
        al.append("nom de domaine internationalisé (IDN) : peut imiter un domaine connu avec des lettres d'un autre alphabet")
    try:
        ipaddress.ip_address(hote.strip("[]"))
        al.append("adresse IP au lieu d'un nom de domaine")
    except ValueError:
        pass
    if hote.count(".") >= 4:
        al.append("nombreux sous-domaines (technique pour faire apparaître un nom connu au début)")
    if "@" in u.netloc:
        al.append("« @ » dans l'adresse : ce qui précède est ignoré par le navigateur")
    if u.scheme == "http":
        al.append("connexion non chiffrée (http)")
    if re.search(r"(login|signin|verify|account|secure|update|password|wallet|banque|connexion)", url, re.I):
        al.append("vocabulaire typique de l'hameçonnage dans l'adresse")
    if hote.removeprefix("www.") in RACCOURCISSEURS:
        al.append("raccourcisseur de liens")
    return al


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def deplier_lien(url, max_sauts=12):
    """Suit les redirections une à une (requêtes HEAD, puis GET limité), sans exécuter de script ni charger de ressource."""
    url, etapes = deballer_lien(url)
    ouvreur = urllib.request.build_opener(_SansRedirection)
    for _ in range(max_sauts):
        statut, suivant, detail = None, None, ""
        for methode in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=methode, headers={"User-Agent": UA, "Accept": "*/*"})
            try:
                with ouvreur.open(req, timeout=20) as r:
                    statut = r.status
                    if methode == "GET" and "html" in (r.headers.get_content_type() or ""):
                        corps = r.read(200_000).decode("utf-8", "replace")
                        m = re.search(r'<meta[^>]+http-equiv=["\']?refresh["\']?[^>]*content=["\']?\s*\d+\s*;\s*url=([^"\'>]+)', corps, re.I)
                        if m:
                            suivant, detail = urllib.parse.urljoin(url, html.unescape(m.group(1).strip())), "redirection dans la page (meta refresh)"
                        else:
                            m = re.search(r'(?:window\.|document\.)?location(?:\.href)?\s*=\s*["\'](https?://[^"\']+)', corps)
                            if m:
                                suivant, detail = m.group(1), "redirection par script (non exécuté, adresse lue dans la page)"
            except urllib.error.HTTPError as err:
                statut = err.code
                if 300 <= err.code < 400 and err.headers.get("Location"):
                    suivant, detail = urllib.parse.urljoin(url, err.headers["Location"]), f"redirection HTTP {err.code}"
                elif methode == "HEAD" and err.code in (400, 403, 404, 405, 501):
                    continue
            except (urllib.error.URLError, OSError, ValueError) as err:
                etapes.append({"url": url, "statut": "erreur", "detail": str(getattr(err, "reason", err))})
                return url, etapes
            if methode == "HEAD" and not suivant and statut and statut < 300:
                continue   # une page 200 peut encore rediriger dans son contenu : on lit le début en GET
            break
        etapes.append({"url": url, "statut": statut, "detail": detail})
        if not suivant:
            return url, etapes
        url2, env = deballer_lien(suivant)
        etapes.extend(env)
        url = url2
    etapes.append({"url": url, "statut": "arrêt", "detail": f"plus de {max_sauts} redirections"})
    return url, etapes


def cmd_deplier(a):
    depart = a.url.strip()
    if "://" not in depart:
        depart = "https://" + depart
    if a.hors_ligne:
        final, etapes = deballer_lien(depart)
    else:
        meta = None
        if a.enquete or active():
            _d0, meta = resoudre(a.enquete)
        verifier_reseau(meta or {}, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
        final, etapes = deplier_lien(depart)
    print(coul(f"Lien : {depart}", "1"))
    for i, e_ in enumerate(etapes, 1):
        print(f"  {i:>2}. [{e_['statut']}] {e_['url']}" + (f"  {coul(e_['detail'], '2')}" if e_["detail"] else ""))
    print(coul(f"Destination finale : {final}", "1;32"))
    for al in alertes_lien(final):
        avert(al)
    if a.enquete or active():
        d, _meta = resoudre(a.enquete)
        journal(d, f"Lien déplié : {depart} → {final} ({len(etapes)} étape(s))")
        if a.ajouter:
            ajouter_selecteur(d, "url", final, source=f"destination de {depart} (dépliée par Kitsune)", lie_a=a.lien or "")
            ok("Destination ajoutée aux pistes.")
    return final, etapes
