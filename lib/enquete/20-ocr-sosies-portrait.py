# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — 1.9 : texte des images (OCR), domaines sosies, portrait d'une cible
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- texte des images (OCR)
EXT_IMAGES_OCR = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}


def langues_ocr():
    try:
        r = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True, timeout=20)
        dispo = set(r.stdout.split())
    except (OSError, subprocess.SubprocessError):
        return None
    choisies = [l for l in ("fra", "eng") if l in dispo]
    return "+".join(choisies) or None


def ocr_image(f, langues=None):
    """Écrit à côté de l'image un fichier .ocr.txt avec le texte lu (sans connexion). Renvoie le nombre de caractères."""
    if not shutil.which("tesseract"):
        if shutil.which("zbarimg"):      # sans OCR, les QR codes sont tout de même lus
            f.with_name(f.name + ".ocr.txt").write_text(f"# Texte non lu (tesseract absent) : {f.name}\n", encoding="utf-8")
            return 0
        raise RuntimeError("tesseract absent (sudo apt install tesseract-ocr tesseract-ocr-fra)")
    langues = langues or langues_ocr() or "eng"
    sortie = f.with_name(f.name + ".ocr.txt")
    r = subprocess.run(["tesseract", str(f), "stdout", "-l", langues, "--psm", "3"], capture_output=True, text=True,
                       errors="replace", timeout=180)
    texte = re.sub(r"\n{3,}", "\n\n", r.stdout).strip()
    sortie.write_text(f"# Texte lu par OCR (Tesseract, {langues}) dans {f.name} — peut contenir des erreurs de lecture\n\n{texte}\n",
                      encoding="utf-8")
    return len(texte)


def images_sans_ocr(d):
    res = []
    for base in ("captures", "preuves"):
        for f in sorted((d / base).rglob("*")) if (d / base).is_dir() else []:
            if f.is_file() and f.suffix.lower() in EXT_IMAGES_OCR and not f.with_name(f.name + ".ocr.txt").exists() \
                    and "_ela" not in f.stem and "avatars" not in f.parts:
                res.append(f)
    return res


def ocr_en_attente(d, limite=5):
    """Lit les images pas encore lues (appelé pendant la session et à la fermeture). Silencieux en cas d'échec."""
    if not (shutil.which("tesseract") or shutil.which("zbarimg")) or not CFG.get("ocr_captures", True):
        return 0
    n = 0
    langues = langues_ocr() if shutil.which("tesseract") else ""
    for f in images_sans_ocr(d)[:limite]:
        try:
            ocr_image(f, langues)
            n += 1
        except (RuntimeError, OSError, subprocess.SubprocessError):
            f.with_name(f.name + ".ocr.txt").write_text("# OCR impossible sur cette image\n", encoding="utf-8")
        try:
            qr = lire_qr(f)
            if qr:
                noter_qr(d, f, qr)
        except (OSError, subprocess.SubprocessError):
            pass
    return n


def cmd_ocr(a):
    d, _meta = resoudre(a.enquete)
    if a.fichier:
        f = Path(a.fichier).expanduser()
        f = f if f.is_absolute() else d / f
        if not f.is_file():
            erreur(f"Image introuvable : {f}")
        try:
            n = ocr_image(f)
        except RuntimeError as err:
            erreur(str(err))
        print(f.with_name(f.name + ".ocr.txt").read_text(encoding="utf-8"))
        return ok(f"{n} caractère(s) lus.")
    attente = images_sans_ocr(d)
    if not attente:
        return ok("Toutes les images de l'enquête ont déjà été lues.")
    info(f"{len(attente)} image(s) à lire (quelques secondes chacune)…")
    n = ocr_en_attente(d, limite=len(attente))
    journal(d, f"OCR : {n} image(s) lue(s)")
    ok(f"{n} image(s) lue(s) : leur texte est maintenant trouvé par la recherche (onglet Recherche, enquete chercher).")


