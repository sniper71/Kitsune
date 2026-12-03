# 🦊 Kitsune

> Dans la mythologie japonaise, le kitsune est un renard esprit qui change d'apparence et gagne une queue à chaque étape de sa sagesse.
> Ici, les déguisements sont vos **personas** et chaque queue est une **enquête cloisonnée**.

> 📘 **Vous utilisez Kitsune ?** Lisez le **guide utilisateur** : icône « Guide Kitsune » sur le bureau, ou commande `enquete aide` (fichier `guides/guide-utilisateur.html`).
> Ce README s'adresse à ceux qui **construisent** l'image. · 🇬🇧 [English version](README.en.md) · 🌐 Site : `docs/` (GitHub Pages)

Une VM Debian prête pour l'OSINT. Chaque enquête y est **cloisonnée** : elle a son propre navigateur, sa persona, sa sortie VPN, son journal et son registre de preuves. Des **garde-fous** empêchent les erreurs classiques, et des outils **automatisés** collectent, rangent, relient et produisent le rapport.

```
enquete demo          ← pour tout découvrir en 10 secondes   (« kitsune » marche aussi)
```

## Ce que vous obtenez

**Interface graphique**
- L'icône **Kitsune** du bureau (ou `kitsune-ui`) ouvre une application web locale : enquêtes, ouverture de session avec les contrôles, pistes, scans en direct, dépôt de preuves par glisser-déposer, capture de pages, chronologie, graphe, notes, persona, rapports et journal.
- Écoute sur 127.0.0.1 uniquement, avec un jeton secret et une vérification des en-têtes Host et Origin. Les fichiers capturés sont affichés en « sandbox », sans exécuter leurs scripts.

