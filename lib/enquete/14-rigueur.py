# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — hypothèses, synthèse, caviardage, conservation
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

# --------------------------------------------------------------------------- 1.7 : hypothèses concurrentes (méthode ACH)
EVAL_ACH = {"CC": ("très cohérent", 0), "C": ("cohérent", 0), "N": ("neutre ou sans rapport", 0),
            "I": ("incohérent", 1), "II": ("très incohérent", 2)}


def charger_hypotheses(d):
    h_ = charger_json(d / "hypotheses.json", {})
    for k, v in (("hypotheses", []), ("elements", []), ("evaluations", {})):
        h_.setdefault(k, v)
    return h_


def sauver_hypotheses(d, h_):
    (d / "hypotheses.json").write_text(json.dumps(h_, ensure_ascii=False, indent=2), encoding="utf-8")


def bilan_hypotheses(h_):
    """Classement ACH : l'hypothèse la plus solide est celle que le moins d'éléments contredisent."""
    ev = h_["evaluations"]
    classement = []
    for hy in h_["hypotheses"]:
        notes = [ev.get(e_["id"], {}).get(hy["id"]) for e_ in h_["elements"]]
        incoherence = sum(EVAL_ACH[n][1] for n in notes if n in EVAL_ACH)
        classement.append({**hy, "incoherence": incoherence,
                           "coherents": sum(1 for n in notes if n in ("C", "CC")),
                           "evalues": sum(1 for n in notes if n)})
    classement.sort(key=lambda x: (x["incoherence"], -x["coherents"]))
    non_diag = []
    if len(h_["hypotheses"]) >= 2:
        for e_ in h_["elements"]:
            vals = [ev.get(e_["id"], {}).get(hy["id"]) for hy in h_["hypotheses"]]
            if all(vals) and len(set(vals)) == 1:
                non_diag.append(e_["id"])
    manquants = sum(1 for e_ in h_["elements"] for hy in h_["hypotheses"] if not ev.get(e_["id"], {}).get(hy["id"]))
    return {"classement": classement, "non_diagnostiques": non_diag, "manquants": manquants}


def cmd_hypotheses(a):
    d, _meta = resoudre(a.enquete)
    h_ = charger_hypotheses(d)
    args = a.args or []
    if a.action == "ajouter":
        if not args:
            erreur('Usage : enquete hypotheses ajouter "C\'est la même personne"')
        nid = f"H{max([int(x['id'][1:]) for x in h_['hypotheses']] or [0]) + 1}"
        h_["hypotheses"].append({"id": nid, "texte": " ".join(args)})
        sauver_hypotheses(d, h_)
        journal(d, f"Hypothèse {nid} : {' '.join(args)}")
        return ok(f"{nid} ajoutée.")
    if a.action == "element":
        if not args:
            erreur('Usage : enquete hypotheses element "Même photo de profil" --ref S004')
        nid = f"E{max([int(x['id'][1:]) for x in h_['elements']] or [0]) + 1}"
        h_["elements"].append({"id": nid, "texte": " ".join(args), "ref": a.ref or ""})
        sauver_hypotheses(d, h_)
        journal(d, f"Élément {nid} pour l'analyse des hypothèses : {' '.join(args)}")
        return ok(f"{nid} ajouté. Évaluez-le : enquete hypotheses evaluer {nid} H1 C")
    if a.action == "evaluer":
        if len(args) != 3 or args[2].upper() not in EVAL_ACH:
            erreur("Usage : enquete hypotheses evaluer E1 H1 CC|C|N|I|II")
        e_id, h_id, v = args[0].upper(), args[1].upper(), args[2].upper()
        if e_id not in {x["id"] for x in h_["elements"]} or h_id not in {x["id"] for x in h_["hypotheses"]}:
            erreur("Élément ou hypothèse inconnu.")
        h_["evaluations"].setdefault(e_id, {})[h_id] = v
        sauver_hypotheses(d, h_)
        return ok(f"{e_id} × {h_id} : {EVAL_ACH[v][0]}")
    if a.action == "retirer":
        if not args:
            erreur("Usage : enquete hypotheses retirer H2|E3")
        x = args[0].upper()
        h_["hypotheses"] = [y for y in h_["hypotheses"] if y["id"] != x]
        h_["elements"] = [y for y in h_["elements"] if y["id"] != x]
        h_["evaluations"].pop(x, None)
        for v in h_["evaluations"].values():
            v.pop(x, None)
        sauver_hypotheses(d, h_)
        return ok(f"{x} retiré.")
    if not h_["hypotheses"]:
        info('Aucune hypothèse. Commencez par en poser au moins deux qui s\'excluent :\n'
             '  enquete hypotheses ajouter "Les deux comptes appartiennent à la même personne"\n'
             '  enquete hypotheses ajouter "Ce sont deux homonymes"')
        return
    b = bilan_hypotheses(h_)
    ev = h_["evaluations"]
    print(coul("Éléments × hypothèses", "1") + "   (CC très cohérent, C cohérent, N neutre, I incohérent, II très incohérent)")
    print("        " + "".join(f"{hy['id']:>6}" for hy in h_["hypotheses"]))
    for e_ in h_["elements"]:
        print(f"  {e_['id']:<5} " + "".join(f"{ev.get(e_['id'], {}).get(hy['id'], '·'):>6}" for hy in h_["hypotheses"])
              + f"   {e_['texte']}" + (f" [{e_['ref']}]" if e_["ref"] else "")
              + (coul("  (non diagnostique)", "2") if e_["id"] in b["non_diagnostiques"] else ""))
    print(coul("Classement (la moins contredite en tête)", "1"))
    for i, hy in enumerate(b["classement"], 1):
        print(f"  {i}. {hy['id']} {hy['texte']} — incohérence {hy['incoherence']}, {hy['coherents']} élément(s) cohérent(s)")
    if b["manquants"]:
        avert(f"{b['manquants']} case(s) non évaluée(s).")
    info("L'ACH départage par les éléments qui CONTREDISENT : cherchez ce qui réfuterait l'hypothèse en tête.")