# --------------------------------------------------------------------------- domaines sosies (typosquatting)
def sosies_domaine(domaine, dossier):
    """Domaines enregistrés qui imitent `domaine` (dnstwist) : [{"domaine", "technique", "ip", "mx"}]."""
    if not shutil.which("dnstwist"):
        raise RuntimeError("dnstwist absent (sudo kitsune-maj, ou pipx install dnstwist)")
    dossier.mkdir(parents=True, exist_ok=True)
    cmd = ["dnstwist", "--registered", "--format", "json", domaine]
    prefixe = bac_a_sable(dossier)
    r = subprocess.run(prefixe + cmd, cwd=dossier, capture_output=True, text=True, errors="replace", timeout=1800)
    if prefixe and not r.stdout.strip():   # bac à sable refusé dans cet environnement : on relance sans, en le signalant
        avert("dnstwist : bac à sable indisponible, exécution directe.")
        r = subprocess.run(cmd, cwd=dossier, capture_output=True, text=True, errors="replace", timeout=1800)
    try:
        data = json.loads(r.stdout or "[]")
    except ValueError as err:
        raise RuntimeError(f"réponse de dnstwist illisible : {(r.stderr or r.stdout)[:200]}") from err
    res = []
    for x in data:
        if str(x.get("fuzzer", "")).startswith("*") or x.get("domain") == domaine:
            continue
        res.append({"domaine": x.get("domain", ""), "technique": x.get("fuzzer", ""),
                    "ip": ", ".join(x.get("dns_a") or []), "mx": ", ".join(x.get("dns_mx") or [])})
    return sorted(res, key=lambda y: y["domaine"])


def _verifier_sosies(d, sid, domaine, dossier, precedent):
    liste = sosies_domaine(domaine, dossier)
    noms = sorted(x["domaine"] for x in liste)
    if not precedent:
        return f"état initial : {len(noms)} sosie(s) enregistré(s)", {"elements": noms}
    nouveaux = sorted(set(noms) - set(precedent.get("elements") or []))
    if not nouveaux:
        return None, {"elements": noms}
    f = dossier / f"{horodatage_fichier()}_nouveaux-sosies.txt"
    detail = {x["domaine"]: x for x in liste}
    f.write_text(f"# Nouveaux domaines sosies de {domaine} — {horodatage()}\n\n"
                 + "".join(f"+ {n}  ({detail[n]['technique']}) IP {detail[n]['ip'] or '—'} MX {detail[n]['mx'] or '—'}\n" for n in nouveaux),
                 encoding="utf-8")
    enregistrer_preuve(d, f, source=f"veille sosies {domaine}", note=f"veille {sid} : nouveaux domaines sosies")
    notifier("Kitsune : nouveau domaine sosie", f"{domaine} : {', '.join(nouveaux[:3])}" + ("…" if len(nouveaux) > 3 else ""), urgent=True)
    return f"{len(nouveaux)} nouveau(x) domaine(s) sosie(s) : {', '.join(nouveaux[:5])}", {"elements": noms}


