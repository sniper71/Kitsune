# Toutes les commandes de Kitsune

Tapez `enquete` (ou `kitsune`) suivi de la commande. Dans le navigateur d'une enquête : Alt+Maj+K capture la page, **Alt+Maj+D lance la capture défilante** (second appui : arrêt), Alt+Maj+F révèle ou refloute les images. `enquete COMMANDE --help` détaille ses options ; la touche Tab complète commandes et noms d'enquêtes.
La plupart des commandes agissent sur l'enquête ouverte ; `-e NOM` en vise une autre.

| Commande | Rôle |
|---|---|
| `nouvelle NOM` | créer une enquête (assistant interactif si options absentes ; `--modele tracelabs\|entreprise\|hameconnage\|image`) |
| `ouvrir NOM` | contrôles puis navigateur isolé (`--essai`, `--forcer`, `--sans-vpn`, `--sans-capture-auto`, `-y`) |
| `fermer [-e NOM]` | clore la session (celle de NOM si plusieurs sont ouvertes), verser pages et historique aux preuves |
| `liste` · `statut` | vue d'ensemble · enquête active, VPN et IP |
| `ajouter TYPE VALEUR [--lien ID]` | ajouter une piste (pseudo, email, domaine, ip, url…) |
| `pistes [--tout]` · `marquer ID STATUT` | suivre les pistes (à explorer, en cours, exploré, écarté) |
| `scan TYPE VALEUR` | lancer les outils adaptés, ranger et hacher les résultats (pseudo, email, telephone, domaine, image, organisation, crypto, eml, media) |
| `extraire [DOSSIER] [--ajouter]` | repérer les nouvelles pistes dans un scan ou une capture |
| `nouvelle NOM --chiffrer` | créer une enquête chiffrée (mot de passe demandé) |
| `deverrouiller NOM` · `verrouiller NOM\|--tout` | ouvrir / refermer le coffre d'une enquête chiffrée |
| `chiffrer NOM` | convertir une enquête en clair en enquête chiffrée |
| `outils` | santé des outils OSINT |
| `securiser FICHIER` | version sûre d'un document de la cible |
| `croiser [--toutes]` | pistes communes avec d'autres enquêtes |
| `chercher TEXTE [--toutes] [--regex]` | recherche plein texte |
| `coter S001\|P3 B2` | cotation d'une piste ou d'une preuve (A–F × 1–6) |
| `surveiller [ajouter S001 --frequence 24\|retirer\|lancer]` | veille sur une piste |
| `exporter graphml\|maltego\|misp` | export vers Gephi/yEd, Maltego, MISP |
| `traduire FICHIER [--de ru] [--vers fr]` | traduction locale hors ligne |
| `horodater [FICHIER]` | horodatage certifié RFC 3161 (registre par défaut) |
| `signature [init\|exporter]` | clé de signature des rapports |
| `cles [init\|ajouter NOM\|deverrouiller\|verrouiller\|env]` | coffre des clés API |
| `formation [commencer 1\|repondre 1 q1 "…"\|indice\|corrige]` | exercices guidés |
| `modifier [--pays DE] [--empreinte pays] [--vpn-isole NOM]…` | réglages d'une enquête existante |
| `controle` | contrôle qualité du dossier |
| `sauvegarder [--vers DOSSIER]` · `restaurer FICHIER` | sauvegarde chiffrée · restauration |
| `transmettre --pour CLE.asc` · `recevoir FICHIER.kitsune` | envoyer / recevoir une enquête |
| `signature importer CLE.asc` | importer la clé publique d'un collègue |
| `soleil LAT LON AAAA-MM-JJ [--heure HH:MM] [--ombre 90]` | soleil et ombres |
| `overpass [MODELE] [--texte X]` | requêtes Overpass Turbo |
| `recherche-image FICHIER` | recherche inversée dans le navigateur de l'enquête |
| `resumer [FICHIER]` | résumé / brouillon de synthèse par IA locale |
| `reseau` | diagnostic réseau : cause probable et remède |
| `version` | version installée et version disponible sur GitHub |
| `analyser VALEUR [--sans-scan]` | recherche universelle : type reconnu, piste ajoutée, outils lancés |
| `tache [ajouter "texte" --pour AAAA-MM-JJ\|fait T001\|refaire\|retirer]` | tâches à faire de l'enquête |
| `profil-horaire` | heures et jours d'activité d'après la chronologie |
| `variantes` | variantes des pseudos suivis dans les fichiers de l'enquête |
| `similaires [--toutes] [--seuil 10]` | photos semblables (légèrement recadrées, recompressées) |
| `modifier --flou oui\|non --sortie vpn\|tor` | mode flou, sortie Tor |
| `pause [MINUTES]` | rappel de pause (0 = désactivé) |
| `dater VALEUR [--plateforme x] [--ajouter]` | date cachée dans un identifiant ou un lien (X, Discord, TikTok, Instagram, Mastodon, LinkedIn, Bluesky), hors ligne |
| `historique URL\|DOMAINE [--comparer AAAAMMJJ AAAAMMJJ]` | versions archivées (Wayback Machine), comparaison de deux dates |
| `avatars [--toutes]` | photos de profil des pages capturées, comptes qui partagent la même |
| `deplier LIEN [--hors-ligne] [--ajouter]` | suivre les redirections d'un lien sans l'ouvrir |
| `hypotheses [ajouter "…"\|element "…" --ref S002\|evaluer E1 H1 C\|retirer H2]` | analyse des hypothèses concurrentes (ACH) |
| `synthese [--conclusion "…" --confiance probable --cle "…"] [--generer --pdf]` | note de synthèse d'une page |
| `rapport --langue en` · `rapport --caviarder --garder S001` | rapport en anglais · version caviardée |
| `conservation [regle 12\|prolonger NOM --mois 6 --motif "…"]` · `purger NOM` | durée de conservation (RGPD) · suppression définitive inscrite au registre |
| `traceurs [--toutes] [--ajouter]` | identifiants publicitaires (Analytics, AdSense, Pixel…) partagés entre sites |
| `favicon DOMAINE\|URL\|FICHIER` | empreinte de l'icône d'un site pour Shodan, Censys, FOFA, ZoomEye |
| `auteurs [--ajouter]` | auteur, société, logiciel et dates de tous les documents de l'enquête |
| `numero NUMERO [--pays FR]` | pays, type, opérateur d'origine et écritures d'un numéro, hors ligne |
| `authenticite IMAGE` | provenance déclarée (C2PA, IA) et analyse de retouche (ELA) |
| `meteo LAT LON AAAA-MM-JJ [--heure HH:MM]` | météo historique (Open-Meteo) |
| `importer FICHIER.csv\|.kml\|.gpx` · `exporter kml\|gpx` | import de pistes ou de lieux · export de la carte |
| `ocr [IMAGE]` | lire le texte des images de l'enquête (captures, preuves) pour la recherche |
| `sosies DOMAINE [--surveiller --frequence 24]` | domaines enregistrés qui imitent un domaine, avec veille |
| `portrait [S001] [--pdf] [--caviarder]` | portrait d'une page d'une cible |
| `rapport --gabarit judiciaire\|journalistique\|entreprise` | gabarit du rapport |
| `autotest [--hors-ligne]` | contrôle complet du poste en conditions réelles |
| `retour [-m "…"] [--sans-autotest]` | signaler un problème : rapport anonymisé (poste, autotest, erreurs) et ticket GitHub pré-rempli |
| `vpn [liste\|importer F.conf --nom wg-fr\|activer NOM\|desactiver NOM\|test]` | connexions WireGuard, ajout au kill-switch, test de fuites ; le VPN d'une enquête (`modifier --vpn`) s'active à l'ouverture |
| `images-cles VIDEO [--seuil 0.3] [--max 40] [--chrono]` | images clés d'une vidéo (changements de plan), planche contact, minutage |
| `fusionner PAQUET.kitsune` · `fusionner --depuis-enquete NOM [--par "Alice"]` | intégrer le travail d'un collègue sans doublon, auteur noté sur chaque élément |
| `moi --pseudo X --email Y [--telephone] [--domaine] [--nom] [--chiffrer]` · `moi --bilan -e NOM` | audit de votre propre exposition, liste de ce qu'il faut nettoyer |
| `tracelabs [ajouter S003\|P12\|"texte" CATEGORIE --pertinence "…" [--url]\|soumis N\|retirer N\|exporter]` | éléments à soumettre au CTF Trace Labs (catégories : amis, famille, emploi, info-base, info-avancee, dernier-jour, chronologie, dark-web, localisation) |
| `feuille [cocher\|ignorer\|decocher ETAPE]` | feuille de route : étapes recommandées pour ce type de cible, cochées automatiquement |
| `hors-ligne [etat\|activer\|desactiver]` | session d'analyse sans réseau (coupe toutes les connexions, puis rétablit et attend le VPN) |
| `entreprise SIREN\|"nom" [--choix N]` | fiche d'une entreprise française : dirigeants, siège, dates → pistes, carte, chronologie |
| `geocoder "adresse"\|"lat, lon" [--sans-ajout]` | adresse → coordonnées sur la carte, ou coordonnées → adresse (OpenStreetMap) |
| `style TEXTE_A TEXTE_B` | comparer l'écriture de deux textes (indice de ressemblance) |
| `chemin S001 S017` | chaîne de liens entre deux pistes |
| `archive-publique URL\|P12 [--oui]` | copie publique dans la Wayback Machine (prévient un tiers) |
| `importer-outil FICHIER [--format spiderfoot\|maltego\|hunchly]` | résultats SpiderFoot ou Maltego (CSV), export de captures Hunchly (dossier, .zip) |
| `persona fiche NOM [--pdf]` | fiche imprimable d'une persona (identité, récit, comptes, alertes, règles d'usage) |
| `erreurs [--detail] [--effacer]` | journal des erreurs inattendues |
| `sauvegarde-auto [activer --vers DOSSIER --jours 7\|lancer\|desactiver]` · `restaurer F --cle-secours CLE` | sauvegarde automatique chiffrée pour votre clé |
| `outils-perso` | vos outils ajoutés aux scans |
| `style-rapport --logo F --organisation X --mentions Y --couleur #RRGGBB` | rapports à votre image |
| `jetable` | navigateur jetable hors enquête |
| `rapport --pdf [--signer] [--horodater]` | rapport HTML + PDF, signé, horodaté |
| `persona [liste\|ajouter\|voir\|modifier\|compte\|griller\|verifier]` | gérer les personas et leurs comptes |
| `persona init [--chiffrer]` · `deverrouiller` · `verrouiller` · `chiffrer` | répertoire des personas |
| `chrono [DATE "événement"]` | lister ou compléter la chronologie |
| `graphe` · `rapport [--avec-opsec] [--pdf] [--ouvrir]` | graphe des liens · rapport HTML (+ PDF) |
| `note "texte"` | ligne de journal horodatée |
| `preuve FICHIER… -s URL` · `capture URL [--ecran] [--archiver]` | verser aux preuves · capturer une page (HTML, en-têtes, archive WARC) |
| `verifier` | contrôle d'intégrité des preuves |
| `guide [sujet]` · `checklist` | guides de méthode · checklist OPSEC interactive |
| `diagnostic` | contrôle d'anonymat du poste |
| `demo` | enquête d'exemple complète |
| `aide` | ouvrir le guide utilisateur |
| `archiver NOM [--chiffrer] [--supprimer]` | archive tar.gz (+ GPG) |
| `dossier` · `notes` | chemin du dossier · ouvrir les notes |

