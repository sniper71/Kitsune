# Journal des versions

Les versions suivent le numéro affiché à côté du logo dans l'interface (`enquete --version`).

## [2.1] — 2026-12-09

**Licence** : Kitsune devient un **logiciel libre** sous GNU GPL version 3 ou ultérieure (`LICENSE`) ; le nom et le logo restent réservés (`MARQUE.md`).

**Méthode et sécurité**
- **Feuille de route** (en haut de l'onglet Pistes, `enquete feuille`) : les étapes recommandées pour le type de cible (pseudo, e-mail, téléphone, domaine, image, personne, entreprise), cochées automatiquement quand Kitsune voit l'action faite, avec un bouton « Y aller » et une barre de progression.
- **Alerte « ce site prévient la cible »** : bandeau rouge dans le navigateur de l'enquête sur LinkedIn (profils), stories Instagram et Facebook, Snapchat, TikTok, Telegram, WhatsApp, sites de rencontre, messageries : la personne observée peut voir votre visite ou votre lecture.
- **Session d'analyse sans réseau** (bouton « Hors réseau » en haut, `enquete hors-ligne`) : toutes les connexions coupées pour ouvrir un document douteux ou analyser à l'abri ; au retour, le VPN est attendu et vérifié.

**Nouveaux pivots**
- **Fiche entreprise** (bouton sur une piste organisation, `enquete entreprise SIREN|nom`) : annuaire officiel des entreprises françaises ; dirigeants, siège (et sa position sur la carte), dates de création et de fermeture deviennent des pistes et des événements. SIREN, SIRET et IBAN (clés vérifiées) reconnus dans la recherche universelle et dans les pages capturées.
- **QR codes** lus automatiquement dans les captures et les images (zbar) : contenu ajouté au texte de l'image, au journal et aux pistes détectées.
- **Adresses sur la carte** (onglet Carte, bouton « Sur la carte » d'une piste adresse, `enquete geocoder`) : adresse → coordonnées et coordonnées → adresse, par OpenStreetMap via le VPN.
- **Comparer l'écriture de deux comptes** (onglet Hypothèses, `enquete style`) : indice de ressemblance calculé sur la machine (ponctuation, longueur des phrases, mots-outils, groupes de lettres), avec ses limites.

**Analyse et preuves**
- **Chemin entre deux pistes** (onglet Graphe, `enquete chemin`) : la chaîne de liens qui relie deux éléments, surlignée dans le graphe, avec la source de chaque lien.
- **Archivage public** (bouton sur une preuve, `enquete archive-publique`) : copie dans la Wayback Machine, après un avertissement (un tiers est informé) ; registre `archives-publiques.csv`.
- **Importer depuis d'autres outils** (onglet Pistes, « Importer d'un autre outil… », `enquete importer-outil`) : résultats SpiderFoot (CSV, faux positifs écartés), entités Maltego (CSV), exports de captures Hunchly (dossier ou .zip) versés aux preuves avec leur adresse d'origine.

## [2.0] — 2026-12-08

Version de bêta publique : tout pour tester facilement et faire remonter les problèmes, et de nouvelles fonctions de terrain.

**Bêta-test**
- **Signaler un problème** (bouton en haut de l'interface, `enquete retour`) : rapport prêt à envoyer avec votre description, la configuration du poste, le résultat de l'autotest et les dernières erreurs ; adresses IP, dossier personnel, noms d'enquêtes et de personas retirés ; ticket GitHub pré-rempli ou texte à copier.
- **Visite guidée** au premier lancement de l'interface (bouton « ? » pour la relancer) : VPN, création d'une enquête, onglets, personas, formation, bouton panique.
- **Gestion des VPN** (carte VPN de l'accueil, `enquete vpn`) : importer le fichier WireGuard d'un fournisseur (ajout automatique au kill-switch), activer ou couper une connexion, test de fuites (tunnel, route, DNS, IPv6, kill-switch, WebRTC). Le VPN choisi pour une enquête (`enquete modifier --vpn wg-fr`) est activé tout seul à son ouverture.
- **Annonce des nouvelles versions** : pastille dans la barre du haut, résumé des nouveautés de la version publiée et bouton de mise à jour.

**Nouvelles fonctions**
- **Capture défilante** (Alt+Maj+D ou clic droit dans le navigateur de l'enquête) : la page défile écran par écran, puis Kitsune assemble une image longue versée aux preuves, avec le texte de la page pour la recherche ; un second appui arrête le défilement (fils sans fin).
- **Images clés d'une vidéo** (onglet Preuves, `enquete images-cles`) : une image par changement de plan, minutage, planche contact ; dates dans la chronologie si la vidéo déclare sa date d'enregistrement.
- **Fusionner le travail d'un collègue** (onglet Preuves, `enquete fusionner`) : pistes, liens, chronologie, preuves et notes d'un paquet reçu ou d'une autre enquête, sans doublon, avec le nom de l'auteur sur chaque élément ; signature et registre vérifiés.
- **Mon exposition** (carte de l'accueil, `enquete moi`) : vos propres pseudos, e-mails, numéros, domaines et nom passés aux mêmes outils qu'une cible, dans une enquête séparée, avec une liste à cocher de ce qu'il faut nettoyer.
- **Export Trace Labs** (enquêtes créées avec le modèle Trace Labs, `enquete tracelabs`) : éléments classés par catégorie Search Party avec pertinence et preuve, suivi de ce qui est soumis, export Markdown et CSV prêt à copier.
- **Fiche imprimable d'une persona** (bouton « Fiche imprimable », `enquete persona fiche`) : identité, récit, comptes, alertes et règles d'usage ; alerte quand un compte inactif depuis plus de 90 jours risque d'être fermé par la plateforme.

**Divers**
- `publier.sh --lien-image URL` : image hébergée ailleurs (archive.org…), empreintes et signature sur GitHub ; chemin relatif de l'image accepté.
- Page du dépôt de l'image enrichie (fonctionnement, déroulé d'une enquête, captures).

## [1.9] — 2026-12-07

**Fiabilité**
- **Code découpé en 21 fichiers thématiques** (`lib/enquete/00-socle.py` … `20-ocr-sosies-portrait.py`), chargés dans l'ordre par `bin/enquete` : même comportement, corrections plus sûres. `install.sh`, la mise à jour et le retour arrière copient le nouveau dossier `lib/`.
- **Essai de l'interface** (`tests/interface.py`, Playwright) : chaque vue, chaque onglet et les principales fenêtres sont ouverts, en français et en anglais ; la moindre erreur JavaScript fait échouer l'essai (aussi sur GitHub Actions).
- **Autotest du poste** (panneau Santé des outils, `enquete autotest`) : contrôle complet en conditions réelles (Firefox, extension, firejail, gocryptfs, VPN, kill-switch, IPv6, DNS, Tor, programmes, droits, sauvegarde) avec la commande qui corrige chaque point ; rapport sans adresse IP ni dossier personnel.
- **Journal d'erreurs** (`enquete erreurs`, bouton dans le panneau Santé) : toute erreur inattendue de la ligne de commande ou de l'interface est notée avec sa trace, dossier personnel et e-mails masqués.
- **Interface plus rapide** sur les grosses enquêtes : fiches cibles et croisement entre enquêtes mis en cache et recalculés seulement quand leurs fichiers changent (fiches cibles environ 6 fois plus rapides sur 300 pistes et 400 preuves).

**Fonctions**
- **Texte des images** (OCR) : captures d'écran et images lues sur la machine pendant la session et à la fermeture ; la recherche plein texte les trouve (`enquete ocr`, bouton de l'onglet Preuves).
- **Domaines sosies** (bouton « Sosies », `enquete sosies [--surveiller]`) : domaines enregistrés qui imitent un domaine, avec veille et notification à chaque nouveau sosie.
- **Portrait d'une page** d'une cible (onglet Fiches cibles, `enquete portrait`) : identités, contacts, lieux, photos de profil, première et dernière trace.
- **Gabarits de rapport** (`rapport --gabarit judiciaire|journalistique|entreprise`) : ordre et titres des sections selon l'usage, section « cadre et méthode de collecte ».
- **Trois nouveaux exercices** : dater un message supprimé, relier deux boutiques frauduleuses, repérer une image générée par IA (6 au total).
- Le portrait et la note de synthèse n'affichent une hypothèse « retenue » que si elle se détache vraiment (pas en cas d'égalité).

## [1.8] — 2026-12-07

**Relier des sites et des documents**
- **Identifiants publicitaires partagés** (onglet Pistes, `enquete traceurs`) : Google Analytics, Tag Manager, AdSense, Facebook Pixel, Yandex Metrica, Hotjar, Clarity, TikTok Pixel, Amazon Partenaires relevés dans les pages capturées ; les sites qui partagent un identifiant sont signalés, dans l'enquête ou entre enquêtes.
- **Empreinte de l'icône d'un site** (bouton « Icône », `enquete favicon`) : empreintes Shodan/FOFA (mmh3) et Censys/ZoomEye (md5), requêtes prêtes à copier.
- **Auteurs des documents** (onglet Preuves, `enquete auteurs`) : auteur, société, logiciel et dates de tous les PDF et documents Office, noms ajoutables aux pistes.
- **Numéro de téléphone hors ligne** (`enquete numero`, et dans chaque scan de numéro) : pays, type, opérateur d'origine, zone, fuseau et écritures à rechercher (libphonenumber).

**Vérifier une image**
- **Authenticité** (bouton sur chaque image, `enquete authenticite`) : Content Credentials (C2PA), marques de génération par IA, logiciels, et analyse du niveau d'erreur (ELA) affichée à côté de l'image.
- **Météo historique** (onglet Carte, `enquete meteo`) : temps heure par heure à un lieu et une date (Open-Meteo, via le VPN).

**Méthode et confort**
- **Fuseau probable** déduit du profil horaire (au moins 12 événements).
- **Annexe de reproductibilité** dans chaque rapport : outils lancés, commande exacte, date, code retour, bac à sable, version.
- **Import** de pistes (CSV) et de lieux (KML, GPX) ; **export de la carte** en KML ou GPX.
- **Sauvegarde automatique** (carte Sauvegarde, `enquete sauvegarde-auto`) : chiffrée pour votre clé dès que le support est branché, clé de secours protégée par mot de passe pour restaurer ailleurs.
- `install.sh` ajoute `python3-phonenumbers`.

## [1.7] — 2026-12-07

**Pivots**
- **Dater un identifiant** (onglet Chronologie, `enquete dater`) : date de création cachée dans les identifiants X/Twitter, Discord, TikTok, Instagram, Mastodon, LinkedIn et Bluesky, calculée hors ligne, ajoutable à la chronologie.
- **Historique d'une page ou d'un domaine** (bouton « Historique », `enquete historique`) : versions archivées par la Wayback Machine, comparaison de deux dates (versions et différences versées aux preuves), anciennes adresses d'un domaine.
- **Même photo de profil** (onglet Preuves, `enquete avatars`) : photos de profil des pages capturées récupérées et comparées, dans l'enquête ou entre enquêtes.
- **Déplier un lien** (bouton « Déplier », `enquete deplier`) : redirections suivies une à une sans navigateur, enveloppes Google/Facebook/Outlook retirées, signaux d'hameçonnage.

**Rigueur**
- **Hypothèses concurrentes** (nouvel onglet Hypothèses, `enquete hypotheses`) : méthode ACH, classement par éléments contradictoires, éléments non diagnostiques signalés ; tableau dans le rapport.
- **Note de synthèse** d'une page (onglet Rapports, `enquete synthese`) : conclusion, niveau de confiance sur une échelle de probabilité, éléments clés ; reprise en tête du rapport.
- **Rapport en anglais** (`enquete rapport --langue en`).

**Conformité et sécurité**
- **Rapport caviardé** (`--caviarder --garder S001`) : e-mails, numéros, IBAN, IP, noms des tiers et pistes écartées masqués, graphe compris.
- **Durée de conservation** (RGPD) : enquêtes inactives depuis 12 mois signalées à l'accueil ; suppression définitive avec registre des suppressions, ou prolongation motivée (`enquete conservation`, `enquete purger`).
- **Contrôle d'empreinte** à chaque ouverture de session, sur le tableau de bord du navigateur : fuseau, langue et WebRTC comparés aux réglages de l'enquête.

**Documentation et dépôts**
- Le dépôt source est désormais présenté comme **dépôt de construction depuis Debian 13** (README refait, en français et en anglais).
- **Dépôt de distribution** séparé pour l'image : modèles dans `distribution/` (README fr/en, catalogue `CONTENU.md`) ; `publier.sh` les remplit, pousse le dépôt et crée la version (`--depot-image`, `--phrase-disque`).
- `preparer-image.sh` vérifie que le dépôt source reste utilisable pour la mise à jour intégrée et retire vos identifiants git/GitHub et le dossier `dist/`.
- Référence complète des commandes : `guides/commandes.md` (`enquete guide commandes`). Site : boutons « Télécharger l'image » et « Construire depuis Debian ».

## [1.6] — 2026-12-03

**Organiser son travail**
- **Recherche universelle** à l'accueil (`enquete analyser`) : type reconnu en direct, piste ajoutée, outils installés lancés.
- **Tâches avec échéances** (onglet Notes, `enquete tache`) ; les tâches proches ou en retard s'affichent à l'accueil.
- **Notes liées** : `S002` (piste) et `P12` (preuve n° 12) deviennent des liens dans l'aperçu des notes et dans le rapport.
- **Profil horaire** (onglet Chronologie, `enquete profil-horaire`) : heures et jours d'activité.
- **Variantes de pseudos** (onglet Pistes, `enquete variantes`) trouvées dans les scans et les pages capturées.
- **Photos similaires** (onglet Preuves, `enquete similaires`) par empreinte perceptuelle, dans l'enquête ou toutes (même légèrement recadrées ou recompressées).

**Bien-être et sécurité**
- **Mode flou** par enquête (`enquete modifier --flou oui`) : images floutées, révélées au survol ou par Alt+Maj+F (extension 1.2).
- **Rappel de pause** pendant les longues sessions (90 min par défaut, `enquete pause`).
- **Sortie Tor par enquête** (`enquete modifier --sortie tor`) : Tor derrière le VPN, vérifié à l'ouverture, arrêté à la fermeture ; Tor n'est plus jamais lancé au démarrage du système.

**Documentation**
- **Site de présentation** dans `docs/` (GitHub Pages).
- **Guide utilisateur en anglais** (`guides/guide-utilisateur.en.html`) et **README en anglais** (`README.en.md`).

## [1.5] — 2026-12-03

**Fiabilité**
- **Diagnostic réseau** (bouton « Réseau », `enquete reseau`, menu) : carte, adresse IPv4, DHCP, passerelle, DNS en UDP et en TCP, kill-switch, IPv6 ; affiche la cause probable et la commande pour réparer.
- **Mises à jour de Kitsune depuis l'interface** : un bandeau signale une nouvelle version publiée sur GitHub ; « Mettre à jour » ouvre un terminal (`sudo kitsune-maj kitsune`). La version précédente est conservée : `sudo kitsune-maj retour`. `enquete version` compare les versions.
- **Mise à jour hebdomadaire automatique des outils**, uniquement si un VPN est actif (journal : `/var/log/kitsune-maj.log`).
- Le contrôle IPv6 du diagnostic d'anonymat regarde les adresses réellement présentes (et non plus un réglage que NetworkManager peut contredire).
- Contrôle du **chiffrement du disque** dans le diagnostic ; l'assistant propose de changer la phrase de passe LUKS d'une image distribuée.

**Personnalisation**
- **Outils personnalisés** : déclarez vos outils dans `~/.config/kitsune/outils-perso.json` ; ils rejoignent les scans (bac à sable, preuves, santé des outils). `enquete outils-perso`, exemple dans `guides/outils-perso.exemple.json`.
- **Rapports à votre image** : logo, organisation, mentions en bas de chaque page, couleur (onglet Rapports, `enquete style-rapport`).
- **Frise chronologique** interactive dans l'onglet Chronologie.

**Nouveaux outils**
- httpx et dnsx (ProjectDiscovery, empreintes vérifiées), Gephi, OpenRefine ; QGIS en option (`--avec-qgis`) ; mosint avec `--avec-go`.

## [1.4] — 2026-12-03

**Organisation**
- **Réglages d'une enquête existante** (bouton « Réglages », `enquete modifier`) : nom, couleur, persona, pays, VPN, empreinte du navigateur.
- **Temps passé** par enquête, compté à chaque session, affiché dans l'en-tête et repris dans le rapport.
- **Contrôle qualité** avant le rapport (onglet Rapports, `enquete controle`) : cadre vide, preuves sans source, pistes non cotées, registre non horodaté…

**Données**
- **Sauvegarde chiffrée** (AES-256) de toutes les enquêtes, des personas et des clés API vers une clé USB ou un disque externe ; les enquêtes chiffrées y restent chiffrées. `enquete sauvegarder` / `restaurer`, carte « Sauvegarde » de l'accueil, rappel au-delà de 7 jours.
- **Transmettre une enquête à un collègue** : paquet chiffré pour lui seul et signé (`enquete transmettre --pour CLE.asc`), vérifié à l'arrivée (`enquete recevoir`) : signature, registre identique. Le profil du navigateur n'est jamais inclus.

**Terrain**
- **Aide à la géolocalisation** (onglet Carte) : position du soleil et direction des ombres heure par heure, hors ligne (`enquete soleil`) ; requêtes Overpass Turbo prêtes à l'emploi (`enquete overpass`).
- **Recherche inversée d'image** en un clic depuis une preuve : l'image est préparée dans le navigateur de l'enquête pour Google Lens, Yandex, Bing et TinEye.
- **VPN isolé par enquête** (expérimental) : chaque enquête peut avoir son propre tunnel WireGuard dans un espace réseau séparé ; plusieurs enquêtes peuvent alors être ouvertes en même temps (`sudo kitsune-netns importer`, `enquete modifier --vpn-isole`).

**Confort**
- **Interface en anglais** (bêta) : bouton FR/EN en haut à droite.
- **Résumé par IA locale** (option `install.sh --avec-ia`, Ollama) : résumé d'un fichier ou brouillon de synthèse de l'enquête, sans rien envoyer en ligne.
- **Correction réseau** : dans une machine virtuelle, la carte filaire garde sa propre adresse MAC (une MAC aléatoire empêchait VirtualBox de donner une adresse IPv4 : plus d'Internet). L'IPv6 est désormais vraiment désactivé (NetworkManager et démarrage du noyau).
- `install.sh` copie désormais aussi `formation/`, `tests/`, `CHANGELOG.md` et `publier.sh` (la page Formation était vide).
- Si le navigateur d'une enquête se ferme aussitôt, ses messages d'erreur sont affichés et gardés dans `~/.local/state/kitsune/navigateur-NOM.log`.

## [1.3] — 2026-12-03

**Preuves et traçabilité**
- **Capture automatique des pages visitées** : pendant une session, chaque page est enregistrée (HTML affiché + capture de la zone visible), hachée et versée aux preuves. Badge REC dans le navigateur (clic = pause), Alt+Maj+K pour capturer après un défilement. Désactivable : `enquete ouvrir NOM --sans-capture-auto` ou `"capture_auto": false`.
- **Horodatage certifié RFC 3161** du registre des preuves et des rapports (`enquete horodater`, case « Horodatage certifié »). Seule l'empreinte est envoyée à l'autorité. Vérifié par `enquete verifier`.
- **Signature des rapports** (GnuPG) avec clé publique jointe (`enquete rapport --signer`, `enquete signature`).
- **Cotation des sources** A1–F6 (code de l'Amirauté) sur les pistes et les preuves, reprise dans le rapport (`enquete coter`).

**Méthode**
- **Croisement entre enquêtes** : une piste déjà présente dans une autre enquête est signalée (pastille « aussi dans »), `enquete croiser`.
- **Recherche plein texte** dans une ou toutes les enquêtes (onglet Recherche, `enquete chercher`).
- **Veille sur cible** : contrôle régulier d'une piste (page, comptes, sous-domaines…) et alerte en cas de changement (`enquete surveiller`, bouton « Veiller », tâche horaire si le VPN est actif).
- **Exports** vers Gephi/yEd (GraphML), Maltego (CSV) et MISP (JSON, marquage TLP) : `enquete exporter`.
- **Traduction locale hors ligne** (Argos Translate) des scans, captures et e-mails : `enquete traduire`, bouton « Traduire ».

**Anonymat**
- **Navigateur cohérent avec le pays de sortie** (nouveau mode d'empreinte par défaut « pays ») : fuseau horaire et langue suivent le pays du VPN, la protection anti-empreinte de Firefox reste active pour le reste.
- **Coffre chiffré des clés API** (Shodan, Hunter, Censys, Numverify…), transmises aux seuls outils lancés par Kitsune, jamais aux preuves : `enquete cles`, carte « Clés API » de l'accueil.

**Formation et publication**
- **Mode formation** : 3 exercices guidés sur des cibles fictives, hors ligne, avec indices et corrigé (`enquete formation`, bouton Formation).
- **Publication** : `publier.sh` (empreintes, signature, découpage sous 2 Gio pour GitHub, notes de version), essai de bout en bout `tests/essai.sh`, vérifications automatiques sur GitHub.

**Corrections**
- `preparer-image.sh` supprime désormais aussi `~/Enquetes/.coffres` (enquêtes chiffrées, personas, clés API) avant l'export de l'image.
- Dangerzone s'installe sur Debian 13 (format de clé accepté par le nouveau vérificateur d'apt).
- L'icône Kitsune ne rouvre plus l'adresse d'une interface arrêtée.

## [1.2] — 2026-12-03
- Historique de navigation de chaque session versé aux preuves ; archives WARC à chaque capture ; rapport PDF direct.
- Version sûre des documents (Dangerzone) ; pièces jointes en quarantaine ; navigateur jetable.
- Scans crypto (Blockchair), e-mail reçu (.eml), audio/vidéo (transcription Whisper locale).
- Bluesky, Mastodon, Telegram ; Blackbird, metagoofil, CrossLinked ; modèles d'enquête (Trace Labs…) ; note rapide Ctrl+Alt+N.
- La vérification des outils se relance après une mise à jour ; numéro de version dans l'interface.

## [1.1]
- Interface graphique locale ; enquêtes chiffrées (gocryptfs) ; bouton panique ; outils isolés (firejail) ; santé des outils.
- Fiches cibles, carte, capture d'écran vers les preuves, extraction automatique des pistes, surveillance du VPN.
- Gestion des personas (sock puppets).

## [1.0]
- Première version : enquêtes cloisonnées (navigateur isolé par enquête, contrôles VPN), registre de preuves chaîné SHA-256, guides de méthode, kill-switch, assistant, image prête à distribuer.