def cmd_sosies(a):
    d, meta = resoudre(a.enquete)
    dom = a.domaine.strip().lower().removeprefix("https://").removeprefix("http://").split("/")[0]
    if a.surveiller:
        sel, _n = ajouter_selecteur(d, "domaine", dom, source="surveillance des sosies")
        data = charger_surveillance(d)
        cle = f"{sel['id']}~sosies"
        data[cle] = {**data.get(cle, {}), "depuis": data.get(cle, {}).get("depuis") or maintenant().isoformat(),
                     "frequence_h": a.frequence, "mode": "sosies"}
        sauver_surveillance(d, data)
        journal(d, f"Veille des domaines sosies de {dom} ({sel['id']}), toutes les {a.frequence} h.")
        ok(f"Domaines sosies de {dom} surveillés toutes les {a.frequence} h (alerte et notification à chaque nouvel enregistrement).")
    verifier_reseau(meta, exiger_vpn=CFG["vpn_obligatoire"] and not a.sans_vpn, forcer=a.forcer)
    dossier = d / "exports" / "sosies" / f"{horodatage_fichier()}_{slug(dom)[:40]}"
    info(f"Recherche des domaines enregistrés qui imitent {dom} (quelques minutes)…")
    try:
        liste = sosies_domaine(dom, dossier)
    except RuntimeError as err:
        erreur(str(err))
    f = dossier / "sosies.txt"
    f.write_text(f"# Domaines sosies enregistrés de {dom} — {horodatage()}\n\n"
                 + "".join(f"{x['domaine']:<40} {x['technique']:<16} IP {x['ip'] or '—'}  MX {x['mx'] or '—'}\n" for x in liste),
                 encoding="utf-8")
    enregistrer_preuve(d, f, source=f"dnstwist {dom}", note="domaines sosies enregistrés")
    print(coul(f"{len(liste)} domaine(s) sosie(s) enregistré(s) pour {dom}", "1"))
    for x in liste[:60]:
        print(f"  {x['domaine']:<40} {coul(x['technique'], '2'):<26} IP {x['ip'] or '—'}" + (coul('  MX (peut recevoir des e-mails)', '33') if x["mx"] else ""))
    if len(liste) > 60:
        info(f"… et {len(liste) - 60} autre(s) : {f}")
    journal(d, f"Domaines sosies de {dom} : {len(liste)} — `{f.relative_to(d)}`")
    info("Un sosie avec un serveur de messagerie (MX) peut servir à envoyer des e-mails d'hameçonnage au nom de l'organisation.")


# --------------------------------------------------------------------------- portrait d'une cible (une page)
def portrait(d, sid=None):
    """Tout ce qu'on sait d'une piste racine, en une page : identités, contacts, lieux, photos, dates, cotations."""
    fiches = [f for f in fiches_cibles(d) if f["total"] >= 1]
    if sid:
        fiches = [f for f in fiches if f["racine"]["id"] == sid.upper()]
    if not fiches:
        raise RuntimeError("piste racine introuvable (une piste de départ, sans « Découle de »)")
    fi = max(fiches, key=lambda f: f["total"])
    r = fi["racine"]
    membres = [r] + [m for ms in fi["groupes"].values() for m in ms]
    par_type = {}
    for m in membres:
        par_type.setdefault(m["type"], []).append(m)
    dates = sorted(c["date"] for c in fi["chronologie"] if c.get("date"))
    index_av = charger_json(d / "captures" / "avatars" / "index.json", {})
    pages = {m["valeur"].rstrip("/") for m in membres if m["type"] == "url"}
    photos = [d / "captures" / "avatars" / nom for nom, x in index_av.items() if (x.get("page") or "").rstrip("/") in pages]
    hyp = bilan_hypotheses(charger_hypotheses(d))["classement"]
    return {"racine": r, "par_type": par_type, "premiere": dates[0] if dates else "", "derniere": dates[-1] if dates else "",
            "evenements": len(fi["chronologie"]), "preuves": len(fi["preuves"]), "photos": [p for p in photos if p.is_file()][:4],
            "ecartes": fi["ecartes"],
            # seulement si une hypothèse se détache vraiment (pas d'égalité)
            "hypothese": hyp[0] if len(hyp) >= 2 and hyp[0]["incoherence"] < hyp[1]["incoherence"] else None}


