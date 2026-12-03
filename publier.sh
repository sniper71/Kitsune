#!/usr/bin/env bash
# Kitsune — prépare la publication d'une image OVA : empreintes, signature, découpage, notes de version.
#   ./publier.sh kitsune-1.3.ova                 prépare tout dans dist/
#   ./publier.sh kitsune-1.3.ova --envoyer       … et crée la version sur GitHub (outil gh, connecté)
# GitHub refuse les fichiers de 2 Gio ou plus dans une version : l'OVA est découpée en morceaux de 1900 Mio si besoin.
set -euo pipefail

OVA="${1:-}"; ENVOYER=0
[[ "${2:-}" == "--envoyer" ]] && ENVOYER=1
[[ -f "$OVA" ]] || { echo "Usage : $0 FICHIER.ova [--envoyer]"; exit 1; }
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ICI/bin/enquete")"
NOM="kitsune-$VERSION"
DIST="$ICI/dist/$NOM"
mkdir -p "$DIST"
echo "== Kitsune $VERSION : préparation de la publication dans dist/$NOM"

# 1. Copie (ou découpage) de l'image
TAILLE=$(stat -c %s "$OVA")
LIMITE=$((1900 * 1024 * 1024))
rm -f "$DIST/$NOM.ova" "$DIST/$NOM.ova.part"*
if ((TAILLE > LIMITE)); then
  echo "   image de $((TAILLE / 1024 / 1024)) Mio : découpage en morceaux de 1900 Mio"
  split -b 1900M -d -a 2 "$OVA" "$DIST/$NOM.ova.part"
else
  cp --reflink=auto "$OVA" "$DIST/$NOM.ova"
fi

# 2. Empreintes SHA-256 (de l'image entière ET des morceaux)
( cd "$DIST"
  { sha256sum "$OVA" | sed "s#  .*#  $NOM.ova#"
    if compgen -G "$NOM.ova.part*" >/dev/null; then sha256sum "$NOM.ova.part"*; fi; } > SHA256SUMS )
echo "   empreintes : SHA256SUMS"

# 3. Signature des empreintes avec VOTRE clé GnuPG personnelle (pas celle des rapports d'enquête)
if gpg --list-secret-keys >/dev/null 2>&1 && [[ -n "$(gpg --list-secret-keys --with-colons 2>/dev/null | grep '^sec')" ]]; then
  gpg --yes --armor --detach-sign --output "$DIST/SHA256SUMS.asc" "$DIST/SHA256SUMS"
  gpg --armor --export "$(gpg --list-secret-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')" > "$DIST/cle-publique-mainteneur.asc"
  echo "   signature : SHA256SUMS.asc (+ cle-publique-mainteneur.asc)"
else
  echo "   !! aucune clé GnuPG personnelle : empreintes NON signées (gpg --quick-generate-key \"Votre nom <adresse>\")"
fi

# 4. Notes de version : section du CHANGELOG + instructions de vérification
{
  awk -v v="$VERSION" '$0 ~ "^## \\[" v "\\]" {f=1; next} /^## \[/ {f=0} f' "$ICI/CHANGELOG.md"
  echo
  echo "## Télécharger et vérifier"
  if compgen -G "$DIST/$NOM.ova.part*" >/dev/null; then
    echo 'L'"'"'image est découpée (limite de GitHub). Téléchargez **tous** les morceaux `'"$NOM"'.ova.partNN`, puis :'
    echo '```'
    echo "cat $NOM.ova.part* > $NOM.ova"
    echo '```'
  fi
  echo 'Vérifiez ensuite son intégrité (et sa signature si vous avez importé la clé du mainteneur) :'
  echo '```'
  echo "sha256sum --ignore-missing -c SHA256SUMS"
  echo "gpg --import cle-publique-mainteneur.asc && gpg --verify SHA256SUMS.asc SHA256SUMS"
  echo '```'
  echo 'Importez ensuite l'"'"'OVA dans VirtualBox (Fichier → Importer un appareil virtuel). Au premier démarrage, l'"'"'assistant Kitsune vous guide.'
} > "$DIST/NOTES.md"
echo "   notes de version : NOTES.md"

if ((ENVOYER)); then
  command -v gh >/dev/null || { echo "!! outil gh absent : https://cli.github.com"; exit 1; }
  gh release create "v$VERSION" --title "Kitsune $VERSION" --notes-file "$DIST/NOTES.md" \
    "$DIST"/"$NOM".ova* "$DIST/SHA256SUMS" $( [[ -f "$DIST/SHA256SUMS.asc" ]] && echo "$DIST/SHA256SUMS.asc $DIST/cle-publique-mainteneur.asc" )
  echo "== Version v$VERSION publiée sur GitHub."
else
  echo "== Prêt. Publiez avec : $0 $OVA --envoyer   (ou déposez le contenu de dist/$NOM dans une nouvelle version GitHub)"
fi
