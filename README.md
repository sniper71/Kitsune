# 🦊 Kitsune

> Dans la mythologie japonaise, le kitsune est un renard esprit qui change d'apparence et gagne une queue à chaque étape de sa sagesse.
> Ici, les déguisements sont vos **personas** et chaque queue est une **enquête cloisonnée**.

> 📘 **Vous utilisez Kitsune ?** Lisez le **guide utilisateur** : icône « Guide Kitsune » sur le bureau, ou commande `enquete aide` (fichier `guides/guide-utilisateur.html`).
> Ce README s'adresse à ceux qui **construisent** l'image.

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
- Une persona et une sortie VPN (pays, interface) par enquête, contrôlées à chaque ouverture.
- Une seule enquête ouverte à la fois.
- Kill-switch nftables : rien ne sort hors VPN.

**Traçabilité**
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

**Personas (sock puppets)**
- Répertoire central chiffrable (`enquete persona`, bouton « Personas » de l'interface) : fiche d'identité fictive, comptes par plateforme (âge, statut, entrée KeePassXC, jamais de mot de passe), historique d'usage.
- Alertes de cloisonnement : persona partagée entre enquêtes, e-mail, téléphone ou photo commun, pays différent de la sortie VPN, compte dormant à réchauffer, photo non vérifiée.
- Intégration aux enquêtes : choix dans une liste à la création (pays et VPN repris), contrôles et rappel des comptes à l'ouverture, persona **grillée** bloquée, enquêtes exposées listées.
- Volontairement exclus : la création automatisée de comptes et le contournement des vérifications. Le guide rappelle le cadre (consultation passive, aucune personne réelle).

**Sécurité des données**
- **Enquêtes chiffrées** (gocryptfs, AES-256) : chaque enquête peut être rangée dans un coffre, verrouillé à chaque fermeture de session. Une clé de secours est affichée une seule fois à la création. `enquete deverrouiller`, `verrouiller`, `chiffrer` (conversion d'une enquête existante).
- **Bouton panique** (Ctrl+Alt+P, icône PANIQUE, bouton de l'interface) : ferme tous les navigateurs d'enquête, arrête l'interface, verrouille toutes les enquêtes chiffrées, vide le presse-papiers et verrouille l'écran.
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
- domaines : theHarvester, subfinder, Amass, dnstwist, dnsrecon, WhatWeb, recon-ng, SpiderFoot, Shodan, Censys ;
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
   - Compte utilisateur : **`osint`**, un nom générique plutôt que le vôtre.
2. Dans les réglages de la VM, **désactivez** le presse-papiers partagé, le glisser-déposer et les dossiers partagés.
3. Copiez ce dossier dans la VM, puis :
   ```bash
   sudo ./install.sh                 # options : --avec-go  --sans-durcissement  --sans-outils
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
- VPN, clés WireGuard, Wi-Fi enregistrés ;
- enquêtes, Téléchargements, bases KeePassXC ;
- historiques, caches, profils de navigateur, trousseaux, clés SSH et GPG ;
- journaux, baux DHCP, identifiant machine (`machine-id`), clés d'hôte SSH (régénérées au démarrage) ;
- votre nom complet dans le compte et le mot de passe root.

Le mot de passe du compte est remis à une valeur connue (`osint` par défaut, `--mdp` pour la changer). L'assistant de premier démarrage est réarmé, puis l'espace libre et le swap sont remplis de zéros pour que l'image compresse bien. Une **vérification finale** liste ce qui reste.

Ensuite :
1. **Éteignez** la VM, sans la redémarrer : un redémarrage recréerait des identifiants.
2. Exportez-la (VirtualBox : *Fichier → Exporter un appareil virtuel*, OVF 2.0, sans conserver les adresses MAC).
3. Publiez l'OVA avec son empreinte : `sha256sum poste-osint.ova > poste-osint.ova.sha256`.
4. Reconstruisez l'image régulièrement : les outils OSINT cassent souvent quand les sites changent.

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
enquete securiser ~/Enquetes/dupont-fraude/navigateur/Downloads/cv.pdf   # version sûre avant lecture
enquete fermer                          # verse l'historique de navigation aux preuves
enquete rapport --pdf --ouvrir          # rapport HTML + PDF
enquete archiver dupont-fraude --chiffrer
```

## Toutes les commandes

| Commande | Rôle |
|---|---|
| `nouvelle NOM` | créer une enquête (assistant interactif si options absentes ; `--modele tracelabs\|entreprise\|hameconnage\|image`) |
| `ouvrir NOM` | contrôles puis navigateur isolé (`--essai`, `--forcer`, `--sans-vpn`, `-y`) |
| `fermer` | clore la session, verser l'historique de navigation aux preuves, signaler les téléchargements non versés |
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
| `jetable` | navigateur jetable hors enquête |
| `rapport --pdf` | rapport HTML + PDF |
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

Autres commandes du poste : `kitsune-ui` (interface), `kitsune-panique` (Ctrl+Alt+P), `kitsune-capture` (capture vers les preuves), `kitsune-note` (note rapide, Ctrl+Alt+N), `kitsune-assistant` (assistant), `sudo kitsune-maj` (mises à jour), `sudo kitsune-killswitch on|off|status`.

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
├── captures/           captures de pages (HTML, en-têtes, archive.warc.gz)
├── exports/            scans/, graphe, rapports (HTML, PDF), securises/ (versions sûres)
└── navigateur/         « $HOME » du navigateur isolé (profil + Downloads)
```

## Contenu du dépôt

| Chemin | Contenu |
|---|---|
| `install.sh` | installation complète sur une Debian 13 fraîche |
| `preparer-image.sh` | nettoyage avant export de l'OVA (`--simulation` pour voir sans rien effacer) |
| `config.json` | réglages par défaut (VPN obligatoire, capture WARC, modèle de transcription…) |
| `bin/enquete` | l'outil en ligne de commande (toutes les fonctions) |
| `bin/kitsune-ui` · `ui/index.html` | l'interface graphique locale |
| `systeme/` | scripts du poste : assistant, mises à jour, panique, capture, note rapide, fond d'écran, bureau, invite, complétion |
| `systeme/bureau/` | icônes du bureau · `systeme/menu/` : menu « Kitsune » et démarrage automatique |
| `reseau/` | kill-switch nftables (service systemd + exemple de configuration) |
| `firefox/` | durcissement du navigateur, lanceur de recherches, tableau de bord |
| `guides/` | guide utilisateur (HTML), méthodologie, OPSEC, fiches par type de cible, boîte à outils |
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
- **Non inclus** : ArchiveBox (installation lourde : le WARC intégré couvre l'archivage normalisé), Sherloq (application graphique à compiler soi-même), les outils de **reconnaissance faciale** (données biométriques, RGPD) et les **bases de données piratées**.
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