def page_portrait(d, meta, p):
    e = html.escape
    st = style_rapport()
    libs = [("personne", "Noms"), ("pseudo", "Pseudos"), ("email", "E-mails"), ("telephone", "Téléphones"), ("url", "Comptes et pages"),
            ("domaine", "Domaines"), ("organisation", "Organisations"), ("adresse", "Adresses"), ("coordonnees", "Lieux"),
            ("ip", "Adresses IP"), ("crypto", "Cryptomonnaies"), ("image", "Images"), ("autre", "Autres")]
    lignes = "".join(f"<tr><th>{lib}</th><td>" + "<br>".join(
        f"{e(m['valeur'])}" + (f" <span class='cot' title='{e(libelle_cotation(m.get('cotation')))}'>{e(m['cotation'])}</span>" if m.get("cotation") else "")
        + (f" <span class='meta'>({e(STATUTS.get(m['statut'], m['statut']))})</span>" if m["statut"] != "explore" else "") for m in p["par_type"][t])
        + "</td></tr>" for t, lib in libs if p["par_type"].get(t))
    photos = "".join(f"<img src='data:image/{x.suffix.lstrip('.').replace('jpg', 'jpeg')};base64,{base64.b64encode(x.read_bytes()).decode()}' alt=''>"
                     for x in p["photos"])
    r = p["racine"]
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Portrait — {e(r['valeur'])}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:820px;margin:auto;padding:26px;color:#222;line-height:1.45}}
h1{{margin:0;font-size:22px}} .tete{{display:flex;gap:18px;align-items:center;border-bottom:4px solid {st['couleur']};padding-bottom:12px;margin-bottom:14px}}
.tete img{{width:84px;height:84px;object-fit:cover;border-radius:8px;border:1px solid #ddd}}
table{{border-collapse:collapse;width:100%;font-size:14px}} th{{text-align:left;width:24%;color:#555;vertical-align:top;padding:6px 8px;background:#f6f3f3}}
td{{padding:6px 8px;border-bottom:1px solid #eee}} .meta{{color:#777;font-size:12.5px}} .cot{{font-size:11px;font-weight:700;background:#eee;border-radius:4px;padding:0 4px}}
.bandeau{{display:flex;gap:22px;margin:14px 0;font-size:14px}} .bandeau b{{display:block;font-size:18px}} @page{{size:A4;margin:14mm}}</style></head><body>
<div class="tete">{photos}<div><h1>{e(r['valeur'])}</h1><div class="meta">Portrait de la piste {e(r['id'])} ({e(r['type'])}) — enquête {e(meta['nom'])}
— {e(horodatage())}</div></div></div>
<div class="bandeau"><div><b>{e(p['premiere'] or '—')}</b><span class="meta">première trace datée</span></div>
<div><b>{e(p['derniere'] or '—')}</b><span class="meta">dernière trace datée</span></div>
<div><b>{p['evenements']}</b><span class="meta">événement(s)</span></div><div><b>{p['preuves']}</b><span class="meta">preuve(s) liée(s)</span></div></div>
<table>{lignes}</table>
{f"<p><b>Hypothèse la moins contredite :</b> {e(p['hypothese']['texte'])}</p>" if p['hypothese'] else ''}
{f"<p class='meta'>Écartés (homonymes, fausses pistes) : {', '.join(e(m['valeur']) for m in p['ecartes'])}</p>" if p['ecartes'] else ''}
<p class="meta">Synthèse automatique des pistes reliées à {e(r['id'])} : chaque élément renvoie au registre des preuves du rapport complet. Les rattachements se vérifient un par un.</p>
{f'<p class="meta">{e(st["mentions"])}</p>' if st.get('mentions') else ''}
</body></html>"""


def cmd_portrait(a):
    d, meta = resoudre(a.enquete)
    try:
        p = portrait(d, a.piste)
    except RuntimeError as err:
        erreur(str(err))
    page = page_portrait(d, meta, p)
    if a.caviarder:
        valeurs, gardees = valeurs_a_caviarder(d, (a.garder or "").split(","))
        page = caviarder_html(page, valeurs, gardees)
    sortie = d / "exports" / f"portrait_{p['racine']['id']}_{horodatage_fichier()}{'_caviarde' if a.caviarder else ''}.html"
    sortie.write_text(page, encoding="utf-8")
    journal(d, f"Portrait de {p['racine']['id']} : `{sortie.relative_to(d)}`")
    ok(f"Portrait : {sortie}")
    if a.pdf and shutil.which("weasyprint"):
        subprocess.run(["weasyprint", "--quiet", str(sortie), str(sortie.with_suffix(".pdf"))], capture_output=True, timeout=300)
        if sortie.with_suffix(".pdf").is_file():
            ok(f"PDF : {sortie.with_suffix('.pdf')}")
