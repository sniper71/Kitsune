#!/usr/bin/env bash
# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# =====================================================================
#  Kitsune — prépare la publication d'une image OVA dans le DÉPÔT DE DISTRIBUTION
#  (dépôt séparé du code source, qui ne contient que l'image et sa description).
#
#  Usage : ./publier.sh FICHIER.ova [options]
#    --depot-image PROPRIO/NOM   dépôt de distribution (défaut : <dépôt source>-image,
#                                ex. sniper71/Kitsune-image ; ou variable KITSUNE_DEPOT_IMAGE)
#    --phrase-disque TEXTE       phrase de passe du disque livrée dans l'image (affichée aux utilisateurs)
#    --lien-image URL            image hébergée ailleurs (archive.org…) : le README pointe vers ce lien et la
#                                version GitHub ne contient que les empreintes et la signature (qui font foi)
#    --envoyer                   crée la version GitHub sur le dépôt de distribution (outil gh connecté)
#                                et y pousse README, CONTENU et CHANGELOG à jour
#
#  Produit dans dist/kitsune-VERSION/ :
#    l'OVA (découpée en morceaux de 1900 Mio si elle dépasse la limite de GitHub),
#    SHA256SUMS (+ signature GnuPG avec VOTRE clé personnelle), NOTES.md (notes de version),
#    depot-image/ : README.md, README.en.md, CONTENU.md, CHANGELOG.md prêts pour le dépôt de distribution.
# =====================================================================
set -euo pipefail

OVA=""; ENVOYER=0; DEPOT_IMAGE="${KITSUNE_DEPOT_IMAGE:-}"; PHRASE=""; LIEN_IMAGE=""
while (($#)); do
  case "$1" in
    --envoyer) ENVOYER=1 ;;
    --depot-image) DEPOT_IMAGE="${2:-}"; shift ;;
    --phrase-disque) PHRASE="${2:-}"; shift ;;
    --lien-image) LIEN_IMAGE="${2:-}"; shift ;;
    -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
    -*) echo "Option inconnue : $1"; exit 1 ;;
    *) OVA="$1" ;;
  esac
  shift
