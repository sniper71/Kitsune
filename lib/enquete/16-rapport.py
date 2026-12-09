# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — rapport
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- rapport (français ou anglais)
RAPPORT_EN = {
    "Rapport": "Report", "Rapport d'enquête OSINT": "OSINT investigation report", "ouverte le": "opened on",
    "rapport généré le": "report generated on", "Synthèse et notes": "Summary and notes", "Fiches cibles": "Target sheets",
    "Sélecteurs et liens": "Selectors and links", "Chronologie": "Timeline", "Registre des preuves": "Evidence register",
    "Aucun élément.": "No item.", "ID": "ID", "Type": "Type", "Valeur": "Value", "Statut": "Status", "Cotation": "Grading",
    "Lié à": "Linked to", "Source": "Source", "Date": "Date", "Événement": "Event", "#": "#",
    "Horodatage (UTC)": "Timestamp (UTC)", "Fichier": "File", "Note": "Note",
    "Cotation des sources": "Source grading",
    "(lettre = fiabilité de la source, chiffre = crédibilité de l'information)": "(letter = source reliability, digit = information credibility)",
    "Horodatages certifiés (RFC 3161)": "Trusted timestamps (RFC 3161)",
    "Une autorité d'horodatage indépendante atteste que ces copies du registre existaient à la date indiquée. Vérification :":
        "An independent timestamping authority certifies that these copies of the register existed on the date shown. Verification:",
    "Copie horodatée": "Timestamped copy", "Date certifiée": "Certified date", "Autorité": "Authority", "Vérification": "Verification",
    "valide": "valid", "Temps de collecte :": "Collection time:", "sur": "over", "session(s)": "session(s)",
    "Ce rapport est signé numériquement (fichier .asc joint) par la clé": "This report is digitally signed (attached .asc file) by the key",
    "empreinte": "fingerprint", "puis": "then",
    "Registre intègre :": "Register intact:", "preuve(s), empreintes et chaînage vérifiés le": "evidence item(s), hashes and chaining verified on",
    "ANOMALIES DÉTECTÉES :": "ANOMALIES DETECTED:",
    "Annexe — conditions de collecte (confidentiel)": "Appendix — collection conditions (confidential)",
    "Persona :": "Persona:", "sortie :": "exit:", "empreinte :": "fingerprint:", "Journal": "Log", "aucune": "none",
    "Empreinte de tête du registre (chaînage SHA-256) :": "Head hash of the register (SHA-256 chaining):",
    "Toute modification d'une preuve ou d'une ligne du registre change cette valeur.":
        "Any change to an evidence item or a register line changes this value.",
    "Produit avec Kitsune": "Produced with Kitsune",
    "Chronologie liée": "Related timeline", "Preuves liées": "Related evidence", "événement(s)": "event(s)", "élément(s)": "item(s)",
    "Pseudos": "Usernames", "E-mails": "E-mails", "Téléphones": "Phones", "Comptes et pages": "Accounts and pages",
    "Domaines": "Domains", "Adresses IP": "IP addresses", "Personnes": "People", "Organisations": "Organisations",
    "Images": "Images", "Adresses": "Addresses", "Coordonnées": "Coordinates", "Autres": "Other",
    "à explorer": "to explore", "en cours": "in progress", "exploré": "explored", "écarté": "discarded",
    "Hypothèses concurrentes": "Competing hypotheses", "Élément": "Item", "non diagnostique": "non-diagnostic",
    "incohérence": "inconsistency", "élément(s) cohérent(s)": "consistent item(s)",
    "Méthode ACH (analyse des hypothèses concurrentes) : chaque élément est confronté à chaque hypothèse ; la plus solide est celle que le moins d’éléments contredisent. CC très cohérent · C cohérent · N neutre · I incohérent · II très incohérent.":
        "ACH method (analysis of competing hypotheses): each item is weighed against each hypothesis; the strongest is the one contradicted by the fewest items. CC very consistent · C consistent · N neutral · I inconsistent · II very inconsistent.",
    "Note de synthèse": "Executive summary", "Conclusion": "Conclusion", "Niveau de confiance": "Confidence level",
    "Éléments clés": "Key findings", "Hypothèse retenue": "Leading hypothesis", "la moins contredite sur": "least contradicted of",
    "Recommandations": "Recommendations", "Base": "Basis", "preuve(s) au registre": "evidence item(s) in the register",
    "piste(s)": "lead(s)", "dont": "of which", "cotée(s)": "graded",
    "Le rapport complet détaille les sources, la chronologie et le registre des preuves.":
        "The full report details the sources, the timeline and the evidence register.",
    "(à rédiger)": "(to be written)", "non précisé": "not specified",
    "Rapport de constatations en sources ouvertes": "Open-source findings report", "Dossier de vérification": "Verification file",
    "Rapport de vérification (due diligence)": "Due diligence report", "Cadre et méthode de collecte": "Scope and collection method",
    "Sources et éléments vérifiés": "Sources and verified items", "Entités et éléments relevés": "Entities and items found",
    "Éléments relevés et liens": "Items found and links",
    "Les éléments ont été collectés en sources ouvertes depuis un poste dédié, sans intrusion ni interaction avec les personnes concernées. Chaque élément a été horodaté en temps universel (UTC) au moment de sa collecte, et son empreinte SHA-256 inscrite dans un registre chaîné : toute modification ultérieure est détectable. Les outils utilisés, leurs commandes et leurs versions figurent en annexe.":
        "Items were collected from open sources on a dedicated workstation, without intrusion or interaction with the persons concerned. Each item was timestamped in Coordinated Universal Time (UTC) when collected, and its SHA-256 hash recorded in a chained register: any later change is detectable. Tools used, their commands and versions are listed in the appendix.",
    "Annexe — reproductibilité": "Appendix — reproducibility", "Outil (version)": "Tool (version)", "Commande": "Command",
    "Code": "Code", "Bac à sable": "Sandbox", "Autres opérations": "Other operations",
    "Outils lancés, commande exacte, date, code retour et version : un autre analyste peut refaire le même chemin. Kitsune":
        "Tools run, exact command, date, exit code and version: another analyst can retrace the same path. Kitsune",
    "Version caviardée": "Redacted version",
    "les données personnelles des tiers ont été masquées pour une diffusion élargie.": "personal data of third parties has been masked for wider distribution.",
    "Les notes sont reproduites telles que rédigées (langue d'origine).": "Notes are reproduced as written (original language).",
    "Personne physique (nom, prénom, entourage)": "Person", "Pseudonyme / nom d'utilisateur": "Username",
    "Adresse e-mail": "E-mail address", "Numéro de téléphone": "Phone number",
    "Nom de domaine, site web, infrastructure": "Domain / website", "Image ou vidéo (géolocalisation, vérification)": "Image or video",
    "Entreprise, association, organisation": "Organisation",
}
FIABILITE_EN = {"A": "completely reliable", "B": "usually reliable", "C": "fairly reliable", "D": "not usually reliable",
                "E": "unreliable", "F": "reliability cannot be judged"}