Autres commandes du poste : `kitsune-ui` (interface), `sudo kitsune-vpn autoriser INTERFACE IP:PORT` (ajout au kill-switch), `kitsune-panique` (Ctrl+Alt+P), `kitsune-capture` (capture vers les preuves), `kitsune-note` (note rapide, Ctrl+Alt+N), `kitsune-assistant` (assistant), `sudo kitsune-maj` (mises à jour des outils), `sudo kitsune-maj kitsune` (nouvelle version de Kitsune), `sudo kitsune-maj retour` (version précédente), `sudo kitsune-killswitch on|off|status`, `sudo kitsune-netns importer FICHIER.conf NOM` (VPN isolé).

## Structure d'une enquête sur le disque

```
~/Enquetes/dupont-fraude/
├── enquete.json        fiche (type, persona, pays, VPN, couleur, statut)
├── journal.md          toutes les actions, horodatées UTC
├── selecteurs.csv      pistes et liens entre elles
├── chronologie.csv     événements datés
├── notes/notes.md      cadre, hypothèses, faits confirmés (+ checklist du modèle)
├── identite/persona.md fiche de l'identité fictive
├── preuves/            éléments versés, historiques de navigation + registre.csv (SHA-256 chaîné) ; recues/ = preuves fusionnées d'un collègue
│   └── horodatages/    copies figées du registre et jetons RFC 3161 (.tsr)
├── cotations-preuves.csv  cotation A1–F6 des preuves
├── surveillance.json   pistes sous veille
├── temps.csv           durée de chaque session
├── captures/           captures de pages (HTML, en-têtes, archive.warc.gz) ; auto/ = navigation enregistrée (et images longues *_defilement.png) ; avatars/ = photos de profil ; images-cles/ = images clés des vidéos
├── exports/            scans/, graphe, rapports et notes de synthèse (HTML, PDF, .asc), historique/, securises/, surveillance/, echanges/, traductions/, resumes/, transmissions/
├── navigateur/         « $HOME » du navigateur isolé (profil + Downloads)
├── hypotheses.json     analyse des hypothèses concurrentes
├── synthese.json       note de synthèse (conclusion, confiance, éléments clés)
├── tracelabs.json      éléments Trace Labs à soumettre (modèle Trace Labs)
├── feuille-de-route.json  étapes cochées ou écartées à la main
├── archives-publiques.csv copies publiques demandées (Wayback Machine)
└── taches.csv          tâches à faire
```
