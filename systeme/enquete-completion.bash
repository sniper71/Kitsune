# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Complétion bash de la commande `enquete`
_enquete() {
  local cur prev cmds racine
  cur="${COMP_WORDS[COMP_CWORD]}"
  prev="${COMP_WORDS[COMP_CWORD-1]}"
  cmds="nouvelle ouvrir fermer liste statut note preuve capture verifier guide checklist archiver
        ajouter pistes marquer chrono scan graphe rapport diagnostic demo aide extraire outils persona securiser jetable deverrouiller verrouiller chiffrer dossier notes
        croiser chercher horodater signature coter surveiller exporter cles traduire formation
        modifier controle sauvegarder restaurer transmettre recevoir soleil overpass recherche-image resumer
        reseau version outils-perso style-rapport analyser tache profil-horaire variantes similaires pause
        dater historique avatars deplier hypotheses synthese conservation purger
        traceurs favicon auteurs numero authenticite meteo importer sauvegarde-auto
        ocr sosies portrait autotest erreurs
        retour vpn images-cles fusionner moi tracelabs"
  racine="$HOME/Enquetes"
  if (( COMP_CWORD == 1 )); then
    mapfile -t COMPREPLY < <(compgen -W "$cmds" -- "$cur"); return
  fi
  if [[ "${COMP_WORDS[1]}" == tache ]]; then
    if (( COMP_CWORD == 2 )); then mapfile -t COMPREPLY < <(compgen -W "liste ajouter fait refaire retirer" -- "$cur"); fi
    return
  fi
  case "$prev" in
    ouvrir|archiver|deverrouiller|verrouiller|chiffrer|transmettre|-e|--enquete)
      mapfile -t COMPREPLY < <(compgen -W "$(find "$racine" -mindepth 1 -maxdepth 1 -type d ! -name '_*' -printf '%f\n' 2>/dev/null)" -- "$cur"); return ;;
    persona|personas)
      mapfile -t COMPREPLY < <(compgen -W "liste ajouter voir modifier compte griller verifier fiche init chiffrer deverrouiller verrouiller" -- "$cur"); return ;;
    surveiller)
      mapfile -t COMPREPLY < <(compgen -W "liste ajouter retirer lancer vu" -- "$cur"); return ;;
    vpn)
      mapfile -t COMPREPLY < <(compgen -W "liste importer activer desactiver test" -- "$cur"); return ;;
    tracelabs)
      mapfile -t COMPREPLY < <(compgen -W "liste ajouter soumis retirer exporter" -- "$cur"); return ;;
    exporter)
      mapfile -t COMPREPLY < <(compgen -W "graphml maltego misp kml gpx" -- "$cur"); return ;;
    cles)
      mapfile -t COMPREPLY < <(compgen -W "liste init ajouter retirer deverrouiller verrouiller env" -- "$cur"); return ;;
    signature)
      mapfile -t COMPREPLY < <(compgen -W "voir init exporter importer" -- "$cur"); return ;;
    overpass)
      mapfile -t COMPREPLY < <(compgen -W "eglise-pont station-rondpoint pharmacie-ecole eolienne-rail chateau-eau-stade enseigne arret-bus" -- "$cur"); return ;;
    --vpn-isole)
      mapfile -t COMPREPLY < <(compgen -W "$(find /etc/kitsune/vpn-isoles -name '*.conf' -printf '%f\n' 2>/dev/null | sed 's/\.conf$//')" -- "$cur"); return ;;
    formation)
      mapfile -t COMPREPLY < <(compgen -W "liste commencer repondre indice corrige" -- "$cur"); return ;;
    --de|--vers)
      mapfile -t COMPREPLY < <(compgen -W "fr en de es it pt nl pl ru uk ar zh ja ko tr fa he" -- "$cur"); return ;;
    scan)
      mapfile -t COMPREPLY < <(compgen -W "pseudo email telephone domaine image organisation crypto eml media" -- "$cur"); return ;;
    --modele)
      mapfile -t COMPREPLY < <(compgen -W "tracelabs entreprise hameconnage image" -- "$cur"); return ;;
    ajouter)
      mapfile -t COMPREPLY < <(compgen -W "personne pseudo email telephone domaine ip url image organisation adresse coordonnees autre" -- "$cur"); return ;;
    guide)
      mapfile -t COMPREPLY < <(compgen -W "$(find /opt/kitsune/guides -name '*.md' -printf '%f\n' 2>/dev/null | sed 's/\.md$//')" -- "$cur"); return ;;
    --gabarit)
      mapfile -t COMPREPLY < <(compgen -W "standard judiciaire journalistique entreprise" -- "$cur"); return ;;
    sauvegarde-auto)
      mapfile -t COMPREPLY < <(compgen -W "voir activer lancer desactiver" -- "$cur"); return ;;
    hypotheses)
      mapfile -t COMPREPLY < <(compgen -W "voir ajouter element evaluer retirer" -- "$cur"); return ;;
    conservation)
      mapfile -t COMPREPLY < <(compgen -W "voir regle prolonger" -- "$cur"); return ;;
    --confiance)
      mapfile -t COMPREPLY < <(compgen -W "quasi-certain tres-probable probable egal improbable tres-improbable quasi-exclu" -- "$cur"); return ;;
    --plateforme)
      mapfile -t COMPREPLY < <(compgen -W "x discord tiktok instagram mastodon linkedin bluesky" -- "$cur"); return ;;
    purger)
      mapfile -t COMPREPLY < <(compgen -W "$(find "$racine" -mindepth 1 -maxdepth 1 -type d ! -name '_*' ! -name '.*' -printf '%f\n' 2>/dev/null) $(find "$racine/_archives" -maxdepth 1 -name '*.tar.gz*' ! -name '*.sha256' -printf '%f\n' 2>/dev/null)" -- "$cur"); return ;;
    --sortie)
      mapfile -t COMPREPLY < <(compgen -W "vpn tor" -- "$cur"); return ;;
    --flou)
      mapfile -t COMPREPLY < <(compgen -W "oui non" -- "$cur"); return ;;
    --empreinte)
      mapfile -t COMPREPLY < <(compgen -W "pays uniforme persona" -- "$cur"); return ;;
    -t|--type)
      mapfile -t COMPREPLY < <(compgen -W "personne pseudo email telephone domaine image organisation" -- "$cur"); return ;;
  esac
  if [[ "${COMP_WORDS[1]}" == marquer && $COMP_CWORD -eq 3 ]]; then
    mapfile -t COMPREPLY < <(compgen -W "a_explorer en_cours explore ecarte" -- "$cur"); return
  fi
  mapfile -t COMPREPLY < <(compgen -f -- "$cur")
}
complete -o filenames -F _enquete enquete kitsune