def section_hypotheses(d, e, t):
    h_ = charger_hypotheses(d)
    if not h_["hypotheses"] or not h_["elements"]:
        return ""
    b = bilan_hypotheses(h_)
    ev = h_["evaluations"]
    teinte = {"CC": "#cdebd6", "C": "#e6f4ea", "N": "#f3f3f3", "I": "#f9dede", "II": "#f1b9b9"}
    tete = "".join(f"<th title='{e(hy['texte'])}'>{e(hy['id'])}</th>" for hy in h_["hypotheses"])
    lignes = "".join(
        f"<tr><td><b>{e(x['id'])}</b> {e(x['texte'])}" + (f" <span class='meta'>[{e(x['ref'])}]</span>" if x["ref"] else "")
        + (f" <span class='meta'>({t('non diagnostique')})</span>" if x["id"] in b["non_diagnostiques"] else "") + "</td>"
        + "".join(f"<td style='text-align:center;background:{teinte.get(ev.get(x['id'], {}).get(hy['id']), '#fff')}'>"
                  f"{e(ev.get(x['id'], {}).get(hy['id'], '—'))}</td>" for hy in h_["hypotheses"]) + "</tr>"
        for x in h_["elements"])
    rang = "".join(f"<li><b>{e(hy['id'])}</b> {e(hy['texte'])} — {t('incohérence')} {hy['incoherence']}, "
                   f"{hy['coherents']} {t('élément(s) cohérent(s)')}</li>" for hy in b["classement"])
    return (f"<h2>{t('Hypothèses concurrentes')}</h2><p class='meta'>{t('Méthode ACH (analyse des hypothèses concurrentes) : chaque élément est confronté à chaque hypothèse ; la plus solide est celle que le moins d’éléments contredisent. CC très cohérent · C cohérent · N neutre · I incohérent · II très incohérent.')}</p>"
            f"<table><thead><tr><th>{t('Élément')}</th>{tete}</tr></thead><tbody>{lignes}</tbody></table>"
            f"<ol>{rang}</ol>")