CREDIBILITE_EN = {"1": "confirmed by other sources", "2": "probably true", "3": "possibly true", "4": "doubtful",
                  "5": "improbable", "6": "truth cannot be judged"}


# Gabarits : titre du rapport et ordre des sections
GABARITS = {
    "standard": ("Rapport d'enquête OSINT", ["synthese", "notes", "hypotheses", "fiches", "pistes", "chrono", "preuves",
                                              "horodatages", "reproductibilite", "opsec", "signature"]),
    "judiciaire": ("Rapport de constatations en sources ouvertes", ["methode", "synthese", "chrono", "preuves", "horodatages",
                                                                    "pistes", "fiches", "hypotheses", "notes", "reproductibilite", "opsec", "signature"]),
    "journalistique": ("Dossier de vérification", ["synthese", "notes", "chrono", "fiches", "hypotheses", "pistes", "preuves",
                                                   "horodatages", "reproductibilite", "opsec", "signature"]),
    "entreprise": ("Rapport de vérification (due diligence)", ["synthese", "methode", "fiches", "pistes", "hypotheses", "chrono",
                                                               "notes", "preuves", "horodatages", "reproductibilite", "opsec", "signature"]),
}
TITRES_GABARIT = {("journalistique", "pistes"): "Sources et éléments vérifiés", ("entreprise", "pistes"): "Entités et éléments relevés",
                  ("judiciaire", "pistes"): "Éléments relevés et liens"}


def traducteur(langue):
    if langue != "en":
        return lambda s: s
    return lambda s: RAPPORT_EN.get(s, s)


