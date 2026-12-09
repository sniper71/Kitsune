# Contenu de Kitsune {{VERSION}}

Tout ce que contient l'image Kitsune : fonctions, garde-fous et outils installés. Le mode d'emploi est dans le **guide utilisateur** (icône « Guide Kitsune » sur le bureau de la machine).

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
- **Texte des images** : captures d'écran et images lues par OCR sur la machine, trouvées par la recherche.
- **Recherche plein texte** dans une enquête ou dans toutes (notes, journal, pistes, scans, captures, liens des pages).
- **Veille sur cible** : une page, un pseudo, un domaine… contrôlé régulièrement ; Kitsune signale ce qui change (lignes ajoutées ou retirées, nouveaux comptes, nouveaux sous-domaines) et verse les différences aux preuves. Tâche horaire, seulement si le VPN est actif.
- **Exports** vers Gephi et yEd (GraphML), Maltego (table CSV) et MISP (événement JSON avec marquage TLP).
- **Traduction locale hors ligne** (Argos Translate) des scans, captures et e-mails : rien n'est envoyé en ligne.
- **Hypothèses concurrentes** (onglet Hypothèses, `enquete hypotheses`) : la méthode ACH des analystes du renseignement. Chaque élément est confronté à chaque hypothèse ; la plus solide est celle que le moins d'éléments contredisent. Le tableau figure dans le rapport.
- **Dater un identifiant** (onglet Chronologie, `enquete dater`) : la date de création cachée dans les identifiants X/Twitter, Discord, TikTok, Instagram, Mastodon, LinkedIn et Bluesky, calculée hors ligne et ajoutable à la chronologie.
- **Historique d'une page ou d'un domaine** (`enquete historique`) : versions archivées par la Wayback Machine, comparaison de deux dates, liste des anciennes adresses d'un domaine ; versions et différences versées aux preuves.
- **Même photo de profil** (`enquete avatars`) : les photos de profil des pages visitées sont récupérées et comparées pour relier des comptes, dans l'enquête ou entre enquêtes.
- **Déplier un lien** (`enquete deplier`) : suivre les redirections d'un lien raccourci ou piégé sans l'ouvrir dans un navigateur, avec les signaux d'alerte (domaine qui imite, adresse IP, vocabulaire d'hameçonnage).
- **Identifiants publicitaires partagés** (`enquete traceurs`) : Analytics, AdSense, Facebook Pixel… repérés dans les pages capturées ; deux sites qui partagent un identifiant ont souvent le même propriétaire.
- **Domaines sosies** (`enquete sosies`) : domaines enregistrés qui imitent celui d'une organisation, avec veille et alerte à chaque nouveau.
- **Icône d'un site** (`enquete favicon`) : empreintes Shodan, Censys, FOFA pour trouver les serveurs de la même infrastructure.
- **Auteurs des documents** (`enquete auteurs`) : métadonnées de tous les PDF et documents Office, noms ajoutables aux pistes.
- **Numéro de téléphone hors ligne** (`enquete numero`) : pays, type, opérateur d'origine, écritures à rechercher.
- **Import / export** : pistes en masse depuis un CSV, lieux depuis KML ou GPX ; carte exportée en KML ou GPX.
- **Coffre chiffré des clés API** (Shodan, Hunter, Censys, Numverify, IntelX…) : les clés sont transmises aux seuls outils lancés par Kitsune et n'apparaissent jamais dans les preuves.

**Organisation et qualité**
- **Réglages modifiables** à tout moment (bouton « Réglages » ou `enquete modifier`) : nom, couleur, persona, pays, VPN, VPN isolé, empreinte.
- **Temps passé** compté à chaque session, affiché et repris dans le rapport.
- **Contrôle qualité** avant le rapport : cadre vide, preuves sans source, pistes non cotées, registre non horodaté, téléchargements non versés… avec une note sur 100.
- **Note de synthèse** d'une page pour un décideur (`enquete synthese`) : conclusion, niveau de confiance sur une échelle de probabilité, éléments clés ; reprise en tête du rapport.
- **Rapport en anglais** (`enquete rapport --langue en`) pour des partenaires étrangers.
- **Gabarits de rapport** : standard, judiciaire (constatations), journalistique (vérification), entreprise (due diligence).
- **Portrait d'une page** d'une cible : identités, contacts, lieux, photos, première et dernière trace.
- **Annexe de reproductibilité** dans chaque rapport : outils, commandes exactes, dates, versions.
- **Fuseau probable** de la cible déduit de ses heures d'activité.
- **Rapport caviardé** (`--caviarder`) : e-mails, numéros, IBAN, adresses IP, noms des tiers et pistes écartées masqués pour une diffusion élargie.
- **Durée de conservation** (RGPD) : les enquêtes sans activité depuis 12 mois sont signalées à l'accueil ; suppression définitive avec registre des suppressions, ou prolongation motivée (`enquete conservation`, `enquete purger`).