# --------------------------------------------------------------------------- 1.7 : note de synthèse (une page)
CONFIANCE = {  # échelle d'estimation (inspirée de la norme ICD 203)
    "quasi-certain": ("quasi certain", "95–99 %", "almost certain"),
    "tres-probable": ("très probable", "80–95 %", "very likely"),
    "probable": ("probable", "55–80 %", "likely"),
    "egal": ("à peu près aussi probable qu'improbable", "45–55 %", "roughly even chance"),
    "improbable": ("improbable", "20–45 %", "unlikely"),
    "tres-improbable": ("très improbable", "5–20 %", "very unlikely"),
    "quasi-exclu": ("quasiment exclu", "1–5 %", "remote"),
}


def charger_synthese(d):
    s_ = charger_json(d / "synthese.json", {})
    s_.setdefault("conclusion", "")
    s_.setdefault("confiance", "")
    s_.setdefault("elements", [])
    s_.setdefault("recommandations", "")
    return s_


def page_synthese(d, meta, langue="fr"):
    t = traducteur(langue)
    e = html.escape
    s_ = charger_synthese(d)
    conf = CONFIANCE.get(s_["confiance"])
    echelle = "".join(f"<span class='cran{' sel' if k == s_['confiance'] else ''}' title='{e(v[1])}'>"
                      f"{e(v[2] if langue == 'en' else v[0])}</span>" for k, v in CONFIANCE.items())
    preuves = registre_lignes(d)
    sels = selecteurs(d)
    cotees = sum(1 for s in sels if s.get("cotation"))
    hyp = bilan_hypotheses(charger_hypotheses(d))["classement"]
    st = style_rapport()
    return f"""<!DOCTYPE html><html lang="{langue}"><head><meta charset="utf-8"><title>{e(t('Note de synthèse'))} — {e(meta['nom'])}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:800px;margin:auto;padding:28px;color:#222;line-height:1.5}}
h1{{margin:0;font-size:22px}} .bandeau{{border-left:6px solid {st['couleur']};padding:4px 14px;margin:18px 0}}
.concl{{font-size:17px;background:#f7f4f4;border:1px solid #e3d9da;border-radius:6px;padding:14px 16px}}
.echelle{{display:flex;gap:3px;margin:8px 0;flex-wrap:wrap}} .cran{{font-size:11px;padding:4px 6px;background:#eee;border-radius:4px;color:#666}}
.cran.sel{{background:{st['couleur']};color:#fff;font-weight:700}} h2{{font-size:15px;color:{st['couleur']};text-transform:uppercase;letter-spacing:.05em;margin-top:22px}}
.meta{{color:#666;font-size:12.5px}} @page{{size:A4;margin:16mm}}</style></head><body>
<h1>{e(t('Note de synthèse'))} — {e(meta['nom'])}</h1>
<p class="meta">{e(st.get('organisation') or 'Kitsune')} · {e(horodatage())}</p>
<h2>{e(t('Conclusion'))}</h2><div class="concl">{e(s_['conclusion'] or t('(à rédiger)'))}</div>
<h2>{e(t('Niveau de confiance'))}</h2>
<div class="echelle">{echelle}</div>
<p class="meta">{e(((conf[2] if langue == 'en' else conf[0]) + ' (' + conf[1] + ')') if conf else t('non précisé'))}</p>
<h2>{e(t('Éléments clés'))}</h2><ol>{''.join(f'<li>{e(x)}</li>' for x in s_['elements'][:5]) or '<li>—</li>'}</ol>
{f"<h2>{e(t('Hypothèse retenue'))}</h2><p>{e(hyp[0]['texte'])} <span class='meta'>({e(t('la moins contredite sur'))} {len(hyp)})</span></p>" if len(hyp) >= 2 and hyp[0]['incoherence'] < hyp[1]['incoherence'] else ''}
{f"<h2>{e(t('Recommandations'))}</h2><p>{e(s_['recommandations'])}</p>" if s_['recommandations'] else ''}
<h2>{e(t('Base'))}</h2><p class="meta">{len(preuves)} {e(t('preuve(s) au registre'))}, {len(sels)} {e(t('piste(s)'))} {e(t('dont'))} {cotees} {e(t('cotée(s)'))}.
{e(t('Le rapport complet détaille les sources, la chronologie et le registre des preuves.'))}</p>
{f'<p class="meta" style="margin-top:30px;border-top:1px solid #ddd;padding-top:6px">{e(st["mentions"])}</p>' if st.get('mentions') else ''}
</body></html>"""


