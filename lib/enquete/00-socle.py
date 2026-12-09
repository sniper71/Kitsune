# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune — socle : imports, constantes, affichage, configuration, réseau, registre des preuves
# Partie de l'outil `enquete` : les fichiers de lib/enquete/ sont chargés dans l'ordre, dans un même espace de noms.
# noqa: F821  (les noms définis dans les autres parties sont connus à l'exécution)

import argparse
import collections
import math
import zipfile
import base64
import concurrent.futures
import getpass
import csv
import datetime as dt
import email
import email.policy
import hashlib
import ipaddress
import html
import json
import os
import re
import shlex
import shutil
import sqlite3
import tempfile
import subprocess
import sys
import tarfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


# Les outils installés par pipx/uv sont dans ~/.local/bin, absent du PATH quand Kitsune est lancé
# depuis le bureau (icône, interface) : on l'ajoute pour que scans et tests les trouvent toujours.
for _dossier in ("/usr/local/sbin", "/usr/local/bin", str(Path.home() / ".local/bin")):
    if _dossier not in os.environ.get("PATH", "").split(os.pathsep):
        os.environ["PATH"] = _dossier + os.pathsep + os.environ.get("PATH", "")
WS_HOME = Path(os.environ.get("KITSUNE_HOME", Path(__file__).resolve().parent.parent))
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "kitsune"
ACTIVE_FILE = STATE_DIR / "active.json"
PROFILE_REL = Path(".mozilla/firefox/enquete")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0"
REGISTRE_CHAMPS = ["horodatage_utc", "fichier", "sha256", "taille_octets", "source", "note", "chaine"]
SEL_CHAMPS = ["id", "type", "valeur", "statut", "source", "lie_a", "note", "ajoute_le", "cotation"]
# Cotation des sources (« code de l'Amirauté », standard OTAN) : fiabilité de la source + crédibilité de l'information
FIABILITE = {"A": "source complètement fiable", "B": "source habituellement fiable", "C": "source assez fiable",
             "D": "source pas toujours fiable", "E": "source peu fiable", "F": "fiabilité de la source inconnue"}
CREDIBILITE = {"1": "information confirmée par d'autres sources", "2": "information probablement vraie",
               "3": "information possiblement vraie", "4": "information douteuse", "5": "information improbable",
               "6": "véracité de l'information inconnue"}
SEL_TYPES = ["personne", "pseudo", "email", "telephone", "domaine", "ip", "url", "image",
             "organisation", "adresse", "coordonnees", "crypto", "autre"]
STATUTS = {"a_explorer": "à explorer", "en_cours": "en cours", "explore": "exploré", "ecarte": "écarté"}
CHRONO_CHAMPS = ["date", "evenement", "source", "ajoute_le"]

DEFAULT_CONFIG = {
    "racine": "~/Enquetes",
    "url_verif_ip": "https://ipinfo.io/json",
    "interfaces_vpn": ["wg", "tun", "tap", "proton", "mullvad", "nordlynx", "pvpn"],
    "vpn_obligatoire": True,
    "firejail": "auto",
    "langue_par_defaut": "en-US",
    "fuseau_par_defaut": "UTC",
    "empreinte_defaut": "pays",
    "capture_auto": True,
    "rappel_pause_min": 90,
    "ocr_captures": True,
    "conservation_mois": 12,
}

TYPES = {
    "personne": "Personne physique (nom, prénom, entourage)",
    "pseudo": "Pseudonyme / nom d'utilisateur",
    "email": "Adresse e-mail",
    "telephone": "Numéro de téléphone",
    "domaine": "Nom de domaine, site web, infrastructure",
    "image": "Image ou vidéo (géolocalisation, vérification)",
    "organisation": "Entreprise, association, organisation",
}

COULEURS = {
    "rouge": "#c0392b", "bleu": "#2471a3", "vert": "#1e8449", "violet": "#7d3c98",
    "orange": "#ca6f1e", "turquoise": "#117a65", "rose": "#c2185b", "gris": "#566573",
}

CHECKLIST_SESSION = [
    "J'utilise la persona prévue pour CETTE enquête, et aucune autre.",
    "Je n'ouvrirai aucun compte personnel (mail, réseaux, banque…) dans cette session.",
    "Je n'interagirai pas avec la cible (pas de like, d'abonnement, de message, de vue de story).",
    "Je consigne mes pistes au fil de l'eau et je range chaque élément collecté dans preuves/.",
]


# --------------------------------------------------------------------------- affichage
def _tty():
    return sys.stdout.isatty()


def coul(texte, code):
    return f"\033[{code}m{texte}\033[0m" if _tty() else texte


