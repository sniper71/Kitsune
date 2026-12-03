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
attendu() { grep -q -- "$1" || { echo "ÉCHEC : « $1 » attendu"; exit 1; }; }

etape "Syntaxe des scripts et du code"
for f in "$ICI"/install.sh "$ICI"/preparer-image.sh "$ICI"/publier.sh "$ICI"/reseau/killswitch.sh $(grep -l '^#!.*bash' "$ICI"/systeme/* 2>/dev/null); do bash -n "$f"; done
python3 -m py_compile "$ICI/bin/enquete" "$ICI/bin/kitsune-ui"; rm -rf "$ICI/bin/__pycache__"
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

etape "Interface : démarrage, jeton, accès refusé sans jeton"
python3 "$ICI/bin/kitsune-ui" --url >/dev/null
read -r P K < <(python3 -c "import json;e=json.load(open('$XDG_STATE_HOME/kitsune/ui.json'));print(e['port'],e['jeton'])")
code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$P/api/etat"); [[ "$code" == 403 ]]
curl -s -H "Cookie: kt=$K" -H "X-Kitsune: $K" "http://127.0.0.1:$P/api/enquete/essai-a" | attendu '"croises"'
curl -s -H "Cookie: kt=$K" -H "X-Kitsune: $K" "http://127.0.0.1:$P/api/formation" | attendu '"exercices"'
python3 "$ICI/bin/kitsune-ui" --arreter >/dev/null

printf '\n\033[32mTous les essais sont passés (%d étapes).\033[0m\n' "$n"