def libelle_cotation_langue(code, langue):
    if langue != "en":
        return libelle_cotation(code)
    return f"{FIABILITE_EN[code[0]]}; {CREDIBILITE_EN[code[1]]}" if re.fullmatch(r"[A-F][1-6]", code or "") else ""


def section_fiches_t(d, e, t):
    fiches = [f for f in fiches_cibles(d) if f["total"] > 1]
    if not fiches:
        return ""
    noms = {"pseudo": "Pseudos", "email": "E-mails", "telephone": "Téléphones", "url": "Comptes et pages",
            "domaine": "Domaines", "ip": "Adresses IP", "personne": "Personnes", "organisation": "Organisations",
            "image": "Images", "adresse": "Adresses", "coordonnees": "Coordonnées", "autre": "Autres"}
    out = [f"<h2>{t('Fiches cibles')}</h2>"]
    for f in fiches:
        r = f["racine"]
        out.append(f"<h3>{e(r['type'])} : {e(r['valeur'])}</h3><table>")
        for ty, ms in f["groupes"].items():
            out.append(f"<tr><th style='width:22%'>{e(t(noms.get(ty, ty)))}</th><td>"
                       + "<br>".join(f"{e(m['valeur'])} <span class='meta'>({e(t(STATUTS.get(m['statut'], m['statut'])))})</span>"
                                     for m in ms) + "</td></tr>")
        out.append(f"<tr><th>{t('Chronologie liée')}</th><td>{len(f['chronologie'])} {t('événement(s)')}</td></tr>"
                   f"<tr><th>{t('Preuves liées')}</th><td>{len(f['preuves'])} {t('élément(s)')}</td></tr></table>")
    return "\n".join(out)