def cmd_synthese(a):
    d, meta = resoudre(a.enquete)
    s_ = charger_synthese(d)
    modif = False
    if a.conclusion is not None:
        s_["conclusion"], modif = a.conclusion.strip(), True
    if a.confiance:
        s_["confiance"], modif = a.confiance, True
    if a.cle:
        s_["elements"], modif = [x.strip() for x in a.cle if x.strip()], True
    if a.recommandations is not None:
        s_["recommandations"], modif = a.recommandations.strip(), True
    if modif:
        (d / "synthese.json").write_text(json.dumps(s_, ensure_ascii=False, indent=2), encoding="utf-8")
        journal(d, "Note de synthèse mise à jour")
        ok("Synthèse enregistrée.")
    if not a.generer:
        conf = CONFIANCE.get(s_["confiance"])
        print(coul("Conclusion : ", "1") + (s_["conclusion"] or "—"))
        print(coul("Confiance  : ", "1") + (f"{conf[0]} ({conf[1]})" if conf else "—"))
        for i, x in enumerate(s_["elements"], 1):
            print(f"  {i}. {x}")
        if not modif:
            info('Rédiger : enquete synthese --conclusion "…" --confiance probable --cle "…" --cle "…" --cle "…" ; produire : --generer [--pdf]')
        return
    if not s_["conclusion"]:
        avert("Conclusion vide : la note est produite avec « à rédiger ».")
    sortie = d / "exports" / f"synthese_{horodatage_fichier()}{'_en' if a.langue == 'en' else ''}.html"
    sortie.write_text(page_synthese(d, meta, a.langue), encoding="utf-8")
    journal(d, f"Note de synthèse : `{sortie.relative_to(d)}`")
    ok(f"Note de synthèse : {sortie}")
    if a.pdf and shutil.which("weasyprint"):
        subprocess.run(["weasyprint", "--quiet", str(sortie), str(sortie.with_suffix(".pdf"))], capture_output=True, timeout=300)
        if sortie.with_suffix(".pdf").is_file():
            ok(f"PDF : {sortie.with_suffix('.pdf')}")


# --------------------------------------------------------------------------- 1.7 : rapport caviardé
RE_CAV_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}")
RE_CAV_TEL = re.compile(r"(?<![\w+/])(?:\+\d{1,3}[\s.-]?(?:\(0\)\s?)?\d(?:[\s.-]?\d{2,3}){3,5}|0[1-9](?:[\s.-]?\d{2}){4})(?![\w/])")
RE_CAV_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,3})?\b")
RE_CAV_IP = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
TYPES_CAVIARDES = ("personne", "email", "telephone", "adresse", "coordonnees", "ip", "crypto")


def valeurs_a_caviarder(d, garder=()):
    garder = {g.strip().upper() for g in garder if g.strip()}
    vals = set()
    for s in selecteurs(d):
        if s["id"] in garder:
            continue
        if s["type"] in TYPES_CAVIARDES or s["statut"] == "ecarte":
            v = s["valeur"].strip()
            if len(v) >= 3:
                vals.add(v)
    gardees = {s["valeur"].strip().lower() for s in selecteurs(d) if s["id"] in garder}
    return sorted(vals, key=len, reverse=True), gardees


def caviarder_texte(t, valeurs, gardees, mot="[caviardé]"):
    for v in valeurs:
        t = re.sub(re.escape(v), mot, t, flags=re.I)

    def si(m, rempl):
        return m.group(0) if m.group(0).lower() in gardees else rempl

    def courriel(m):
        if m.group(0).lower() in gardees:
            return m.group(0)
        local, dom = m.group(0).split("@", 1)
        return f"{local[0]}•••@•••.{dom.rsplit('.', 1)[-1]}"
    t = RE_CAV_EMAIL.sub(courriel, t)
    t = RE_CAV_IBAN.sub(lambda m: si(m, mot), t)
    t = RE_CAV_TEL.sub(lambda m: si(m, mot), t)
    t = RE_CAV_IP.sub(lambda m: si(m, mot), t)
    return t