**Cloisonnement**
- Chaque enquête a son propre profil Firefox, enfermé par firejail : le navigateur ne voit que le dossier de l'enquête.
- **Navigateur cohérent avec le pays de sortie** (mode d'empreinte « pays », par défaut) : fuseau horaire et langue suivent le pays du VPN, pour ne pas trahir une IP allemande par une horloge et une langue françaises. La protection anti-empreinte de Firefox reste active pour tout le reste. Modes « uniforme » (UTC, anglais, protection maximale) et « persona » toujours disponibles.
- Une persona et une sortie VPN (pays, interface) par enquête, contrôlées à chaque ouverture.
- Une seule enquête ouverte à la fois… sauf avec un **VPN isolé** (expérimental) : l'enquête reçoit son propre tunnel WireGuard dans un espace réseau séparé (netns). Son navigateur ne peut sortir que par ce tunnel, sans fuite possible s'il tombe, et plusieurs enquêtes peuvent être ouvertes en même temps avec des sorties différentes.
- Kill-switch nftables : rien ne sort hors VPN.

**Traçabilité**
- **Capture automatique des pages visitées** : pendant une session, une petite extension propre à Kitsune enregistre chaque page consultée (le HTML tel qu'affiché + une capture de la zone visible). Kitsune les hache et les verse au registre des preuves. Badge **REC** dans la barre du navigateur (clic = pause), **Alt+Maj+K** pour capturer après avoir fait défiler une page. L'extension n'existe que dans le profil des enquêtes.
- **Horodatage certifié RFC 3161** : une autorité d'horodatage indépendante (DigiCert, FreeTSA) atteste la date du registre des preuves et des rapports. Seule l'empreinte SHA-256 lui est envoyée.
- **Rapports signés** (GnuPG) avec la clé publique jointe : le destinataire prouve que le rapport n'a pas été modifié.
- **Cotation des sources** A1–F6 (fiabilité de la source × crédibilité de l'information, standard OTAN) sur chaque piste et chaque preuve, reprise dans le rapport.
- **Historique de navigation de chaque session**, versé aux preuves à la fermeture (CSV horodaté).
- **Archives WARC** (ISO 28500) à chaque capture de page, avec les ressources et les en-têtes bruts.
- **Rapport PDF** direct (WeasyPrint).

**Documents de la cible et navigation hors enquête**
- **Version sûre** (`enquete securiser`, bouton dans l'onglet Preuves) : conversion en PDF « images » par **Dangerzone**, dans un conteneur sans réseau. Repli intégré pour les PDF (rendu isolé dans firejail, sans réseau) si Dangerzone n'est pas disponible.
- Pièces jointes des e-mails analysés mises en **quarantaine**.
- **Navigateur jetable** (`enquete jetable`, icône, bouton de l'interface) : isolé, VPN contrôlé, effacé à la fermeture.

**Ciblage**
- `enquete scan crypto` (Blockchair) : adresses Bitcoin et Ethereum repérées automatiquement, avec vérification des sommes de contrôle.
- `enquete scan eml` : e-mail reçu (parcours des serveurs, SPF, DKIM et DMARC, liens, pièces jointes).
- `enquete scan media` : métadonnées et **transcription locale** (Whisper, rien n'est envoyé en ligne).
- Bluesky, Mastodon et Telegram dans le lanceur de recherches et dans l'extraction des pistes.
- Nouveaux outils : Blackbird, metagoofil, CrossLinked.
- **Modèles d'enquête** : `--modele tracelabs|entreprise|hameconnage|image`.
- **Note rapide** : Ctrl+Alt+N.

**Méthode**
- **Croisement entre enquêtes** : une piste déjà présente dans une autre enquête est signalée à l'ajout et marquée « aussi dans… » (les numéros de téléphone écrits différemment sont reconnus).
- **Recherche plein texte** dans une enquête ou dans toutes (notes, journal, pistes, scans, captures, liens des pages).
- **Veille sur cible** : une page, un pseudo, un domaine… contrôlé régulièrement ; Kitsune signale ce qui change (lignes ajoutées ou retirées, nouveaux comptes, nouveaux sous-domaines) et verse les différences aux preuves. Tâche horaire, seulement si le VPN est actif.
- **Exports** vers Gephi et yEd (GraphML), Maltego (table CSV) et MISP (événement JSON avec marquage TLP).
- **Traduction locale hors ligne** (Argos Translate) des scans, captures et e-mails : rien n'est envoyé en ligne.
- **Coffre chiffré des clés API** (Shodan, Hunter, Censys, Numverify, IntelX…) : les clés sont transmises aux seuls outils lancés par Kitsune et n'apparaissent jamais dans les preuves.

**Organisation et qualité**
- **Réglages modifiables** à tout moment (bouton « Réglages » ou `enquete modifier`) : nom, couleur, persona, pays, VPN, VPN isolé, empreinte.
- **Temps passé** compté à chaque session, affiché et repris dans le rapport.
- **Contrôle qualité** avant le rapport : cadre vide, preuves sans source, pistes non cotées, registre non horodaté, téléchargements non versés… avec une note sur 100.

**Organiser son travail** (1.6)
- **Recherche universelle** (accueil, `enquete analyser`) : collez une valeur, Kitsune reconnaît son type, l'ajoute et lance les outils adaptés.
- **Tâches avec échéances** (onglet Notes, `enquete tache`), rappelées à l'accueil ; **notes liées** : `S002` et `P12` deviennent des liens vers la piste et la preuve, dans l'interface et dans le rapport.
- **Profil horaire** de la cible (onglet Chronologie) : heures et jours d'activité d'après les événements datés.
- **Variantes de pseudos** repérées dans les scans et les pages capturées (`lune.rousse` ↔ `lune_rousse42`), ajoutables d'un clic.
- **Photos similaires** (empreinte perceptuelle locale) : une même image retrouvée dans l'enquête ou dans toutes, même légèrement recadrée, redimensionnée ou recompressée.

**Contenus choquants, sites sensibles** (1.6)
- **Mode flou** par enquête : images et vidéos floutées dans le navigateur, révélées au survol ou par Alt+Maj+F.
- **Rappel de pause** après 90 min de session (`enquete pause`).
- **Sortie Tor par enquête** : le navigateur passe par Tor, derrière le VPN ; sortie vérifiée par check.torproject.org à l'ouverture, Tor arrêté à la fermeture.

**Sauvegarde et travail en équipe**
- **Sauvegarde chiffrée** (AES-256) de tout (enquêtes, personas, clés API) vers une clé USB ou un disque externe, restaurable sur un autre poste. Les enquêtes chiffrées restent chiffrées dans la sauvegarde. Rappel sur l'accueil au-delà de 7 jours.
- **Transmettre une enquête** à un collègue : paquet chiffré pour sa clé, signé par la vôtre ; à la réception, Kitsune vérifie la signature et que le registre des preuves est identique à celui de l'expéditeur. Le profil du navigateur (cookies, sessions de la persona) n'est jamais transmis.

**Géolocalisation**
- **Soleil et ombres** : azimut, hauteur et direction des ombres heure par heure, calculés hors ligne, pour dater ou situer une photo.
- **Overpass Turbo** : requêtes prêtes à l'emploi (église près d'un pont, enseigne lue sur la photo…) à ouvrir dans le navigateur de l'enquête.
- **Recherche inversée d'image** en un clic depuis une preuve (Google Lens, Yandex, Bing, TinEye, dans le navigateur de l'enquête).

**IA locale (option)**
- Résumé d'un fichier, ou brouillon de synthèse de l'enquête, par un modèle qui tourne sur la machine (Ollama) : rien n'est envoyé en ligne. `sudo bash install.sh --avec-ia` (~2 Go). Un brouillon d'IA se vérifie point par point.

**Interface en anglais** (bêta) : bouton FR/EN en haut à droite.

**Entretien et fiabilité**
- **Diagnostic réseau** (bouton « Réseau », `enquete reseau`) : pas d'Internet ? Kitsune vérifie la carte, l'adresse IPv4, le DHCP, la passerelle, le DNS (UDP et TCP), le kill-switch et l'IPv6, puis affiche la cause probable et la commande pour réparer.
- **Mises à jour depuis l'interface** : un bandeau annonce une nouvelle version publiée sur GitHub, « Mettre à jour » ouvre un terminal (`sudo kitsune-maj kitsune`). La version précédente est conservée : `sudo kitsune-maj retour`.
- **Outils mis à jour chaque semaine** automatiquement, seulement si un VPN est actif (`/var/log/kitsune-maj.log`).

**Personnalisation**
- **Vos propres outils** dans les scans, par un simple fichier `~/.config/kitsune/outils-perso.json` (exemple : `guides/outils-perso.exemple.json`) : bac à sable, preuves et santé des outils comme les autres.
- **Rapports à votre image** : logo, organisation, mentions en bas de page, couleur.
- **Frise chronologique** interactive.

**Formation**
- **Mode formation** : 3 exercices guidés (e-mail d'hameçonnage, photo à géolocaliser, pivot à partir d'un pseudo) sur des cibles entièrement fictives, hors ligne, avec indices et corrigé. Idéal pour débuter, ou pour une école.

**Personas (sock puppets)**
- Répertoire central chiffrable (`enquete persona`, bouton « Personas » de l'interface) : fiche d'identité fictive, comptes par plateforme (âge, statut, entrée KeePassXC, jamais de mot de passe), historique d'usage.
- Alertes de cloisonnement : persona partagée entre enquêtes, e-mail, téléphone ou photo commun, pays différent de la sortie VPN, compte dormant à réchauffer, photo non vérifiée.
- Intégration aux enquêtes : choix dans une liste à la création (pays et VPN repris), contrôles et rappel des comptes à l'ouverture, persona **grillée** bloquée, enquêtes exposées listées.
- Volontairement exclus : la création automatisée de comptes et le contournement des vérifications. Le guide rappelle le cadre (consultation passive, aucune personne réelle).

**Sécurité des données**
- **Enquêtes chiffrées** (gocryptfs, AES-256) : chaque enquête peut être rangée dans un coffre, verrouillé à chaque fermeture de session. Une clé de secours est affichée une seule fois à la création. `enquete deverrouiller`, `verrouiller`, `chiffrer` (conversion d'une enquête existante).
- **Bouton panique** (Ctrl+Alt+P, icône PANIQUE, bouton de l'interface) : ferme tous les navigateurs d'enquête, arrête l'interface, verrouille toutes les enquêtes chiffrées (ainsi que les coffres des personas et des clés API), vide le presse-papiers et verrouille l'écran.
- **Binaires vérifiés** : PhoneInfoga, subfinder, gau, amass et waybackurls sont téléchargés depuis leurs publications officielles sur GitHub, et rejetés si leur empreinte SHA-256 ne correspond pas à celle publiée par l'éditeur (`sudo kitsune-binaires`).
- **Outils enfermés** : chaque outil de scan tourne dans un bac à sable firejail (aucun privilège, seccomp). De votre dossier personnel, il ne voit que ses propres fichiers et le dossier du scan.

**Garde-fous**
- **Surveillance du VPN** : pendant une session, si le tunnel tombe, le navigateur de l'enquête est fermé immédiatement, avec une alerte et une entrée au journal.
- Bandeau de couleur dans le navigateur : nom de l'enquête, persona, pays.
- Invite du terminal : `[enquête : nom]` en couleur, et **`SANS VPN`** sur fond rouge dès que le tunnel tombe.
- Refus d'ouvrir si le VPN est absent, si ce n'est pas le bon, si le pays ne correspond pas, ou si une autre enquête est ouverte.
- Rappels avant chaque session.
- Alerte à la fermeture pour les téléchargements pas encore versés aux preuves.
- `--forcer` permet de passer outre, mais c'est toujours écrit dans le journal.

**Guidage**
- Tableau de bord à l'ouverture du navigateur : fiche de l'enquête, méthode avec cases à cocher, pistes, ressources.
- **Lanceur de recherches** : vous tapez un pseudo, un e-mail, un domaine… et vous obtenez d'un coup 5 à 10 recherches prêtes à cliquer (dorks Google, plateformes, registres).
- 9 guides : méthodologie, OPSEC, personne, pseudo, e-mail, téléphone, domaine, image, organisation. Plus une checklist OPSEC interactive.

**Analyse**
- **Fiches cibles** : pour chaque piste de départ, tout ce qui en découle, regroupé par type, avec la chronologie et les preuves liées. Dans l'interface et dans le rapport.
- **Carte des lieux** : les coordonnées GPS des photos s'ajoutent automatiquement aux pistes. La carte (tuiles OpenStreetMap) ne se charge qu'à la demande.
- **Santé des outils** (`enquete outils`, panneau de l'accueil) : quels outils fonctionnent encore. Mis à jour par `kitsune-maj`.

**Automatisation**
- **Pistes détectées automatiquement** : après chaque scan ou capture, Kitsune repère les e-mails, pseudos (profils), téléphones, sous-domaines et URL encore inconnus, et les propose en un clic (`enquete extraire`, ou « Pistes détectées » dans l'interface).
- **Capture d'écran → preuves** : touche Impr. écran ou icône du bureau. L'image est versée directement, horodatée et hachée, dans l'enquête ouverte.
- `enquete scan pseudo|email|telephone|domaine|image|organisation VALEUR` lance les bons outils. Chaque sortie est rangée, hachée et versée aux preuves, et la piste est marquée comme explorée.
- Suivi des **pistes** : chaque sélecteur trouvé a un statut et est relié au sélecteur dont il découle.
- **Chronologie** des événements de l'enquête.
- **Graphe** des liens entre sélecteurs (Graphviz).
- **Rapport HTML et PDF** : notes, graphe, pistes, chronologie, registre des preuves et attestation d'intégrité.

**Preuves**
- Chaque élément est horodaté en UTC, avec son empreinte SHA-256 et sa source.
- Le registre est chaîné : chaque ligne contient le hachage de la précédente. `enquete verifier` détecte toute retouche, d'un fichier comme du registre.
- Captures de pages : HTML, en-têtes, contexte, capture d'écran, archivage Wayback.
- Archive finale chiffrée (GPG AES-256).

**Bureau prêt à l'emploi**
- Raccourcis sur le bureau : Kitsune (interface), Nouvelle enquête, Ouvrir une enquête, Mes enquêtes, Diagnostic, Boîte à outils, Tor Browser, Coffre de mots de passe, Capture d'écran, Assistant de configuration, Mise à jour, Guide utilisateur, PANIQUE, Navigateur jetable.
- Raccourcis clavier : Impr. écran (capture vers les preuves), Ctrl+Alt+N (note rapide), Ctrl+Alt+P (panique).

**Une cinquantaine d'outils**, présentés dans `enquete guide outils` (ou le raccourci « Boîte à outils ») :
- pseudos : Sherlock, Maigret, Blackbird, socialscan, social-analyzer ;
- e-mails : Holehe, h8mail, GHunt, Blackbird ; analyse des e-mails reçus (.eml) intégrée ;
- téléphones : PhoneInfoga, ignorant ;
- réseaux sociaux : Instaloader, Toutatis, gallery-dl, yt-dlp ; recherches Bluesky, Mastodon, Telegram ;
- organisations : API Recherche d'entreprises, CrossLinked, metagoofil ;
- cryptomonnaies : Blockchair (Bitcoin, Ethereum) ;
- domaines : theHarvester, subfinder, Amass, dnstwist, dnsrecon, WhatWeb, recon-ng, SpiderFoot, Shodan, Censys, httpx, dnsx ;
- analyse : Gephi (graphes), OpenRefine (tableaux) ; QGIS en option (`--avec-qgis`) ; mosint (e-mails) avec `--avec-go` ;
- archives : waybackpy, waymore, gau, waybackurls, HTTrack ;
- médias : ExifTool, Tesseract (OCR), poppler, MediaInfo, FFmpeg, Whisper (transcription locale), mat2, Flameshot, GIMP, VLC ;
- documents de la cible : Dangerzone (version sûre) ;
- archivage : wget WARC, WeasyPrint (PDF) ;
- données : ripgrep, fd, csvkit, jq, name-that-hash, hashdeep, DB Browser for SQLite ;
- anonymat : Tor Browser, torsocks, proxychains, KeePassXC.

**Intégration au système**
- Menu « Kitsune » dans les applications.
- Complétion des commandes avec la touche Tab.
- Assistant de premier démarrage.
- `kitsune-maj` met tout à jour (système, outils Python, PhoneInfoga, SpiderFoot).
- `enquete diagnostic` vérifie l'anonymat du poste : VPN, IP, DNS, IPv6, kill-switch, firejail, fuseau, nom d'hôte.

## Installation (construire la VM)

1. Créez une VM (VirtualBox, VMware ou KVM) : 4 Go de RAM, 40 Go de disque, Debian 12 ou 13 installée depuis l'ISO netinst.
   - Bureau : **XFCE**. Décochez « serveur SSH ».
   - Partitionnement : **« Assisté – utiliser un disque entier avec LVM chiffré »** (recommandé). Sans cela, qui récupère le fichier de la VM peut lire tout ce qui n'est pas dans une enquête chiffrée. Si vous distribuez l'image, l'assistant de premier démarrage propose à chaque utilisateur de changer cette phrase de passe.
   - Compte utilisateur : **`osint`**, un nom générique plutôt que le vôtre.
2. Dans les réglages de la VM, **désactivez** le presse-papiers partagé, le glisser-déposer et les dossiers partagés.
3. Copiez ce dossier dans la VM, puis :
   ```bash
   sudo bash install.sh              # options : --avec-ia  --avec-qgis  --avec-go  --sans-durcissement  --sans-outils
   ```
4. Redémarrez. **L'assistant de premier démarrage** s'ouvre et vous guide : nouveau mot de passe, import de votre VPN WireGuard, kill-switch, mise à jour, diagnostic, démo.

## Distribuer une image (OVA)

Une fois la VM installée et testée :

```bash
unset HISTFILE                                    # cette session ne laissera pas d'historique
sudo /opt/kitsune/preparer-image.sh --simulation # voir ce qui serait fait, sans rien toucher
sudo /opt/kitsune/preparer-image.sh              # pour de vrai (confirmations à chaque étape)
```

Le script retire tout ce qui est personnel ou propre à la machine :
- VPN, clés WireGuard (y compris celles des VPN isolés), Wi-Fi enregistrés ;
- enquêtes (y compris les coffres chiffrés), personas, clés API, clé de signature des rapports, Téléchargements, bases KeePassXC ;
- historiques, caches, profils de navigateur, trousseaux, clés SSH et GPG ;
- journaux, baux DHCP, identifiant machine (`machine-id`), clés d'hôte SSH (régénérées au démarrage) ;
- votre nom complet dans le compte et le mot de passe root.

Le mot de passe du compte est remis à une valeur connue (`osint` par défaut, `--mdp` pour la changer). L'assistant de premier démarrage est réarmé, puis l'espace libre et le swap sont remplis de zéros pour que l'image compresse bien. Une **vérification finale** liste ce qui reste.

Ensuite :
1. **Éteignez** la VM, sans la redémarrer : un redémarrage recréerait des identifiants.
2. Exportez-la (VirtualBox : *Fichier → Exporter un appareil virtuel*, OVF 2.0, sans conserver les adresses MAC).
3. Préparez la publication : `./publier.sh kitsune.ova` crée `dist/` avec les empreintes SHA-256, leur signature GnuPG (votre clé personnelle), les notes de version tirées de `CHANGELOG.md` et, si l'image dépasse la limite de GitHub (moins de 2 Gio par fichier), des morceaux de 1900 Mio à recoller avec `cat`. `./publier.sh kitsune.ova --envoyer` crée directement la version sur GitHub (outil `gh`).
4. Reconstruisez l'image régulièrement : les outils OSINT cassent souvent quand les sites changent. Avant chaque publication, `bash tests/essai.sh` vérifie Kitsune de bout en bout (sans réseau) ; GitHub refait cet essai à chaque envoi (onglet Actions).

À la première connexion, l'utilisateur de votre image tombe directement sur l'assistant.

## Déroulé d'une enquête

```bash
enquete nouvelle "dupont-fraude" -t pseudo -s jdupont75 --persona "Julie Martin" --pays FR --vpn wg-fr
enquete ouvrir dupont-fraude            # contrôles → navigateur isolé + tableau de bord
enquete scan pseudo jdupont75           # sherlock, maigret, blackbird… résultats rangés
enquete ajouter email j.dupont@exemple.fr --lien S001 -s "bio GitHub"
enquete scan email j.dupont@exemple.fr  # holehe + h8mail + socialscan + blackbird
enquete chrono 2021-04-02 "Création du compte GitHub" -s https://github.com/jdupont75
enquete preuve ~/Enquetes/dupont-fraude/navigateur/Downloads/profil.html -s https://…
enquete pistes                          # ce qui reste à explorer
enquete croiser                         # pistes déjà vues dans d'autres enquêtes
enquete chercher "Julie" --toutes       # recherche plein texte
enquete coter S002 B2                   # source habituellement fiable, information probablement vraie
enquete surveiller ajouter S003         # veille : alerte si le profil change
enquete securiser ~/Enquetes/dupont-fraude/navigateur/Downloads/cv.pdf   # version sûre avant lecture
enquete fermer                          # verse l'historique de navigation aux preuves
enquete rapport --pdf --signer --horodater --ouvrir   # rapport PDF signé et horodaté
enquete archiver dupont-fraude --chiffrer
```

## Toutes les commandes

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
| `similaires [--toutes] [--seuil 10]` | photos semblables (recadrées, recompressées) |
| `modifier --flou oui\|non --sortie vpn\|tor` | mode flou, sortie Tor |
| `pause [MINUTES]` | rappel de pause (0 = désactivé) |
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

Autres commandes du poste : `kitsune-ui` (interface), `kitsune-panique` (Ctrl+Alt+P), `kitsune-capture` (capture vers les preuves), `kitsune-note` (note rapide, Ctrl+Alt+N), `kitsune-assistant` (assistant), `sudo kitsune-maj` (mises à jour des outils), `sudo kitsune-maj kitsune` (nouvelle version de Kitsune), `sudo kitsune-maj retour` (version précédente), `sudo kitsune-killswitch on|off|status`, `sudo kitsune-netns importer FICHIER.conf NOM` (VPN isolé).

## Structure d'une enquête

```
~/Enquetes/dupont-fraude/
├── enquete.json        fiche (type, persona, pays, VPN, couleur, statut)
├── journal.md          toutes les actions, horodatées UTC
├── selecteurs.csv      pistes et liens entre elles
├── chronologie.csv     événements datés
├── notes/notes.md      cadre, hypothèses, faits confirmés (+ checklist du modèle)
├── identite/persona.md fiche de l'identité fictive
├── preuves/            éléments versés, historiques de navigation + registre.csv (SHA-256 chaîné)
│   └── horodatages/    copies figées du registre et jetons RFC 3161 (.tsr)
├── cotations-preuves.csv  cotation A1–F6 des preuves
├── surveillance.json   pistes sous veille
├── temps.csv           durée de chaque session
├── captures/           captures de pages (HTML, en-têtes, archive.warc.gz) ; auto/ = navigation enregistrée
├── exports/            scans/, graphe, rapports (HTML, PDF, .asc), securises/, surveillance/, echanges/, traductions/, resumes/, transmissions/
└── navigateur/         « $HOME » du navigateur isolé (profil + Downloads)
```

## Contenu du dépôt

| Chemin | Contenu |
|---|---|
| `install.sh` | installation complète sur une Debian 13 fraîche |
| `preparer-image.sh` | nettoyage avant export de l'OVA (`--simulation` pour voir sans rien effacer) |
| `publier.sh` | empreintes, signature, découpage et notes de version d'une OVA |
| `CHANGELOG.md` | journal des versions |
| `tests/essai.sh` · `.github/workflows/` | essai de bout en bout, relancé par GitHub à chaque envoi |
| `formation/` | exercices du mode formation (données fictives) |
| `config.json` | réglages par défaut (VPN obligatoire, capture WARC, modèle de transcription…) |
| `bin/enquete` | l'outil en ligne de commande (toutes les fonctions) |
| `bin/kitsune-ui` · `ui/index.html` | l'interface graphique locale |
| `systeme/` | scripts du poste : assistant, mises à jour, panique, capture, note rapide, fond d'écran, bureau, invite, complétion, tâche de veille (systemd) |
| `systeme/bureau/` | icônes du bureau · `systeme/menu/` : menu « Kitsune » et démarrage automatique |
| `reseau/` | kill-switch nftables (service systemd + exemple de configuration) ; `kitsune-netns` : VPN isolé par enquête |
| `firefox/` | durcissement du navigateur, lanceur de recherches, tableau de bord ; `capture/` : extension de capture automatique |
| `guides/` | guide utilisateur (HTML, en français et en anglais : `guide-utilisateur.en.html`), méthodologie, OPSEC, fiches par type de cible, boîte à outils |
| `docs/` | site de présentation (GitHub Pages : Settings → Pages → branche `main`, dossier `/docs`) |
| `guides/modeles/` | checklists des modèles d'enquête (Trace Labs, entreprise, hameçonnage, image) |
| `branding/` | fond d'écran, logo, avatar de connexion |

## Personnaliser
- `branding/` : fond d'écran et icône (voir `branding/LISEZMOI.md`). Remplacez les fichiers en gardant leur nom, puis relancez `install.sh`. Ils vont dans les dossiers système et survivent donc à `preparer-image.sh`.
- `/opt/kitsune/firefox/recherches.json` : modèles du lanceur de recherches (`{q}` = valeur recherchée).
- `/opt/kitsune/firefox/ressources.json` : liens du tableau de bord.
- `/opt/kitsune/guides/modeles/*.md` : checklists des modèles d'enquête (ajoutez les vôtres sur le même format).
- `/opt/kitsune/firefox/user.js` : préférences Firefox communes.
- `/opt/kitsune/guides/*.md` : guides (ajoutez les vôtres).
- `~/.config/kitsune/config.json` : dossier des enquêtes, service de vérification d'IP, noms d'interfaces VPN, VPN obligatoire ou non, firejail.

## Limites à connaître
- **VPN isolé** : expérimental. Il demande firejail et une configuration WireGuard complète (avec une ligne `DNS`). Les outils lancés par `enquete scan` passent toujours par le VPN principal ; seul le navigateur de l'enquête utilise le tunnel isolé. La capture d'écran (Impr. écran) et la note rapide (Ctrl+Alt+N) visent l'enquête ouverte sans VPN isolé.
- **Interface en anglais** : bêta. Les messages renvoyés par les commandes et les guides restent en français.
- **IA locale** : sur processeur, un résumé prend une à quelques minutes ; donnez 8 Go de mémoire à la VM. Une IA peut se tromper : ses brouillons ne sont jamais des preuves.
- **Capture automatique** : elle enregistre la page telle qu'elle est affichée au chargement ; pour un fil qui se charge en défilant, faites défiler puis Alt+Maj+K. L'extension est propre à Kitsune et non publiée sur le site de Mozilla : elle n'est installée que dans les profils d'enquête, où la vérification de signature des extensions est désactivée.
- **Empreinte « pays »** : le fuseau et la langue suivent la sortie VPN, mais la langue de l'interface de Firefox reste celle du système. Pour les sites les plus exigeants, le mode « uniforme » reste le plus discret.
- **Horodatage** et **veille** passent par Internet (via le VPN) ; la veille ne touche que les enquêtes déverrouillées. Les **traductions** automatiques sont à faire vérifier avant tout usage probant.
- **Non inclus** : ArchiveBox (installation lourde : le WARC intégré et la capture automatique couvrent l'archivage), Sherloq (application graphique à compiler soi-même), les outils de **reconnaissance faciale** (données biométriques, RGPD) et les **bases de données piratées**.
- **Dangerzone** s'installe depuis le dépôt officiel de Freedom of the Press. S'il n'est pas encore disponible pour votre version de Debian, le repli intégré ne traite que les PDF.
- **Transcription** : le modèle Whisper (~500 Mo pour « small ») se télécharge au premier usage. Il est réglable avec `modele_transcription` dans la configuration.
- **Enquêtes chiffrées** : un mot de passe oublié sans la clé de secours rend l'enquête irrécupérable. Pour que le bac à sable du navigateur accède à un coffre déverrouillé, `install.sh` active `user_allow_other` dans `/etc/fuse.conf`. gocryptfs applique alors les droits des fichiers : les autres comptes ne peuvent pas les lire, mais root le peut.
- **Bac à sable des outils** : si firejail refuse de démarrer dans un environnement particulier, l'outil est relancé sans bac à sable. Kitsune l'affiche, et l'inscrit dans la sortie du scan.
- L'outil prévient beaucoup d'erreurs, **pas toutes** : se connecter à un compte personnel reste possible.
- Les scans interrogent les plateformes depuis votre IP de sortie (VPN). `enquete capture` contacte directement le site visé.
- Dans une VM en NAT, l'adresse MAC visible sur le réseau local est celle de l'hôte.
- Le kill-switch exige les **IP** des serveurs VPN. L'assistant les résout pour vous à l'import WireGuard.
- Faites un test de fuite (ipleak.net, BrowserLeaks WebRTC) avant la première vraie enquête. Les liens sont dans le tableau de bord.
- Inscrivez chaque enquête dans un cadre légal (RGPD, vie privée). L'OSINT exploite des informations publiques, sans intrusion ni contact avec la cible.