**Organiser son travail**
- **Recherche universelle** (accueil, `enquete analyser`) : collez une valeur, Kitsune reconnaît son type, l'ajoute et lance les outils adaptés.
- **Tâches avec échéances** (onglet Notes, `enquete tache`), rappelées à l'accueil ; **notes liées** : `S002` et `P12` deviennent des liens vers la piste et la preuve, dans l'interface et dans le rapport.
- **Profil horaire** de la cible (onglet Chronologie) : heures et jours d'activité d'après les événements datés.
- **Variantes de pseudos** repérées dans les scans et les pages capturées (`lune.rousse` ↔ `lune_rousse42`), ajoutables d'un clic.
- **Photos similaires** (empreinte perceptuelle locale) : une même image retrouvée dans l'enquête ou dans toutes, même légèrement recadrée, redimensionnée ou recompressée.

**Contenus choquants, sites sensibles**
- **Mode flou** par enquête : images et vidéos floutées dans le navigateur, révélées au survol ou par Alt+Maj+F.
- **Rappel de pause** après 90 min de session (`enquete pause`).
- **Sortie Tor par enquête** : le navigateur passe par Tor, derrière le VPN ; sortie vérifiée par check.torproject.org à l'ouverture, Tor arrêté à la fermeture.

**Sauvegarde et travail en équipe**
- **Fusionner le travail d'un collègue** (`enquete fusionner`) : pistes, liens, chronologie, preuves et notes d'un paquet reçu ou d'une autre enquête, sans doublon, avec le nom de l'auteur sur chaque élément.
- **Export Trace Labs** (`enquete tracelabs`) : éléments classés par catégorie Search Party, pertinence et preuve, suivi des soumissions, export Markdown et CSV.
- **Sauvegarde automatique** chiffrée pour votre clé dès que le support est branché, avec clé de secours pour restaurer ailleurs.
- **Sauvegarde chiffrée** (AES-256) de tout (enquêtes, personas, clés API) vers une clé USB ou un disque externe, restaurable sur un autre poste. Les enquêtes chiffrées restent chiffrées dans la sauvegarde. Rappel sur l'accueil au-delà de 7 jours.
- **Transmettre une enquête** à un collègue : paquet chiffré pour sa clé, signé par la vôtre ; à la réception, Kitsune vérifie la signature et que le registre des preuves est identique à celui de l'expéditeur. Le profil du navigateur (cookies, sessions de la persona) n'est jamais transmis.

**Méthode**
- **Feuille de route** par type de cible (`enquete feuille`) : étapes recommandées, cochées automatiquement.
- **Alerte « ce site prévient la cible »** dans le navigateur de l'enquête (LinkedIn, stories, messageries, sites de rencontre…).
- **Session sans réseau** (`enquete hors-ligne`) pour ouvrir un document douteux à l'abri.
- **Fiche entreprise** (`enquete entreprise`) : annuaire officiel des entreprises françaises → dirigeants, siège, dates ; SIREN, SIRET et IBAN reconnus.
- **QR codes** lus dans les images ; **adresses placées sur la carte** (`enquete geocoder`) ; **comparaison d'écriture** (`enquete style`) ; **chemin entre deux pistes** (`enquete chemin`).
- **Archivage public** dans la Wayback Machine, avec avertissement (`enquete archive-publique`).
- **Import** des résultats SpiderFoot et Maltego, et des exports de captures Hunchly (`enquete importer-outil`).

**Pages longues et vidéos**
- **Capture défilante** (Alt+Maj+D dans le navigateur de l'enquête) : la page défile écran par écran et devient une image longue versée aux preuves, avec son texte.
- **Images clés d'une vidéo** (`enquete images-cles`) : une image par changement de plan, minutage, planche contact, dates dans la chronologie si la vidéo déclare la sienne.

**Vérifier une image**
- **Authenticité** (`enquete authenticite`) : Content Credentials (C2PA), marques de génération par IA, analyse du niveau d'erreur (ELA) pour repérer les retouches.

**Géolocalisation**
- **Météo historique** (`enquete meteo`) : temps heure par heure à un lieu et une date, pour confronter une photo à la météo du jour.
- **Soleil et ombres** : azimut, hauteur et direction des ombres heure par heure, calculés hors ligne, pour dater ou situer une photo.
- **Overpass Turbo** : requêtes prêtes à l'emploi (église près d'un pont, enseigne lue sur la photo…) à ouvrir dans le navigateur de l'enquête.
- **Recherche inversée d'image** en un clic depuis une preuve (Google Lens, Yandex, Bing, TinEye, dans le navigateur de l'enquête).

**IA locale (option)**
- Résumé d'un fichier, ou brouillon de synthèse de l'enquête, par un modèle qui tourne sur la machine (Ollama) : rien n'est envoyé en ligne. `sudo bash install.sh --avec-ia` (~2 Go). Un brouillon d'IA se vérifie point par point.

**Interface en anglais** (bêta) : bouton FR/EN en haut à droite.