def info(m):
    print(coul("[i] ", "36") + m)


def ok(m):
    print(coul("[ok] ", "32") + m)


def avert(m):
    print(coul("[!] ", "33") + m, file=sys.stderr)


def erreur(m, code=1):
    print(coul("[x] ", "31") + m, file=sys.stderr)
    sys.exit(code)


def maintenant():
    return dt.datetime.now(dt.timezone.utc)


def horodatage():
    return maintenant().strftime("%Y-%m-%d %H:%M:%S UTC")


def horodatage_fichier():
    return maintenant().strftime("%Y%m%dT%H%M%SZ")


# --------------------------------------------------------------------------- configuration
# Petit cache en mémoire pour l'interface : un calcul n'est refait que si l'un des fichiers dont il dépend a changé.
_CACHE_FICHIERS = {}


def signature_fichiers(chemins):
    sig = []
    for p in chemins:
        try:
            st = p.stat()
            sig.append((str(p), st.st_mtime_ns, st.st_size))
        except OSError:
            sig.append((str(p), 0, 0))
    return tuple(sig)


def en_cache(cle, chemins, calcul):
    sig = signature_fichiers(chemins)
    deja = _CACHE_FICHIERS.get(cle)
    if deja and deja[0] == sig:
        return deja[1]
    res = calcul()
    if len(_CACHE_FICHIERS) > 200:
        _CACHE_FICHIERS.clear()
    _CACHE_FICHIERS[cle] = (sig, res)
    return res


def charger_config():
    cfg = dict(DEFAULT_CONFIG)
    for p in (WS_HOME / "config.json", Path.home() / ".config/kitsune/config.json"):
        if p.is_file():
            try:
                cfg.update(json.loads(p.read_text(encoding="utf-8")))
            except json.JSONDecodeError as e:
                avert(f"Configuration illisible {p} : {e}")
    return cfg


CFG = charger_config()


def racine():
    r = Path(os.path.expanduser(str(CFG["racine"])))
    r.mkdir(parents=True, exist_ok=True)
    try:
        if r.stat().st_mode & 0o077:
            os.chmod(r, 0o700)   # dossier des enquêtes lisible par vous seul
    except OSError:
        pass
    return r


def slug(nom):
    s = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9_-]+", "-", s).strip("-")


def charger_meta(nom):
    d = racine() / slug(nom)
    f = d / "enquete.json"
    if not f.is_file():
        if coffre_verrouille(slug(nom)):
            erreur(f"L'enquête « {nom} » est chiffrée et verrouillée. Déverrouillez-la : enquete deverrouiller {slug(nom)}")
        erreur(f"Enquête « {nom} » introuvable dans {racine()}. Voir : enquete liste")
    return d, json.loads(f.read_text(encoding="utf-8"))