def cmd_rapport(a):
    d, meta = resoudre(a.enquete)
    e = html.escape
    langue = getattr(a, "langue", "fr") or "fr"
    t = traducteur(langue)
    caviarder = getattr(a, "caviarder", False)
    signer = getattr(a, "signer", False)
    if signer and not cle_signature():
        if sys.stdin.isatty():
            info("Première signature : création de votre clé de signature.")
            creer_cle_signature(demander("Nom qui apparaîtra sur la signature", "Analyste OSINT"))
        else:
            creer_cle_signature("Analyste OSINT")
    if getattr(a, "horodater", False):
        try:
            _c, tsr, url = horodater(d)
            ok(f"Registre horodaté : {lire_jeton(tsr)['date']} ({url})")
        except RuntimeError as err:
            avert(f"Horodatage certifié impossible : {err}")
    notes = (d / "notes" / "notes.md")
    notes_html = md_vers_html(notes.read_text(encoding="utf-8")) if notes.is_file() else ""
    sels = selecteurs(d)
    chrono = lire_csv(d / "chronologie.csv")
    preuves, problemes = verifier_registre(d)
    svg = dot_vers_svg(generer_dot(d, meta)) if sels else None
    tete = preuves[-1]["chaine"] if preuves else "—"

    def tableau(entetes, rangs):
        if not rangs:
            return f"<p><i>{t('Aucun élément.')}</i></p>"
        h = "".join(f"<th>{e(t(x))}</th>" for x in entetes)
        b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rangs)
        return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"

    gabarit = getattr(a, "gabarit", None) or "standard"
    TXT_TETE = t("Toute modification d'une preuve ou d'une ligne du registre change cette valeur.")
    TXT_METHODE = t("Les éléments ont été collectés en sources ouvertes depuis un poste dédié, sans intrusion ni interaction avec les personnes concernées. "
                    "Chaque élément a été horodaté en temps universel (UTC) au moment de sa collecte, et son empreinte SHA-256 inscrite dans un registre chaîné : "
                    "toute modification ultérieure est détectable. Les outils utilisés, leurs commandes et leurs versions figurent en annexe.")
    TXT_LEGENDE = t("(lettre = fiabilité de la source, chiffre = crédibilité de l'information)")
    TXT_HORO = t("Une autorité d'horodatage indépendante atteste que ces copies du registre existaient à la date indiquée. Vérification :")
    TXT_NOTES = t("Les notes sont reproduites telles que rédigées (langue d'origine).")
    cot_p = cotations_preuves(d)
    cot = lambda c: f"<b title='{e(libelle_cotation_langue(c, langue))}'>{e(c)}</b>" if c else "—"  # noqa: E731
    notes_html = re.sub(r"\b(S\d{3,})\b", r'<a href="#\1">\1</a>', notes_html)
    notes_html = re.sub(r"\bP(\d{1,5})\b", r'<a href="#preuve-\1">P\1</a>', notes_html)
    t_sel = tableau(["ID", "Type", "Valeur", "Statut", "Cotation", "Lié à", "Source"],
                    [[f'<span id="{e(s["id"])}">{e(s["id"])}</span>', e(s["type"]), f"<b>{e(s['valeur'])}</b>",
                      e(t(STATUTS.get(s["statut"], s["statut"]))),
                      cot(s.get("cotation")), e(s["lie_a"] or "—"), e(s["source"])] for s in sels])
    t_chr = tableau(["Date", "Événement", "Source"],
                    [[e(x["date"]), e(x["evenement"]), e(x["source"])] for x in chrono])
    t_pre = tableau(["#", "Horodatage (UTC)", "Fichier", "SHA-256", "Source", "Cotation", "Note"],
                    [[f'<span id="preuve-{i}">{i}</span>', e(p["horodatage_utc"]), e(p["fichier"]), f"<code>{e(p['sha256'])}</code>",
                      e(p["source"]), cot(cot_p.get(str(i), {}).get("cotation")), e(p["note"])] for i, p in enumerate(preuves, 1)])
    codes = sorted({s.get("cotation") for s in sels if s.get("cotation")} | {c["cotation"] for c in cot_p.values() if c["cotation"]})
    legende = (f"<p class='meta'><b>{t('Cotation des sources')}</b> {TXT_LEGENDE} : "
               + " · ".join(f"<b>{e(c)}</b> {e(libelle_cotation_langue(c, langue))}" for c in codes) + "</p>") if codes else ""
    horos = liste_horodatages(d)
    t_horo = (f"<h3>{t('Horodatages certifiés (RFC 3161)')}</h3><p class='meta'>{TXT_HORO} <code>openssl ts -verify -data FICHIER "
              "-in FICHIER.tsr -CApath /etc/ssl/certs</code></p>" + tableau(
                  ["Copie horodatée", "Date certifiée", "Autorité", "Vérification"],
                  [[e(h_["fichier"]), e(h_["date"]), e(h_["tsa"]),
                    f"<span class='ok'>{t('valide')}</span>" if h_["valide"] else f"<span class='ko'>{e(h_['detail'])}</span>"]
                   for h_ in horos])) if horos else ""
    cle = cle_signature() if signer else None
    minutes, nb_sessions = temps_passe(d)
    temps_html = (f"<p class='meta'>{t('Temps de collecte :')} {duree_lisible(minutes)} {t('sur')} {nb_sessions} {t('session(s)')}.</p>"
                  if nb_sessions else "")
    mention_sig = (f"<p class='meta'>{t('Ce rapport est signé numériquement (fichier .asc joint) par la clé')} "
                   f"« {e(cle['identite'])} », {t('empreinte')} <code>{e(cle['empreinte'])}</code>. {t('Vérification')} : "
                   f"<code>gpg --import cle-publique-{e(cle['empreinte'][-8:])}.asc</code> {t('puis')} "
                   f"<code>gpg --verify RAPPORT.asc RAPPORT</code>.</p>") if cle else ""
    integrite = (f"<p class='ok'>{t('Registre intègre :')} {len(preuves)} {t('preuve(s), empreintes et chaînage vérifiés le')} "
                 f"{horodatage()}.</p>" if not problemes else
                 f"<p class='ko'>{t('ANOMALIES DÉTECTÉES :')}</p><ul>" + "".join(f"<li>{e(p)}</li>" for p in problemes) + "</ul>")
    opsec = ""
    if a.avec_opsec and not caviarder:
        jr = (d / "journal.md").read_text(encoding="utf-8") if (d / "journal.md").is_file() else ""
        opsec = (f"<h2>{t('Annexe — conditions de collecte (confidentiel)')}</h2><p>{t('Persona :')} {e(meta.get('persona') or t('aucune'))} · "
                 f"{t('sortie :')} {e(meta.get('pays') or '—')} · {t('empreinte :')} {e(meta['empreinte'])}</p>"
                 f"<h3>{t('Journal')}</h3>{md_vers_html(jr)}")
    s_ = charger_synthese(d)
    bloc_synthese = ""
    if s_["conclusion"]:
        conf = CONFIANCE.get(s_["confiance"])
        bloc_synthese = (f"<div class='synthese'><b>{t('Conclusion')}</b> — {e(s_['conclusion'])}"
                         + (f"<br><b>{t('Niveau de confiance')}</b> : {e(conf[2] if langue == 'en' else conf[0])} ({e(conf[1])})" if conf else "")
                         + ("<ol>" + "".join(f"<li>{e(x)}</li>" for x in s_["elements"]) + "</ol>" if s_["elements"] else "")
                         + "</div>")
    st = style_rapport()
    rouge = st["couleur"]
    entete_org = ((f'<img src="{st["logo_data"]}" alt="" style="max-height:56px;max-width:200px;margin-right:14px">' if st["logo_data"] else "")
                  + (f'<span style="font-family:system-ui,sans-serif;font-weight:700;font-size:15px;color:#333">{e(st["organisation"])}</span>'
                     if st.get("organisation") else ""))
    marque = (f'<div class="marque" style="letter-spacing:0;color:#333">{entete_org}</div>' if entete_org
              else f'<div class="marque">{logo_html(40)}KITSUNE</div>')
    mentions = st.get("mentions") or ""
    bandeau_cav = (f"<p class='caviarde'><b>{t('Version caviardée')}</b> : {t('les données personnelles des tiers ont été masquées pour une diffusion élargie.')}</p>"
                   if caviarder else "")
    note_langue = f"<p class='meta'>{TXT_NOTES}</p>" if langue == "en" else ""
    blocs = {
        "synthese": bloc_synthese,
        "methode": f"<h2>{t('Cadre et méthode de collecte')}</h2><p>{TXT_METHODE}</p>",
        "notes": f"<h2>{t('Synthèse et notes')}</h2>{note_langue}{notes_html}",
        "hypotheses": section_hypotheses(d, e, t),
        "fiches": section_fiches_t(d, e, t),
        "pistes": f"<h2>{t(TITRES_GABARIT.get((gabarit, 'pistes'), 'Sélecteurs et liens'))}</h2>{('<div>' + svg + '</div>') if svg else ''}{t_sel}{legende}",
        "chrono": f"<h2>{t('Chronologie')}</h2>{t_chr}",
        "preuves": (f"<h2>{t('Registre des preuves')}</h2>{integrite}{t_pre}<p class='meta'>{t('Empreinte de tête du registre (chaînage SHA-256) :')} "
                    f"<code>{e(tete)}</code><br>{TXT_TETE}</p>"),
        "horodatages": t_horo,
        "reproductibilite": section_reproductibilite(d, e, t),
        "opsec": opsec,
        "signature": mention_sig,
    }
    corps = "\n".join(blocs[k] for k in GABARITS[gabarit][1] if blocs.get(k))
    page = f"""<!DOCTYPE html><html lang="{langue}"><head><meta charset="utf-8">
<title>{t('Rapport')} — {e(meta['nom'])}</title><style>
body{{font-family:Georgia,serif;max-width:1000px;margin:auto;padding:30px;color:#222;line-height:1.45}}
header{{border-bottom:4px solid {rouge};margin-bottom:20px;display:flex;justify-content:space-between;align-items:flex-end}}
h1{{margin:0 0 6px}} h2{{color:{rouge};border-bottom:1px solid #e6d5d7;margin-top:34px}}
.marque{{display:flex;align-items:center;white-space:nowrap;flex-shrink:0;margin-left:20px;font-family:system-ui,sans-serif;font-weight:700;letter-spacing:.35em;color:#c8102e;font-size:12px;padding-bottom:10px}}
th{{background:#f7eeef!important}}
h3{{color:#444}} table{{border-collapse:collapse;width:100%;font-family:system-ui,sans-serif;font-size:12.5px;margin:8px 0}}
th{{background:#f3f3f3;text-align:left}} td,th{{border:1px solid #ddd;padding:4px 6px;vertical-align:top}}
code{{font-size:10.5px;word-break:break-all}} .ok{{color:#1e8449;font-weight:bold}} .ko{{color:#c0392b;font-weight:bold}}
.meta{{color:#666;font-family:system-ui,sans-serif;font-size:13px}} svg{{max-width:100%;height:auto}}
.synthese{{background:#f7f4f4;border-left:5px solid {rouge};padding:10px 14px;margin:12px 0;font-family:system-ui,sans-serif;font-size:14px}}
.caviarde{{background:#222;color:#fff;padding:6px 12px;font-family:system-ui,sans-serif;font-size:13px}}
ul li input{{display:none}}
@page{{@bottom-center{{content:"{e(mentions).replace('"', "'")}";font-family:system-ui,sans-serif;font-size:8pt;color:#666}}
  @bottom-right{{content:counter(page) " / " counter(pages);font-family:system-ui,sans-serif;font-size:8pt;color:#666}}}}
.mentions{{font-family:system-ui,sans-serif;font-size:11px;color:#666;border-top:1px solid #ddd;margin-top:30px;padding-top:6px}}
@media print{{.mentions{{display:none}}}}
@media print{{body{{padding:0}} h2{{page-break-after:avoid}} table{{page-break-inside:auto}}}}
</style></head><body>
<header><div><h1>{e(meta['nom'])}</h1>
<p class="meta">{t(GABARITS[gabarit][0])} · {e(t(TYPES.get(meta['type'], meta['type'])))} · {t('ouverte le')} {e(meta['cree_le'])}
· {t('rapport généré le')} {horodatage()}</p></div>{marque}</header>
{bandeau_cav}
{temps_html}
{corps}
<p class="meta" style="margin-top:40px">{t('Produit avec Kitsune')} (enquete {VERSION}).</p>
{f'<div class="mentions">{e(mentions)}</div>' if mentions else ''}
</body></html>"""
    suffixe = (f"_{gabarit}" if gabarit != "standard" else "") + ("_caviarde" if caviarder else "") + ("_en" if langue == "en" else "")
    if caviarder:
        valeurs, gardees = valeurs_a_caviarder(d, (a.garder or "").split(","))
        page = caviarder_html(page, valeurs, gardees, "[redacted]" if langue == "en" else "[caviardé]")
    sortie = d / "exports" / f"rapport_{horodatage_fichier()}{suffixe}.html"
    sortie.write_text(page, encoding="utf-8")
    journal(d, f"Rapport généré : `{sortie.relative_to(d)}`" + (" (avec annexe OPSEC)" if a.avec_opsec and not caviarder else "")
            + (" (version caviardée)" if caviarder else "") + (" (en anglais)" if langue == "en" else ""))
    if problemes:
        avert(f"Le registre présente {len(problemes)} anomalie(s) : elles figurent dans le rapport.")
    if caviarder:
        info("Version caviardée : relisez-la avant diffusion (un nom écrit autrement, une photo ou un nom de fichier peuvent encore identifier quelqu'un).")
    cq = controle_qualite(d)
    if cq["points"]:
        info(f"Contrôle qualité : {cq['score']}/100 — {len(cq['points'])} point(s) à revoir (enquete controle).")
    ok(f"Rapport : {sortie}")
    if getattr(a, "pdf", False):
        if shutil.which("weasyprint"):
            pdf = sortie.with_suffix(".pdf")
            r = subprocess.run(["weasyprint", "--quiet", str(sortie), str(pdf)], capture_output=True, text=True,
                               errors="replace", timeout=300)
            if pdf.is_file():
                ok(f"PDF : {pdf}")
                journal(d, f"Rapport PDF : `{pdf.relative_to(d)}`")
                sortie = pdf
            else:
                avert(f"PDF non produit : {r.stderr.strip()[:200]}")
        else:
            avert("weasyprint absent : PDF non produit (sudo apt install weasyprint).")
    if cle:
        try:
            for f in {sortie, sortie.with_suffix(".html")}:
                if f.is_file():
                    signer_fichier(f)
            pub = exporter_cle_publique(sortie.parent)
            ok(f"Rapport signé ({sortie.name}.asc) — clé publique à transmettre : {pub.name}")
            journal(d, f"Rapport signé par la clé {cle['empreinte']}")
        except RuntimeError as err:
            avert(f"Signature impossible : {err}")
    if getattr(a, "horodater", False):
        try:
            _c, tsr, _u = horodater(d, sortie)
            ok(f"Rapport horodaté : {lire_jeton(tsr)['date']}")
        except RuntimeError as err:
            avert(f"Horodatage du rapport impossible : {err}")
    if a.ouvrir and shutil.which("xdg-open"):
        subprocess.Popen(["xdg-open", str(sortie)], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