**Entretien et fiabilité**
- **Signaler un problème** (bouton en haut de l'interface, `enquete retour`) : rapport anonymisé (poste, autotest, erreurs) et ticket GitHub pré-rempli.
- **Visite guidée** de l'interface au premier lancement (bouton « ? »).
- **Gestion des VPN** (carte VPN, `enquete vpn`) : import des fichiers WireGuard avec ajout au kill-switch, bascule entre connexions, **test de fuites** (tunnel, route, DNS, IPv6, kill-switch, WebRTC) ; le VPN d'une enquête s'active à son ouverture.
- **Autotest du poste** : contrôle complet en conditions réelles, avec la commande qui corrige chaque point.
- **Journal des erreurs inattendues**, sans données personnelles, à transmettre pour un diagnostic.
- **Diagnostic réseau** (bouton « Réseau », `enquete reseau`) : pas d'Internet ? Kitsune vérifie la carte, l'adresse IPv4, le DHCP, la passerelle, le DNS (UDP et TCP), le kill-switch et l'IPv6, puis affiche la cause probable et la commande pour réparer.
- **Mises à jour depuis l'interface** : une pastille dans la barre du haut et un bandeau annoncent, avec le résumé des nouveautés, une nouvelle version publiée sur GitHub, « Mettre à jour » ouvre un terminal (`sudo kitsune-maj kitsune`). La version précédente est conservée : `sudo kitsune-maj retour`.
- **Outils mis à jour chaque semaine** automatiquement, seulement si un VPN est actif (`/var/log/kitsune-maj.log`).

**Personnalisation**
- **Vos propres outils** dans les scans, par un simple fichier `~/.config/kitsune/outils-perso.json` (exemple : `guides/outils-perso.exemple.json`) : bac à sable, preuves et santé des outils comme les autres.
- **Rapports à votre image** : logo, organisation, mentions en bas de page, couleur.
- **Frise chronologique** interactive.

**Formation**
- **Mode formation** : 6 exercices guidés (e-mail d'hameçonnage, photo à géolocaliser, pivot à partir d'un pseudo, message supprimé à dater, boutiques frauduleuses à relier, image générée par IA) sur des cibles entièrement fictives, hors ligne, avec indices et corrigé. Idéal pour débuter, ou pour une école.

**Personas (sock puppets)**
- Répertoire central chiffrable (`enquete persona`, bouton « Personas » de l'interface) : fiche d'identité fictive, comptes par plateforme (âge, statut, entrée KeePassXC, jamais de mot de passe), historique d'usage.
- **Fiche imprimable** de chaque persona (identité, récit, comptes, alertes, règles d'usage) ; alerte quand un compte inactif depuis plus de 90 jours risque d'être fermé.
- Alertes de cloisonnement : persona partagée entre enquêtes, e-mail, téléphone ou photo commun, pays différent de la sortie VPN, compte dormant à réchauffer, photo non vérifiée.
- Intégration aux enquêtes : choix dans une liste à la création (pays et VPN repris), contrôles et rappel des comptes à l'ouverture, persona **grillée** bloquée, enquêtes exposées listées.
- Volontairement exclus : la création automatisée de comptes et le contournement des vérifications. Le guide rappelle le cadre (consultation passive, aucune personne réelle).

**Sécurité des données**
- **Mon exposition** (`enquete moi`) : vos propres identifiants passés aux mêmes outils qu'une cible, dans une enquête séparée, avec la liste de ce qu'il faut nettoyer.
- **Enquêtes chiffrées** (gocryptfs, AES-256) : chaque enquête peut être rangée dans un coffre, verrouillé à chaque fermeture de session. Une clé de secours est affichée une seule fois à la création. `enquete deverrouiller`, `verrouiller`, `chiffrer` (conversion d'une enquête existante).
- **Bouton panique** (Ctrl+Alt+P, icône PANIQUE, bouton de l'interface) : ferme tous les navigateurs d'enquête, arrête l'interface, verrouille toutes les enquêtes chiffrées (ainsi que les coffres des personas et des clés API), vide le presse-papiers et verrouille l'écran.
- **Binaires vérifiés** : PhoneInfoga, subfinder, gau, amass et waybackurls sont téléchargés depuis leurs publications officielles sur GitHub, et rejetés si leur empreinte SHA-256 ne correspond pas à celle publiée par l'éditeur (`sudo kitsune-binaires`).
- **Outils enfermés** : chaque outil de scan tourne dans un bac à sable firejail (aucun privilège, seccomp). De votre dossier personnel, il ne voit que ses propres fichiers et le dossier du scan.

**Garde-fous**
- **Contrôle d'empreinte** à chaque ouverture de session : le tableau de bord du navigateur vérifie que le fuseau, la langue et WebRTC vus par les sites correspondent à la persona et au pays de sortie.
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

**Licence** : logiciel libre, GNU GPL version 3 ou ultérieure ; nom et logo réservés. Debian et les outils inclus gardent leur propre licence.
