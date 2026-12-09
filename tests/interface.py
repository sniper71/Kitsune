#!/usr/bin/env python3
"""Kitsune — essai de l'interface : ouvre chaque vue et chaque onglet, ouvre les principales fenêtres,
bascule en anglais, et échoue à la moindre erreur JavaScript. Usage : python3 tests/interface.py PORT JETON ENQUETE"""
import asyncio
import sys

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("playwright absent : essai de l'interface ignoré (pip install playwright && playwright install chromium)")
    sys.exit(0)

PORT, JETON, ENQ = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = f"http://127.0.0.1:{PORT}/?t={JETON}"
ONGLETS = ["pistes", "recherche", "fiches", "scans", "preuves", "chrono", "graphe", "carte", "hypotheses", "notes", "rapports", "journal"]
FENETRES = ["fenetreNouvelle()", "fenetreReglages()", "voirVariantes()", "voirTraceurs(false)", "voirAuteurs()",
            "historique('exemple.org')", "deplier('https://bit.ly/x', 'S001')", "prolonger('x')", "sosies('exemple.org')", "voirErreurs()",
            "fenetreRetour()", "fenetreMaj()", "visite(0)", "visite(3)", "visite(8)", "visite(99)", "horsLigne()", "archivePublique('P1')"]


async def main():
    erreurs = []
    async with async_playwright() as p:
        try:
            nav = await p.chromium.launch(args=["--no-sandbox"])
        except Exception as e:  # noqa: BLE001
            print(f"chromium indisponible ({str(e)[:80]}) : essai de l'interface ignoré")
            return 0
        page = await nav.new_page(viewport={"width": 1400, "height": 900})
        page.on("pageerror", lambda e: erreurs.append(f"{page.url.split('#')[-1]} : {e}"))
        page.on("console", lambda m: m.type == "error" and "Failed to load resource" not in m.text and erreurs.append(f"console : {m.text}"))
        vues = [""] + [f"#/{ENQ}/{o}" for o in ONGLETS] + ["#/personas", "#/formation"]
        for v in vues:
            await page.goto(BASE + v)
            await page.wait_for_timeout(700)
            if v == "" and not await page.query_selector(".visite-bulle"):
                erreurs.append("la visite guidée ne s'ouvre pas au premier lancement")
            await page.evaluate("document.querySelectorAll('.visite-trou,.visite-bulle').forEach(v => v.remove())")
        await page.goto(BASE + f"#/{ENQ}/pistes")
        await page.wait_for_timeout(700)
        for f in FENETRES:
            try:
                await page.evaluate(f)
            except Exception as e:  # noqa: BLE001
                erreurs.append(f"{f} : {str(e)[:150]}")
            await page.wait_for_timeout(400)
            await page.evaluate("document.querySelectorAll('.voile,.visite-trou,.visite-bulle').forEach(v => v.remove())")
        await page.evaluate("localStorage.setItem('kitsune-langue', 'en')")
        for v in ["", f"#/{ENQ}/rapports", f"#/{ENQ}/hypotheses"]:
            await page.goto(BASE + v)
            await page.wait_for_timeout(700)
        await page.evaluate("localStorage.setItem('kitsune-langue', 'fr')")
        await nav.close()
    for e in erreurs:
        print("ERREUR " + e)
    print(f"Interface : {len(vues) + 3} vue(s) et {len(FENETRES)} fenêtre(s) ouvertes, {len(erreurs)} erreur(s) JavaScript")
    return 1 if erreurs else 0

sys.exit(asyncio.run(main()))