def _caviarder_noeud(brut, valeurs, gardees, mot):
    clair = html.unescape(brut)
    masque = caviarder_texte(clair, valeurs, gardees, mot)
    return brut if masque == clair else html.escape(masque, quote=False)


def caviarder_html(page, valeurs, gardees, mot="[caviardé]"):
    """Caviarde le texte affiché (y compris le graphe SVG), jamais les empreintes ni le style."""
    morceaux = re.split(r"(?is)(<code\b.*?</code>|<style\b.*?</style>|<script\b.*?</script>)", page)
    for i in range(0, len(morceaux), 2):
        m_ = morceaux[i]
        m_ = re.sub(r"(?i)href=[\"'](?:mailto|tel):[^\"']*[\"']", 'href="#"', m_)
        m_ = re.sub(r"(?i)(href=[\"'])([^\"']*)([\"'])",
                    lambda m: m.group(1) + (m.group(2) if m.group(2).startswith("#") else "#") + m.group(3), m_)
        m_ = re.sub(r">([^<>]+)<", lambda m: ">" + _caviarder_noeud(m.group(1), valeurs, gardees, mot) + "<", m_)
        m_ = re.sub(r"(?i)(title=[\"'])([^\"']*)", lambda m: m.group(1) + caviarder_texte(m.group(2), valeurs, gardees, mot), m_)
        morceaux[i] = m_
    return "".join(morceaux)


# --------------------------------------------------------------------------- 1.7 : durée de conservation
FICHIER_PURGES = "_purges.csv"


def derniere_activite(d):
    dates = [f.stat().st_mtime for f in (d / "journal.md", d / "enquete.json", d / "notes" / "notes.md") if f.is_file()]
    return dt.datetime.fromtimestamp(max(dates), dt.timezone.utc) if dates else None