done
[[ -f "$OVA" ]] || { echo "Usage : $0 FICHIER.ova [--depot-image PROPRIO/NOM] [--phrase-disque TEXTE] [--lien-image URL] [--envoyer]"; exit 1; }
OVA="$(cd "$(dirname "$OVA")" && pwd)/$(basename "$OVA")"   # chemin absolu (le script change de dossier)
[[ -z "$LIEN_IMAGE" || "$LIEN_IMAGE" == https://* ]] || { echo "--lien-image doit être une adresse https://"; exit 1; }
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ICI/bin/enquete")"
NOM="kitsune-$VERSION"
DIST="$ICI/dist/$NOM"
mkdir -p "$DIST/depot-image"

# Dépôt source (d'où vient ce dossier) et dépôt de distribution
url_source="$(git -C "$ICI" remote get-url origin 2>/dev/null || true)"
if [[ -z "$url_source" && -f /etc/kitsune/source ]]; then
  url_source="$(git -C "$(cat /etc/kitsune/source)" remote get-url origin 2>/dev/null || true)"
fi
DEPOT_SOURCE="$(sed -E 's#^(git@github\.com:|https://github\.com/)##; s#\.git$##' <<<"${url_source:-sniper71/Kitsune}")"
[[ "$DEPOT_SOURCE" == */* ]] || DEPOT_SOURCE="sniper71/Kitsune"
DEPOT_IMAGE="${DEPOT_IMAGE:-${DEPOT_SOURCE}-image}"
PAGES="$(cut -d/ -f1 <<<"$DEPOT_SOURCE" | tr 'A-Z' 'a-z').github.io/$(cut -d/ -f2 <<<"$DEPOT_SOURCE")"
echo "== Kitsune $VERSION"
echo "   dépôt source       : $DEPOT_SOURCE"
echo "   dépôt distribution : $DEPOT_IMAGE"

# 1. Copie (ou découpage) de l'image
TAILLE=$(stat -c %s "$OVA")
LIMITE=$((1900 * 1024 * 1024))
rm -f "$DIST/$NOM.ova" "$DIST/$NOM.ova.part"*
if [[ -n "$LIEN_IMAGE" ]]; then
  echo "   image hébergée ailleurs : $LIEN_IMAGE (non copiée dans dist/)"
elif ((TAILLE > LIMITE)); then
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
EMPREINTE="(image non signée : vérifiez au moins SHA256SUMS)"
if [[ -n "$(gpg --list-secret-keys --with-colons 2>/dev/null | grep '^sec' || true)" ]]; then
  FPR="$(gpg --list-secret-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')"
  gpg --yes --armor --detach-sign --output "$DIST/SHA256SUMS.asc" "$DIST/SHA256SUMS"
  gpg --armor --export "$FPR" > "$DIST/cle-publique-mainteneur.asc"
  EMPREINTE="$(sed -E 's/(....)/\1 /g; s/ $//' <<<"$FPR")"
  echo "   signature : SHA256SUMS.asc (+ cle-publique-mainteneur.asc)"
else
  echo "   !! aucune clé GnuPG personnelle : empreintes NON signées (gpg --quick-generate-key \"Votre nom <adresse>\")"
fi

# 4. Fichiers du dépôt de distribution, à partir des modèles de distribution/
PHRASE_AFF="${PHRASE:+\`$PHRASE\`}"; PHRASE_AFF="${PHRASE_AFF:-indiquée dans les notes de version}"
SHA_IMAGE="$(head -1 "$DIST/SHA256SUMS" | cut -d' ' -f1)"
TAILLE_GO="$(awk -v t="$TAILLE" 'BEGIN{printf "%.1f Go", t/1e9}')"
BADGE="$(sed -e 's/-/--/g' -e 's/_/__/g' -e 's#/#%2F#g' <<<"$DEPOT_SOURCE")"
if [[ -n "$LIEN_IMAGE" ]]; then BLOC=telechargement-lien; LIEN_DL="$LIEN_IMAGE"
else BLOC=telechargement-github; LIEN_DL="https://github.com/$DEPOT_IMAGE/releases/latest"; fi
esc() { sed -e 's/[|&\\]/\\&/g' <<<"$1"; }
remplir() {   # remplit un modèle : bloc de téléchargement, puis valeurs
  awk -v f="$2" '/\{\{BLOC_TELECHARGEMENT\}\}/ { while ((getline l < f) > 0) print l; next } { print }' "$1" |
  sed -e "s|{{VERSION}}|$(esc "$VERSION")|g" -e "s|{{DEPOT_SOURCE_BADGE}}|$(esc "$BADGE")|g" -e "s|{{DEPOT_SOURCE}}|$(esc "$DEPOT_SOURCE")|g" \
      -e "s|{{DEPOT_IMAGE}}|$(esc "$DEPOT_IMAGE")|g" -e "s|{{PAGES}}|$(esc "$PAGES")|g" -e "s|{{EMPREINTE_CLE}}|$(esc "$EMPREINTE")|g" \
      -e "s|{{PHRASE_DISQUE}}|$(esc "$PHRASE_AFF")|g" -e "s|{{LIEN_IMAGE}}|$(esc "$LIEN_IMAGE")|g" -e "s|{{LIEN_TELECHARGEMENT}}|$(esc "$LIEN_DL")|g" \
      -e "s|{{SHA256_IMAGE}}|$SHA_IMAGE|g" -e "s|{{TAILLE}}|$(esc "$TAILLE_GO")|g"
}
remplir "$ICI/distribution/README.md" "$ICI/distribution/$BLOC.md" > "$DIST/depot-image/README.md"
remplir "$ICI/distribution/README.en.md" "$ICI/distribution/$BLOC.en.md" > "$DIST/depot-image/README.en.md"
remplir "$ICI/distribution/CONTENU.md" /dev/null > "$DIST/depot-image/CONTENU.md"
cp "$ICI/LICENSE" "$DIST/depot-image/LICENSE"
cp "$ICI/CHANGELOG.md" "$DIST/depot-image/CHANGELOG.md"
echo "   dépôt de distribution : depot-image/ (README, README.en, CONTENU, CHANGELOG)"

# 5. Notes de version : section du CHANGELOG + téléchargement, vérification, premier démarrage
{
  awk -v v="$VERSION" '$0 ~ "^## \\[" v "\\]" {f=1; next} /^## \[/ {f=0} f' "$ICI/CHANGELOG.md"
  echo
  echo "## Télécharger et vérifier"
  if [[ -n "$LIEN_IMAGE" ]]; then
    echo "**Image : $LIEN_IMAGE** ($TAILLE_GO). Les fichiers de cette version GitHub (empreintes et signature) font foi."
  fi
  if compgen -G "$DIST/$NOM.ova.part*" >/dev/null; then
    echo 'L'"'"'image est découpée (limite de GitHub). Téléchargez **tous** les morceaux `'"$NOM"'.ova.partNN`, puis :'
    echo '```'
    echo "cat $NOM.ova.part* > $NOM.ova"
    echo '```'
  fi
  echo 'Vérifiez son intégrité et sa signature :'
  echo '```'
  echo "sha256sum --ignore-missing -c SHA256SUMS"
  echo "gpg --import cle-publique-mainteneur.asc && gpg --verify SHA256SUMS.asc SHA256SUMS"
  echo '```'
  echo "Empreinte SHA-256 de $NOM.ova : \`$SHA_IMAGE\`"
  echo "Empreinte de la clé du mainteneur : $EMPREINTE"
  echo
  echo "## Premier démarrage"
  echo "Importez l'OVA dans VirtualBox (*Fichier → Importer un appareil virtuel*, nouvelles adresses MAC). Compte \`osint\`, mot de passe \`osint\` (à changer)."
  [[ -n "$PHRASE" ]] && echo "Phrase de passe du disque : \`$PHRASE\` (l'assistant propose de la changer : faites-le)."
  echo "L'assistant Kitsune vous guide ensuite. Mode d'emploi complet : https://github.com/$DEPOT_IMAGE#readme"
} > "$DIST/NOTES.md"
echo "   notes de version : NOTES.md"

if ((ENVOYER)); then
  command -v gh >/dev/null || { echo "!! outil gh absent : https://cli.github.com"; exit 1; }
  gh repo view "$DEPOT_IMAGE" >/dev/null 2>&1 || {
    echo "!! Le dépôt $DEPOT_IMAGE n'existe pas (ou gh n'y a pas accès). Créez-le d'abord :"
    echo "   gh repo create $DEPOT_IMAGE --public --description \"Kitsune : image OSINT prête à l'emploi\""
    exit 1; }
  # Fichiers du dépôt : README, CONTENU, CHANGELOG à jour
  CLONE="$DIST/clone-depot-image"
  rm -rf "$CLONE"
  gh repo clone "$DEPOT_IMAGE" "$CLONE" -- --depth 1 -q
  cp "$DIST/depot-image/"* "$CLONE/"
  if [[ -n "$(git -C "$CLONE" status --porcelain)" ]]; then
    git -C "$CLONE" add -A
    git -C "$CLONE" commit -q -m "Kitsune $VERSION"
    git -C "$CLONE" push -q
    echo "   dépôt $DEPOT_IMAGE : README, CONTENU et CHANGELOG mis à jour"
  fi
  # Version : l'image et ses empreintes
  pieces=("$DIST/SHA256SUMS")
  [[ -n "$LIEN_IMAGE" ]] || pieces=("$DIST"/"$NOM".ova* "${pieces[@]}")
  [[ -f "$DIST/SHA256SUMS.asc" ]] && pieces+=("$DIST/SHA256SUMS.asc" "$DIST/cle-publique-mainteneur.asc")
  gh release create "v$VERSION" -R "$DEPOT_IMAGE" --title "Kitsune $VERSION" --notes-file "$DIST/NOTES.md" "${pieces[@]}"
  echo "== Version v$VERSION publiée : https://github.com/$DEPOT_IMAGE/releases/tag/v$VERSION"
else
  echo "== Prêt dans dist/$NOM. Publiez avec : $0 $OVA --envoyer"
  [[ -n "$LIEN_IMAGE" ]] && QUOI="SHA256SUMS" || QUOI="l'image, SHA256SUMS"
  echo "   (ou à la main : copiez depot-image/* dans le dépôt $DEPOT_IMAGE, puis créez une version v$VERSION"
  echo "    avec $QUOI, SHA256SUMS.asc, cle-publique-mainteneur.asc, et NOTES.md comme description)"
fi
