#!/usr/bin/env bash
# Kitsune — essai de bout en bout, sans réseau ni VM : à lancer avant chaque publication (et par GitHub Actions).
#   bash tests/essai.sh
set -euo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
T="$(mktemp -d)"; trap 'python3 "$ICI/bin/kitsune-ui" --arreter >/dev/null 2>&1 || true; rm -rf "$T"' EXIT
export HOME="$T" XDG_STATE_HOME="$T/etat" XDG_CONFIG_HOME="$T/config" KITSUNE_HOME="$ICI"
mkdir -p "$XDG_CONFIG_HOME/kitsune"
echo '{"vpn_obligatoire": false, "capture_auto": true}' > "$XDG_CONFIG_HOME/kitsune/config.json"
E() { python3 "$ICI/bin/enquete" "$@"; }
n=0; etape() { n=$((n + 1)); printf '\n\033[1m%2d. %s\033[0m\n' "$n" "$*"; }
attendu() { grep -- "$1" >/dev/null || { echo "ÉCHEC : « $1 » attendu"; exit 1; }; }

etape "Syntaxe des scripts et du code"
for f in "$ICI"/install.sh "$ICI"/preparer-image.sh "$ICI"/publier.sh "$ICI"/reseau/killswitch.sh $(grep -l '^#!.*bash' "$ICI"/systeme/* 2>/dev/null); do bash -n "$f"; done
python3 -m py_compile "$ICI/bin/enquete" "$ICI/bin/kitsune-ui" "$ICI"/lib/enquete/*.py; rm -rf "$ICI/bin/__pycache__" "$ICI/lib/enquete/__pycache__"
python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('$ICI/formation/*/exercice.json') + glob.glob('$ICI/firefox/*.json') + ['$ICI/firefox/capture/manifest.json']]"

etape "Démonstration, registre, rapport signé"
E demo >/dev/null
E verifier -e demo | attendu "Registre intègre"
E rapport -e demo --signer | attendu "Rapport signé"

etape "Capture automatique (fichier déposé par l'extension) et historique"
E nouvelle "Essai A" -t pseudo -p "" --pays DE --vpn "" -d essai -s jdoe --en-clair >/dev/null
E ouvrir essai-a -y --essai --forcer >/dev/null 2>&1
grep -q 'intl.accept_languages", "de-DE' "$T/Enquetes/essai-a/navigateur/.mozilla/firefox/enquete/user.js"
test -f "$T/Enquetes/essai-a/navigateur/.mozilla/firefox/enquete/extensions/capture@kitsune.local.xpi"
mkdir -p "$T/Enquetes/essai-a/navigateur/Downloads/kitsune-auto"
echo '{"url":"https://exemple.test/profil","titre":"Profil","date":"2026-01-01T10:00:00Z","html":"<p>contact jdoe@exemple.test</p>","image":""}' \
  > "$T/Enquetes/essai-a/navigateur/Downloads/kitsune-auto/1_1.json"
python3 -c "import json,time;json.dump({'slug':'essai-a','debut_epoch':time.time()},open('$XDG_STATE_HOME/kitsune/active.json','w'))" 2>/dev/null \
  || { mkdir -p "$XDG_STATE_HOME/kitsune"; python3 -c "import json,time;json.dump({'slug':'essai-a','debut_epoch':time.time()},open('$XDG_STATE_HOME/kitsune/active.json','w'))"; }
E fermer | attendu "versée(s) aux preuves"

etape "Croisement et recherche"
E nouvelle "Essai B" -t email -p "" --pays "" --vpn "" -d essai -s "x@exemple.test" --en-clair >/dev/null
E ajouter -e essai-b pseudo "@JDoe" 2>&1 | attendu "aussi dans l'enquête essai-a"
E chercher jdoe@exemple.test --toutes | attendu "captures/auto"

etape "Cotation et exports"
E coter -e essai-a S001 B2 | attendu "B2"
for f in graphml maltego misp; do E exporter -e essai-a "$f" | attendu "Export $f"; done

etape "Formation : exercice 1 de bout en bout"
E formation commencer 1 >/dev/null
E scan -e formation-01-hameconnage eml "$T/Enquetes/formation-01-hameconnage/materiel/message.eml" >/dev/null
grep -q "203.0.113.45" "$T"/Enquetes/formation-01-hameconnage/exports/scans/*/analyse-eml.txt
E formation repondre 1 q5 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2 | attendu "Bonne réponse"

etape "Réglages, contrôle qualité, temps passé"
E modifier -e essai-a --empreinte uniforme --pays FR | attendu "empreinte : pays → uniforme"
E controle -e essai-a | attendu "Contrôle qualité"

etape "Sauvegarde chiffrée et restauration sur un poste vierge"
mkdir -p "$T/usb"
printf 'phrase-de-passe-essai\n' | E sauvegarder --toutes --vers "$T/usb" --mdp-stdin | attendu "Sauvegarde chiffrée"
V="$T/vierge"; mkdir -p "$V"
printf 'phrase-de-passe-essai\n' | HOME="$V" XDG_STATE_HOME="$V/etat" XDG_CONFIG_HOME="$V/config" E restaurer "$T"/usb/*.tar.gpg --mdp-stdin | attendu "Restaurée : essai-a"

etape "Transmission chiffrée et signée à un collègue"
C="$T/collegue"; mkdir -p "$C/config/kitsune"; cp "$XDG_CONFIG_HOME/kitsune/config.json" "$C/config/kitsune/"
HOME="$C" XDG_STATE_HOME="$C/etat" XDG_CONFIG_HOME="$C/config" E signature init --nom "Collegue" >/dev/null
( cd "$T" && HOME="$C" XDG_STATE_HOME="$C/etat" XDG_CONFIG_HOME="$C/config" E signature exporter >/dev/null && mv cle-publique-*.asc collegue.asc )
( cd "$T" && E signature exporter >/dev/null && mv cle-publique-*.asc moi.asc )
E transmettre -e essai-a --pour "$T/collegue.asc" | attendu "Paquet prêt"
HOME="$C" XDG_STATE_HOME="$C/etat" XDG_CONFIG_HOME="$C/config" E signature importer "$T/moi.asc" >/dev/null
HOME="$C" XDG_STATE_HOME="$C/etat" XDG_CONFIG_HOME="$C/config" E recevoir "$T"/Enquetes/essai-a/exports/transmissions/*.kitsune | attendu "Signature valide"

etape "Géolocalisation : soleil, Overpass, recherche inversée"
E soleil 48.8566 2.3522 2024-06-21 --heure 13:50 | attendu "178"
E overpass enseigne --texte "Boulangerie" | attendu "overpass-turbo.eu/?Q="
E formation commencer 2 >/dev/null
E recherche-image -e formation-02-photo materiel/photo-vacances.jpg | attendu "recherche-inversee"

etape "Outils personnalisés, style des rapports, frise, diagnostics"
cp "$ICI/guides/outils-perso.exemple.json" "$HOME/.config/kitsune/outils-perso.json" 2>/dev/null || {
  mkdir -p "$HOME/.config/kitsune"; cp "$ICI/guides/outils-perso.exemple.json" "$HOME/.config/kitsune/outils-perso.json"; }
E outils-perso | attendu "curl-entetes"
E style-rapport --organisation "Essai SARL" --mentions "Confidentiel" --couleur "#1f4e79" | attendu "Essai SARL"
E rapport -e essai-a >/dev/null && grep -q "Essai SARL" "$(ls -t "$T"/Enquetes/essai-a/exports/rapport_*.html | head -1)"
E style-rapport --reinitialiser >/dev/null
{ E reseau 2>&1 || true; } | attendu "Diagnostic réseau"   # sans réseau en essai : il doit seulement aller au bout
E version | attendu "Kitsune installé"

etape "Organisation (1.6) : recherche universelle, tâches, notes liées, profil horaire, variantes, photos"
E analyser "lune.rousse@exemple.test" --sans-scan -e essai-a | attendu "email"
E tache ajouter "Vérifier le registre" --pour 2000-01-01 -e essai-a >/dev/null
E tache -e essai-a | attendu "RETARD"
E tache fait T001 -e essai-a >/dev/null && E tache -e essai-a | attendu "T001"
for h in "2024-05-02 22:15" "2024-05-03 23:40" "2024-05-04 21:05"; do E chrono -e essai-a "$h" "message" -s essai >/dev/null; done
E profil-horaire -e essai-a | attendu "22"
printf 'Voir S001 et P1.\n' >> "$T/Enquetes/essai-a/notes/notes.md"
E rapport -e essai-a >/dev/null && grep -q 'href="#S001"' "$(ls -t "$T"/Enquetes/essai-a/exports/rapport_*.html | head -1)"
mkdir -p "$T/Enquetes/essai-a/captures/pages"; echo "profils : jdoe_42 et j.doe" > "$T/Enquetes/essai-a/captures/pages/variantes.txt"
E variantes -e essai-a | attendu "jdoe_42"
if python3 -c "import PIL" 2>/dev/null; then
  F2="$T/Enquetes/formation-02-photo"; mkdir -p "$F2/preuves"
  python3 -c "from PIL import Image; i=Image.open('$F2/materiel/photo-vacances.jpg'); w,h=i.size; i.crop((w//50,h//50,w-w//50,h-h//50)).resize((w*2//3,h*2//3)).save('$F2/preuves/recadree.jpg',quality=60)"
  E similaires -e formation-02-photo | attendu "distance"
fi

etape "Sécurité (1.6) : mode flou, sortie Tor, rappel de pause, site à jour"
E modifier -e essai-a --flou oui --sortie tor >/dev/null
E ouvrir essai-a -y --essai --forcer >/dev/null 2>&1
grep -q 'network.proxy.socks_port", 9050' "$T/Enquetes/essai-a/navigateur/.mozilla/firefox/enquete/user.js"
grep -q 'data-kitsune-net' "$T/Enquetes/essai-a/navigateur/.mozilla/firefox/enquete/chrome/userContent.css"
E modifier -e essai-a --flou non --sortie vpn >/dev/null
E pause 45 | attendu "45 min"
for paire in "guide-utilisateur.html:guide.html" "guide-utilisateur.en.html:guide.en.html"; do
  sed -e 's#\.\./branding/logo-96\.png#logo-96.png#g' -e 's#href="guide-utilisateur\.en\.html"#href="guide.en.html"#g' \
      -e 's#href="guide-utilisateur\.html"#href="guide.html"#g' "$ICI/guides/${paire%%:*}" | cmp -s - "$ICI/docs/${paire##*:}" \
    || { echo "ÉCHEC : docs/ pas à jour (bash docs/maj-site.sh)"; exit 1; }
done

etape "Pivots (1.7) : dater, déplier, photos de profil"
E dater "https://www.tiktok.com/@a/video/7106594312292453675" | attendu "2022-06-07"
E dater "https://x.com/u/status/1585341984679469056" --ajouter -e essai-a >/dev/null
grep -q "2022-10-26" "$T/Enquetes/essai-a/chronologie.csv"
E deplier --hors-ligne "https://www.google.com/url?q=https://l.facebook.com/l.php?u=https%3A%2F%2Fxn--pypal-4ve.com%2Flogin" | attendu "xn--pypal-4ve.com/login"
PORT=$(python3 -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])")
python3 - "$PORT" <<'SRV' &
import http.server, sys
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _r(self, corps):
        if self.path == "/court": self.send_response(301); self.send_header("Location", "/page"); self.end_headers()
        elif self.path == "/page":
            self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
            if corps: self.wfile.write(b'<meta http-equiv="refresh" content="0; url=/fin">')
        else:
            self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers()
    def do_HEAD(self): self._r(False)
    def do_GET(self): self._r(True)
http.server.HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
SRV
SRV_PID=$!; sleep 1
NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 E deplier "http://127.0.0.1:$PORT/court" --sans-vpn -e essai-a 2>/dev/null | attendu "Destination finale : http://127.0.0.1:$PORT/fin"
kill "$SRV_PID" 2>/dev/null || true
mkdir -p "$T/Enquetes/essai-a/captures/auto"
printf '<!-- Kitsune\n     adresse : https://forum.exemple.test/u/jdoe -->\n<meta property="og:image" content="https://forum.exemple.test/a.jpg">' > "$T/Enquetes/essai-a/captures/auto/p1.html"
python3 -I -c "import sys;sys.path.insert(0,'$ICI/bin');from importlib.machinery import SourceFileLoader as L;E=L('e','$ICI/bin/enquete').load_module();from pathlib import Path;c=E.avatars_candidats(Path('$T/Enquetes/essai-a'));assert c and c[0]['image']=='https://forum.exemple.test/a.jpg', c"

etape "Rigueur et conformité (1.7) : hypothèses, synthèse, rapports anglais et caviardé, conservation"
E hypotheses ajouter "Même personne" -e essai-a >/dev/null && E hypotheses ajouter "Homonymes" -e essai-a >/dev/null
E hypotheses element "Même photo de profil" --ref S001 -e essai-a >/dev/null
E hypotheses evaluer E1 H1 CC -e essai-a >/dev/null && E hypotheses evaluer E1 H2 I -e essai-a >/dev/null
E hypotheses -e essai-a | attendu "1. H1"
E synthese -e essai-a --conclusion "Joignable au 06 12 34 56 78 et à lune.rousse@exemple.test." --confiance probable --cle "Photo" --generer | attendu "Note de synthèse"
E rapport -e essai-a --langue en --caviarder --garder S001 >/dev/null
R=$(ls -t "$T"/Enquetes/essai-a/exports/rapport_*_caviarde_en.html | head -1)
grep -q "Competing hypotheses" "$R" && grep -q "Redacted version" "$R"
if grep -q "06 12 34 56 78\|lune.rousse@exemple.test" "$R"; then echo "ÉCHEC : données non caviardées"; exit 1; fi
E nouvelle "Ancienne" -t pseudo -p "" --pays "" --vpn "" -d test -s x --en-clair >/dev/null 2>&1
touch -d "2020-01-01" "$T/Enquetes/ancienne/journal.md" "$T/Enquetes/ancienne/enquete.json" "$T/Enquetes/ancienne/notes/notes.md"
E conservation | attendu "Ancienne"
E purger ancienne --confirmer ancienne | attendu "supprimée"
test ! -e "$T/Enquetes/ancienne" && grep -q ancienne "$T/Enquetes/_purges.csv"
grep -q "data-kitsune-net\|Contrôle d'empreinte" "$T/Enquetes/essai-a/navigateur/.mozilla/firefox/enquete/tableau-de-bord.html"

etape "Relier et vérifier (1.8) : identifiants publicitaires, icône, auteurs, numéro, image, carte, reproductibilité"
EA="$T/Enquetes/essai-a"
printf '<!-- Kitsune\n     adresse : https://site-a.test/ -->\n<script>ga("create","UA-7654321-1")</script>' > "$EA/captures/auto/ta.html"
printf '<!-- Kitsune\n     adresse : https://site-b.test/ -->\n<script>ga("create","UA-7654321-2")</script>' > "$EA/captures/auto/tb.html"
E traceurs -e essai-a | attendu "UA-7654321  Google Analytics (Universal)  — 2 site(s)"
python3 -I -c "import sys;from importlib.machinery import SourceFileLoader as L;E=L('e','$ICI/bin/enquete').load_module();assert (E.murmur3_32(b'foo'),E.murmur3_32(b'hello world'))==(-156908512,1586663183)"
printf 'icone' > "$T/icone.ico" && E favicon "$T/icone.ico" -e essai-a | attendu "http.favicon.hash:"
python3 - "$EA/preuves/contrat.docx" <<'DOCX'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1], "w")
z.writestr("docProps/core.xml", '<cp:coreProperties xmlns:cp="x" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:creator>Jeanne Essai</dc:creator></cp:coreProperties>')
z.writestr("docProps/app.xml", '<Properties xmlns="y"><Company>Essai SARL</Company></Properties>')
z.close()
DOCX
E auteurs -e essai-a --ajouter | attendu "Jeanne Essai"
E pistes -e essai-a --tout | attendu "Essai SARL"
E numero "06 12 34 56 78" | attendu "+33612345678"
if python3 -c "import PIL" 2>/dev/null; then
  E authenticite "$T/Enquetes/formation-02-photo/materiel/photo-vacances.jpg" -e essai-a | attendu "niveau d'erreur"
fi
printf 'type,valeur,source\npseudo,importe_essai,fichier\n' > "$T/pistes.csv" && E importer "$T/pistes.csv" -e essai-a | attendu "1 piste"
printf '<gpx xmlns="http://www.topografix.com/GPX/1/1"><wpt lat="48.85" lon="2.35"><name>P</name></wpt></gpx>' > "$T/l.gpx" && E importer "$T/l.gpx" -e essai-a | attendu "1 piste"
E exporter kml -e essai-a | attendu "1 lieu"
python3 -I -c "import sys;from importlib.machinery import SourceFileLoader as L;E=L('e','$ICI/bin/enquete').load_module();h=[0]*24
for x,c in [(19,3),(20,4),(21,5),(22,6),(23,3),(12,2),(13,2)]: h[x]=c
assert E.fuseau_probable(h)['fiable']"
mkdir -p "$EA/exports/scans/20260101T000000Z_pseudo_x" && printf '# sherlock jdoe\n# début 2026-01-01 10:00:00 UTC — code retour 0 — bac à sable : oui\n' > "$EA/exports/scans/20260101T000000Z_pseudo_x/sherlock.txt"
E rapport -e essai-a >/dev/null && grep -q "reproductibilité" "$(ls -t "$EA"/exports/rapport_*.html | head -1)"

etape "Sauvegarde automatique et restauration avec la clé de secours"
mkdir -p "$T/usb"
echo "secours-essai-123" | E sauvegarde-auto activer --vers "$T/usb" --mdp-stdin | attendu "Première sauvegarde"
test -s "$T/usb/kitsune-cle-de-secours.asc.gpg"
SA=$(ls "$T"/usb/kitsune-sauvegarde-auto-*.tar.gpg | head -1)
( export HOME="$T/vierge2" XDG_STATE_HOME="$T/vierge2/etat"; mkdir -p "$HOME"
  echo "secours-essai-123" | python3 "$ICI/bin/enquete" restaurer "$SA" --mdp-stdin | attendu "Restaurée : essai-a" )

etape "Fiabilité et fonctions (1.9) : OCR, sosies, portrait, gabarits, exercices, journal d'erreurs, autotest"
for f in "$ICI"/lib/enquete/[0-9][0-9]-*.py; do python3 -m py_compile "$f"; done; rm -rf "$ICI/lib/enquete/__pycache__"
if command -v tesseract >/dev/null && python3 -c "import PIL" 2>/dev/null; then
  python3 -c "
from PIL import Image, ImageDraw, ImageFont
im = Image.new('RGB', (900, 160), 'white'); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40)
except OSError: f = None
d.text((20, 50), 'Identifiant secret : renard1987', fill='black', font=f); im.save('$EA/captures/auto/ecran.png')"
  E ocr -e essai-a | attendu "image(s) lue(s)"
  E chercher renard1987 -e essai-a | attendu "ecran.png.ocr.txt"
fi
mkdir -p "$T/fauxbin" && printf '#!/bin/sh\necho %s\n' "'[{\"fuzzer\":\"*original\",\"domain\":\"exemple.test\"},{\"fuzzer\":\"homoglyph\",\"domain\":\"exemp1e.test\",\"dns_a\":[\"192.0.2.7\"],\"dns_mx\":[\"mx.exemp1e.test\"]}]'" > "$T/fauxbin/dnstwist" && chmod +x "$T/fauxbin/dnstwist"
PATH="$T/fauxbin:$PATH" E sosies exemple.test --sans-vpn --surveiller -e essai-a 2>&1 | attendu "exemp1e.test"
grep -q '~sosies' "$EA/surveillance.json"
E portrait -e essai-a | attendu "Portrait"
E rapport -e essai-a --gabarit judiciaire >/dev/null && grep -q "Cadre et méthode de collecte" "$(ls -t "$EA"/exports/rapport_*_judiciaire.html | head -1)"
E formation commencer 4 >/dev/null && E formation repondre 4 q1 2023-03-14 | attendu "Bonne réponse"
E formation commencer 5 >/dev/null && E traceurs -e formation-05-boutiques | attendu "UA-48213907" && E formation repondre 5 q3 jardin-officiel.example | attendu "Bonne réponse"
E formation commencer 6 >/dev/null && E formation repondre 6 q1 affiche-rassemblement.jpg | attendu "Bonne réponse"
python3 -I -c "from importlib.machinery import SourceFileLoader as L;E=L('e','$ICI/bin/enquete').load_module()
try: 1/0
except Exception as x: E.noter_erreur('essai', x, contexte='jean@exemple.test')"
E erreurs --detail | attendu "ZeroDivisionError"
if grep -q "jean@exemple.test" "$XDG_STATE_HOME/kitsune/erreurs.log"; then echo "ÉCHEC : e-mail non masqué dans le journal d'erreurs"; exit 1; fi
E erreurs --effacer >/dev/null
E autotest --hors-ligne 2>&1 | attendu "contrôle(s)"

etape "Bêta et terrain (2.0) : retour, VPN, nouveautés, défilement, images clés, fusion, exposition, Trace Labs, fiche persona"
E retour -m "Plantage dans essai-a depuis 10.1.2.3" --sans-autotest | attendu "Retour prêt"
R="$(ls -t "$XDG_STATE_HOME"/kitsune/retours/*.md | head -1)"
if grep -q "essai-a\|10\.1\.2\.3\|$T" "$R"; then echo "ÉCHEC : rapport de retour non anonymisé"; exit 1; fi
E vpn >/dev/null
printf '[Interface]\nAddress = 10.0.0.2/32\n' > "$T/faux.conf"
{ E vpn importer "$T/faux.conf" --nom wg-essai 2>&1 || true; } | attendu "illisible"
python3 -I -c "from importlib.machinery import SourceFileLoader as L;E=L('e','$ICI/bin/enquete').load_module()
print(E.nouveautes_changelog(open('$ICI/CHANGELOG.md').read(), '2.0'))" | attendu "Signaler un problème"
if python3 -c "import PIL" 2>/dev/null; then
  mkdir -p "$EA/navigateur/Downloads/kitsune-auto"
  python3 - "$EA/navigateur/Downloads/kitsune-auto/9_1.json" <<'PYD'
import sys, json, base64, io
from PIL import Image
vues = []
for y, c in ((0, "red"), (600, "green"), (1200, "blue")):
    b = io.BytesIO(); Image.new("RGB", (800, 700), c).save(b, "PNG")
    vues.append({"image": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), "y": y, "ratio": 1})
json.dump({"version": 2, "url": "https://fil.test/u", "titre": "Fil", "date": "2026-01-03T10:00:00Z", "declenchement": "defilement",
           "html": "<p>fil</p>", "texte": "publication de renard1987", "image": "", "vues": vues}, open(sys.argv[1], "w"))
PYD
  python3 -c "import json,time;json.dump({'slug':'essai-a','debut_epoch':time.time()},open('$XDG_STATE_HOME/kitsune/active.json','w'))"
  E fermer -e essai-a >/dev/null
  python3 -c "from PIL import Image;import glob;f=glob.glob('$EA/captures/auto/*fil-test_defilement.png')[0];assert Image.open(f).size==(800,1900),f"
  grep -q "capture défilante" "$EA/preuves/registre.csv"
fi
if command -v ffmpeg >/dev/null; then
  ffmpeg -hide_banner -loglevel error -y -f lavfi -i "color=c=red:s=320x240:d=2" -f lavfi -i "color=c=blue:s=320x240:d=2" \
    -filter_complex "[0][1]concat=n=2:v=1:a=0" -metadata creation_time=2024-05-01T10:00:00Z "$T/video.mp4"
  E images-cles "$T/video.mp4" --chrono -e essai-a | attendu "2 image(s) clé(s)"
  grep -q "2024-05-01 10:00:02" "$EA/chronologie.csv"
fi
E fusionner --depuis-enquete essai-b --par "Alice" -e essai-a | attendu "Fusion terminée"
grep -q "Alice" "$EA/selecteurs.csv"
E verifier -e essai-a | attendu "Registre intègre"
( cd "$T" && HOME="$C" XDG_STATE_HOME="$C/etat" XDG_CONFIG_HOME="$C/config" E transmettre -e essai-a --pour "$T/moi.asc" >/dev/null )
E signature importer "$T/collegue.asc" >/dev/null
E fusionner "$(ls -t "$C"/Enquetes/essai-a/exports/transmissions/*.kitsune | head -1)" -e essai-b | attendu "Signature valide"
E moi --pseudo renard_essai --email moi@exemple.test --sans-scan | attendu "Enquête d'audit"
E nouvelle "TL" -t personne -p "" --pays "" --vpn "" -d essai -s "Jane Doe" --en-clair --modele tracelabs >/dev/null
E tracelabs ajouter S001 info-base --pertinence "nom complet confirmé" -e tl | attendu "Basic Subject Info"
E tracelabs exporter -e tl | attendu "Export Trace Labs"
{ E persona init >/dev/null 2>&1 || true; }
E persona ajouter "Fiche Essai" --pays FR >/dev/null
E persona fiche "Fiche Essai" | attendu "Fiche imprimable"
grep -q "CONFIDENTIEL" "$T"/Enquetes/_personas/fiches/*fiche-essai.html

etape "Méthode (2.1) : feuille de route, chemin, écriture, imports, SIREN/IBAN, QR codes, hors réseau, archivage public"
E feuille -e essai-a | attendu "Feuille de route"
E feuille cocher checklist -e essai-a | attendu "✓ checklist"
E ajouter -e essai-a email "lien@exemple.test" --lien S001 >/dev/null
E chemin S001 "$(E pistes -e essai-a | grep -o 'S[0-9]*  email *lien@' | cut -c1-4)" -e essai-a | attendu "découle de S001"
printf 'Franchement, je trouve ça génial !!! Vraiment... On verra bien demain, mais je recommande à tous.\n%.0s' $(seq 20) > "$T/a.txt"
printf 'The quarterly report is attached; please review section four before the meeting on Tuesday.\n%.0s' $(seq 20) > "$T/b.txt"
E style "$T/a.txt" "$T/b.txt" -e essai-a | attendu "écritures différentes"
E style "$T/a.txt" "$T/a.txt" -e essai-a | attendu "très proches"
printf 'Scan Name,Updated,Type,Module,Source,F/P,Data\ns,2024,Email Address,sfp_email,x,0,sf@exemple.test\ns,2024,Email Address,sfp_email,x,1,fauxpositif@exemple.test\n' > "$T/sf.csv"
E importer-outil "$T/sf.csv" -e essai-a | attendu "SpiderFoot : 1 piste"
if grep -q "fauxpositif" "$EA/selecteurs.csv"; then echo "ÉCHEC : faux positif SpiderFoot importé"; exit 1; fi
printf 'Entity Type,Value\nmaltego.Domain,maltego-essai.test\n' > "$T/mt.csv"
E importer-outil "$T/mt.csv" -e essai-a | attendu "Maltego : 1 piste"
mkdir -p "$T/hunchly" && printf 'capture' > "$T/hunchly/page1.png" && printf 'url,screenshot\nhttps://h.test/p,page1.png\n' > "$T/hunchly/pages.csv"
( cd "$T/hunchly" && zip -qr "$T/hunchly.zip" . )
E importer-outil "$T/hunchly.zip" -e essai-a | attendu "versé(s) aux preuves"
grep -q "https://h.test/p" "$EA/preuves/registre.csv"
E analyser "356 000 000" --sans-scan -e essai-a | attendu "SIREN"
E analyser "FR76 3000 6000 0112 3456 7890 189" --sans-scan -e essai-a | attendu "IBAN"
mkdir -p "$T/faux-bin" && printf '#!/bin/sh\necho "https://qr.exemple.test/promo"\n' > "$T/faux-bin/zbarimg" && chmod +x "$T/faux-bin/zbarimg"
cp "$EA/preuves/importees/"*/page1.png "$EA/captures/qr-essai.png"
PATH="$T/faux-bin:$PATH" E ocr -e essai-a >/dev/null 2>&1 || true
grep -q "qr.exemple.test" "$EA/captures/qr-essai.png.ocr.txt"
grep -q "QR code dans" "$EA/journal.md"
E hors-ligne | attendu "Réseau actif"
E archive-publique https://exemple.test -e essai-a </dev/null | attendu "annulé"

etape "Publication : fichiers du dépôt de distribution"
head -c 2048 /dev/urandom > "$T/essai.ova"
cp -r "$ICI" "$T/source" && rm -rf "$T/source/dist"
( cd "$T/source" && GNUPGHOME="$T/gpg-vide" bash publier.sh "$T/essai.ova" --depot-image proprio/Kitsune-image --phrase-disque "phrase-essai" >/dev/null )
D7="$T/source/dist/kitsune-$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ICI/bin/enquete")"
grep -q "proprio/Kitsune-image" "$D7/depot-image/README.md" && grep -q "phrase-essai" "$D7/depot-image/README.md"
if grep -q "{{" "$D7"/depot-image/*.md; then echo "ÉCHEC : modèle non rempli"; exit 1; fi
grep -q "SHA256SUMS\|sha256sum" "$D7/NOTES.md" && test -s "$D7/SHA256SUMS"
( cd "$T/source" && GNUPGHOME="$T/gpg-vide" bash publier.sh ../essai.ova --lien-image https://archive.org/details/essai >/dev/null )
grep -q "archive.org/details/essai" "$D7/depot-image/README.md"
grep -q "GNU GENERAL PUBLIC LICENSE" "$D7/depot-image/LICENSE"
if ls "$D7"/*.ova* >/dev/null 2>&1; then echo "ÉCHEC : image copiée alors qu'elle est hébergée ailleurs"; exit 1; fi

etape "Interface : démarrage, jeton, accès refusé sans jeton, chaque vue sans erreur JavaScript"
python3 "$ICI/bin/kitsune-ui" --url >/dev/null
read -r P K < <(python3 -c "import json;e=json.load(open('$XDG_STATE_HOME/kitsune/ui.json'));print(e['port'],e['jeton'])")
code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$P/api/etat"); [[ "$code" == 403 ]]
curl -s -H "Cookie: kt=$K" -H "X-Kitsune: $K" "http://127.0.0.1:$P/api/enquete/essai-a" | attendu '"croises"'
curl -s -H "Cookie: kt=$K" -H "X-Kitsune: $K" "http://127.0.0.1:$P/api/formation" | attendu '"exercices"'
python3 "$ICI/tests/interface.py" "$P" "$K" demo | tee "$T/interface.txt" | tail -3
grep -q "0 erreur(s) JavaScript\|ignoré" "$T/interface.txt"
python3 "$ICI/bin/kitsune-ui" --arreter >/dev/null

printf '\n\033[32mTous les essais sont passés (%d étapes).\033[0m\n' "$n"