def a_conserver():
    """Enquêtes et archives dont la durée de conservation est dépassée (réglage conservation_mois)."""
    mois = int(CFG.get("conservation_mois") or 0)
    if mois <= 0:
        return []
    limite = maintenant() - dt.timedelta(days=round(mois * 30.44))
    res = []
    vues = set()
    for f in sorted(racine().glob("*/enquete.json")):
        d = f.parent
        if d.name.startswith("_"):
            continue
        try:
            meta = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        vues.add(d.name)
        if (active() or {}).get("slug") == d.name or session_ouverte(d.name):
            continue
        jusqu = meta.get("conserver_jusqu_au") or ""
        if jusqu and jusqu >= maintenant().date().isoformat():
            continue
        der = derniere_activite(d)
        if der and der < limite:
            res.append({"slug": d.name, "nom": meta.get("nom", d.name), "type": "enquête", "derniere": der.strftime("%Y-%m-%d"),
                        "chiffree": est_chiffree(d.name)})
    for x_ in index_coffres():
        s_ = x_.get("slug", "")
        if not s_ or s_ in vues:
            continue
        c = dossier_coffres() / s_
        if c.is_dir() and dt.datetime.fromtimestamp(c.stat().st_mtime, dt.timezone.utc) < limite:
            res.append({"slug": s_, "nom": s_, "type": "enquête chiffrée verrouillée",
                        "derniere": dt.datetime.fromtimestamp(c.stat().st_mtime).strftime("%Y-%m-%d"), "chiffree": True})
    arch = racine() / "_archives"
    for f in sorted(arch.glob("*.tar.gz*")) if arch.is_dir() else []:
        if f.suffix == ".sha256":
            continue
        if dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc) < limite:
            res.append({"slug": f.name, "nom": f.name, "type": "archive",
                        "derniere": dt.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d"), "chiffree": f.suffix == ".gpg"})
    return res


def effacer_fichier(f):
    if shutil.which("shred"):
        subprocess.run(["shred", "-u", "-z", "-n", "1", str(f)], capture_output=True, timeout=600)
    if f.exists() or f.is_symlink():
        f.unlink()


def effacer_dossier(p):
    if not p.exists():
        return
    for f in sorted(p.rglob("*"), reverse=True):
        try:
            if f.is_file() and not f.is_symlink():
                effacer_fichier(f)
        except OSError:
            pass
    shutil.rmtree(p, ignore_errors=True)


def cmd_conservation(a):
    if a.action == "regle":
        if a.valeur is None or not a.valeur.isdigit():
            erreur("Usage : enquete conservation regle MOIS (0 = pas de contrôle)")
        cfg = charger_json(FICHIER_CONFIG_UTIL, {})
        cfg["conservation_mois"] = int(a.valeur)
        FICHIER_CONFIG_UTIL.parent.mkdir(parents=True, exist_ok=True)
        FICHIER_CONFIG_UTIL.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        CFG["conservation_mois"] = int(a.valeur)
        return ok(f"Durée de conservation : {a.valeur} mois après la dernière activité." if int(a.valeur) else "Contrôle de conservation désactivé.")
    if a.action == "prolonger":
        if not a.valeur or not a.motif:
            erreur('Usage : enquete conservation prolonger NOM --mois 6 --motif "procédure judiciaire en cours"')
        d, meta = charger_meta(a.valeur)
        jusqu = (maintenant() + dt.timedelta(days=round(a.mois * 30.44))).date().isoformat()
        meta["conserver_jusqu_au"], meta["motif_conservation"] = jusqu, a.motif
        sauver_meta(d, meta)
        journal(d, f"Conservation prolongée jusqu'au {jusqu} : {a.motif}")
        return ok(f"« {meta['nom']} » conservée jusqu'au {jusqu}.")
    mois = int(CFG.get("conservation_mois") or 0)
    print(coul("Durée de conservation", "1") + f" : {mois} mois après la dernière activité" if mois else coul("Durée de conservation", "1") + " : pas de contrôle (enquete conservation regle 12)")
    liste = a_conserver()
    for x in liste:
        print(f"  · {x['nom']} ({x['type']}) — dernière activité {x['derniere']}")
    if liste:
        info("Pour chacune : supprimer (enquete purger NOM) ou justifier la conservation (enquete conservation prolonger NOM --mois 6 --motif \"…\").")
    elif mois:
        ok("Aucune enquête au-delà de la durée de conservation.")
    purges = racine() / FICHIER_PURGES
    if purges.is_file():
        print(coul("Registre des suppressions", "1") + f" : {len(lire_csv(purges))} entrée(s) ({purges})")


def cmd_purger(a):
    nom = a.nom.strip()
    arch = racine() / "_archives" / nom
    if arch.is_file():
        cible, type_ = arch, "archive"
    else:
        s_ = slug(nom)
        if (active() or {}).get("slug") == s_ or session_ouverte(s_):
            erreur("Fermez d'abord la session de cette enquête.")
        if not (racine() / s_).exists() and not est_chiffree(s_):
            erreur(f"Enquête ou archive introuvable : {nom}")
        cible, type_ = racine() / s_, "enquête"
        nom = s_
    if a.confirmer != nom:
        if not sys.stdin.isatty():
            erreur(f"Confirmation requise : --confirmer {nom}")
        if input(f"  Suppression DÉFINITIVE. Tapez « {nom} » pour confirmer : ").strip() != nom:
            return info("Suppression annulée.")
    if type_ == "archive":
        effacer_fichier(cible)
        for f in (Path(str(cible) + ".sha256"),):
            if f.is_file():
                f.unlink()
    else:
        if est_chiffree(nom):
            if est_montee(nom):
                demonter_coffre(nom)
            shutil.rmtree(dossier_coffres() / nom, ignore_errors=True)   # contenu chiffré : effacé sans réécriture
            (dossier_coffres() / f"{nom}.json").unlink(missing_ok=True)
        effacer_dossier(cible)
    purges = racine() / FICHIER_PURGES
    lignes = lire_csv(purges)
    lignes.append({"date_utc": horodatage(), "element": nom, "type": type_, "motif": a.motif or "durée de conservation atteinte"})
    ecrire_csv(purges, ["date_utc", "element", "type", "motif"], lignes)
    ok(f"{type_.capitalize()} « {nom} » supprimée. Inscrite au registre des suppressions ({purges.name}).")
    info("Sur un disque SSD, la réécriture n'est pas garantie : la vraie protection est le chiffrement (disque et enquête).")
