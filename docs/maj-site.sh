#!/usr/bin/env bash
# Recopie les guides utilisateur dans le site GitHub Pages (docs/). À lancer avant chaque publication :
#   bash docs/maj-site.sh
set -euo pipefail
cd "$(dirname "$0")/.."
cp branding/logo-96.png docs/logo-96.png
for paire in "guide-utilisateur.html:guide.html" "guide-utilisateur.en.html:guide.en.html"; do
  src=${paire%%:*}; dst=${paire##*:}
  sed -e 's#\.\./branding/logo-96\.png#logo-96.png#g' \
      -e 's#href="guide-utilisateur\.en\.html"#href="guide.en.html"#g' \
      -e 's#href="guide-utilisateur\.html"#href="guide.html"#g' \
      "guides/$src" >"docs/$dst"
done
echo "Site à jour : docs/"