def sauver_meta(d, meta):
    (d / "enquete.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def journal(d, msg):
    with open(d / "journal.md", "a", encoding="utf-8") as f:
        f.write(f"- `{horodatage()}` — {msg}\n")


def active():
    if ACTIVE_FILE.is_file():
        try:
            return json.loads(ACTIVE_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
    return None


# ---- sessions « VPN isolé » (espace réseau propre) : plusieurs peuvent être ouvertes en même temps
DOSSIER_SESSIONS = STATE_DIR / "sessions"
NETNS = "/usr/local/sbin/kitsune-netns"


def sessions_isolees():
    res = {}
    if DOSSIER_SESSIONS.is_dir():
        for f in DOSSIER_SESSIONS.glob("*.json"):
            try:
                x = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if Path("/run/netns").is_dir() and not Path(f"/run/netns/kit-{x.get('vpn_isole')}").exists() \
                    and time.time() - float(x.get("debut_epoch") or 0) > 120:
                f.unlink(missing_ok=True)      # espace disparu (redémarrage) : session périmée
                continue
            res[f.stem] = x
    return res


def session_ouverte(s_):
    return (active() or {}).get("slug") == s_ or s_ in sessions_isolees()


def netns(action, nom):
    """Appelle l'utilitaire root kitsune-netns (sudo sans mot de passe, arguments contrôlés)."""
    if not Path(NETNS).is_file():
        raise RuntimeError("kitsune-netns absent (relancez install.sh)")
    r = subprocess.run(["sudo", "-n", NETNS, action, nom], capture_output=True, text=True, errors="replace", timeout=60)
    if r.returncode not in (0, 3):
        raise RuntimeError((r.stderr or r.stdout).strip() or f"échec ({r.returncode})")
    return r.stdout.strip()


def resoudre(nom_opt):
    """Enquête désignée par -e, sinon l'enquête active."""
    if nom_opt:
        return charger_meta(nom_opt)
    a = active()
    if a:
        return charger_meta(a["slug"])
    erreur("Aucune enquête active. Précisez -e NOM, ou ouvrez-en une : enquete ouvrir NOM")


def demander(question, defaut="", choix=None):
    if not sys.stdin.isatty():
        return defaut
    suffixe = f" [{defaut}]" if defaut else ""
    while True:
        r = input(f"  {question}{suffixe} : ").strip() or defaut
        if choix and r not in choix:
            print("    Choix possibles : " + ", ".join(choix))
            continue
        return r


def oui_non(question, defaut=False):
    if not sys.stdin.isatty():
        return defaut
    r = input(f"  {question} [{'O/n' if defaut else 'o/N'}] : ").strip().lower()
    return defaut if not r else r in ("o", "oui", "y", "yes")


# --------------------------------------------------------------------------- réseau
def interfaces_vpn():
    base = Path("/sys/class/net")
    if not base.is_dir():
        return []
    res = []
    for n in os.listdir(base):
        if any(n.startswith(p) for p in CFG["interfaces_vpn"]):
            try:
                etat = (base / n / "operstate").read_text().strip()
            except OSError:
                etat = "unknown"
            if etat in ("up", "unknown"):  # WireGuard rapporte « unknown »
                res.append(n)
    return sorted(res)


def ip_publique():
    try:
        req = urllib.request.Request(CFG["url_verif_ip"], headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        pays = data.get("country") or data.get("country_iso") or data.get("countryCode") or ""
        ip_publique.fuseau = data.get("timezone") or data.get("time_zone") or None
        return data.get("ip") or data.get("query"), (pays.upper() or None), None
    except Exception as e:  # noqa: BLE001 — on veut juste un message lisible
        return None, None, str(e)


def verifier_reseau(meta, exiger_vpn, forcer):
    problemes = []
    vpns = interfaces_vpn()
    attendue = (meta or {}).get("vpn")
    if attendue:
        if attendue in vpns:
            ok(f"Interface VPN dédiée présente : {attendue}")
        else:
            problemes.append(f"L'interface VPN dédiée « {attendue} » n'est pas active "
                             f"(actives : {', '.join(vpns) or 'aucune'}).")
    elif vpns:
        ok("VPN actif : " + ", ".join(vpns))
    elif exiger_vpn:
        problemes.append("Aucune interface VPN active détectée.")
    else:
        avert("Aucun VPN détecté (VPN non exigé).")

    ip, pays, err = ip_publique()
    if ip:
        info(f"IP publique de sortie : {ip} — pays : {pays or '?'}")
    else:
        avert(f"Impossible de vérifier l'IP publique ({err}).")
    attendu = (meta or {}).get("pays")
    if attendu and pays and pays != attendu.upper():
        problemes.append(f"Pays de sortie {pays} ≠ pays prévu pour cette enquête ({attendu}).")
    if attendu and not pays and exiger_vpn:
        problemes.append(f"Pays de sortie impossible à vérifier (prévu : {attendu}).")

    if problemes:
        for p in problemes:
            avert(p)
        if not forcer:
            erreur("Contrôles réseau non satisfaits. Corrigez, ou relancez avec --forcer en connaissance de cause.")
        avert("Poursuite forcée : ce sera consigné dans le journal.")
    return {"vpn": vpns, "ip": ip, "pays": pays, "fuseau": getattr(ip_publique, "fuseau", None), "problemes": problemes}


# --------------------------------------------------------------------------- preuves
def sha256_fichier(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def calc_chaine(precedente, champs):
    return hashlib.sha256((precedente + "|" + "|".join(champs)).encode("utf-8")).hexdigest()


def registre_lignes(d):
    f = d / "preuves" / "registre.csv"
    if not f.is_file():
        return []
    with open(f, newline="", encoding="utf-8") as h:
        return list(csv.DictReader(h))


def enregistrer_preuve(d, chemin, source="", note=""):
    f = d / "preuves" / "registre.csv"
    lignes = registre_lignes(d)
    prec = lignes[-1]["chaine"] if lignes else "0" * 64
    rel = chemin.resolve().relative_to(d.resolve()).as_posix()
    empreinte = sha256_fichier(chemin)
    champs = [horodatage(), rel, empreinte, str(chemin.stat().st_size), source, note]
    nouveau = not f.is_file()
    with open(f, "a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nouveau:
            w.writerow(REGISTRE_CHAMPS)
        w.writerow(champs + [calc_chaine(prec, champs)])
    journal(d, f"Preuve enregistrée : `{rel}` (sha256 {empreinte[:16]}…){' — ' + source if source else ''}")
    return empreinte
