# 🦊 Kitsune — dépôt source

> Dans la mythologie japonaise, le kitsune est un renard esprit qui change d'apparence et gagne une queue à chaque étape de sa sagesse.
> Ici, les déguisements sont vos **personas** et chaque queue est une **enquête cloisonnée**.

Kitsune est un poste de travail OSINT : une Debian où chaque enquête a son propre navigateur, sa persona, sa sortie VPN, son journal et son registre de preuves, avec des garde-fous contre les erreurs classiques et des outils qui collectent, rangent, relient et produisent le rapport.

**Ce dépôt sert à construire Kitsune à partir d'une Debian 13**, puis à fabriquer l'image distribuée.
Pour simplement **utiliser** Kitsune, téléchargez l'image prête à importer dans le dépôt de distribution [**Kitsune-image**](https://github.com/sniper71/Kitsune-image).

🇬🇧 [English version](README.en.md) · 📦 [Ce que contient Kitsune](distribution/CONTENU.md) · ⌨️ [Toutes les commandes](guides/commandes.md) · 📘 [Guide utilisateur](guides/guide-utilisateur.html) · 📝 [Nouveautés](CHANGELOG.md)

## Deux dépôts

| Dépôt | Pour qui | Contenu |
|---|---|---|
| **Kitsune** (celui-ci) | ceux qui construisent ou font évoluer l'outil | code, scripts d'installation et de construction de l'image, guides, exercices, tests |
| **Kitsune-image** | les utilisateurs | l'image `.ova` dans les *Releases*, son mode d'emploi (téléchargement, vérification, premier démarrage), la liste de ce qu'elle contient et les nouveautés |

Le dépôt de distribution n'est pas écrit à la main : `publier.sh` le remplit à partir des modèles du dossier [`distribution/`](distribution/) à chaque version.

```
Debian 13 neuve ──install.sh──▶ VM Kitsune ──preparer-image.sh──▶ VM nettoyée ──export──▶ kitsune.ova ──publier.sh──▶ Kitsune-image
                                    ▲                                                                                 (Releases + README)
                     git pull + install.sh (mise à jour)
```

## 1. Préparer la machine Debian

1. Créez une machine virtuelle (VirtualBox conseillé ; VMware ou KVM conviennent) : **4 Go** de mémoire (8 Go pour l'IA locale), **40 Go** de disque, 2 processeurs ou plus.
2. Installez **Debian 13** depuis l'ISO *netinst* :
   - environnement de bureau : **XFCE** seulement ; décochez « serveur SSH » ;
   - partitionnement : **« Assisté – utiliser un disque entier avec LVM chiffré »**. Si vous comptez distribuer l'image, choisissez une phrase de passe que vous publierez (`publier.sh --phrase-disque`) : l'assistant de premier démarrage propose à chaque utilisateur de la changer ;
   - compte utilisateur : **`osint`** (un nom générique, jamais le vôtre).
3. Dans la configuration de la VM, **désactivez** le presse-papiers partagé, le glisser-déposer et les dossiers partagés. Ces réglages partent avec l'image exportée.

## 2. Installer Kitsune

Dans la VM, en tant qu'`osint` :

```bash
sudo apt install -y git
git clone https://github.com/sniper71/Kitsune.git ~/Kitsune
cd ~/Kitsune && sudo bash install.sh
sudo reboot
```

Comptez 30 à 60 minutes selon la connexion. Options de `install.sh` :

| Option | Effet |
|---|---|
| `--avec-ia` | IA locale (Ollama + modèle qwen2.5:3b, ~2 Go) pour les résumés |
| `--avec-qgis` | QGIS (cartographie avancée, ~1 Go) |
| `--avec-go` | chaîne Go et outils qui en dépendent (mosint) |
| `--sans-durcissement` | ne touche pas au système : fuseau, nom d'hôte, adresses MAC, IPv6, services (machine de test) |
| `--sans-outils` | seulement `enquete`, Firefox et le kill-switch, sans les outils OSINT (développement) |

Ce que fait `install.sh` : paquets Debian, outils Python isolés (pipx), binaires téléchargés depuis leurs publications officielles et **vérifiés par SHA-256**, Firefox durci et profils d'enquête, firejail, Tor (jamais lancé au démarrage), kill-switch nftables, IPv6 coupé, adresses MAC, bureau et menus, tâches planifiées (veille, mises à jour hebdomadaires sous VPN), installation dans `/opt/kitsune` (copie de la version précédente dans `/opt/kitsune.precedent`) et mémorisation du dépôt source dans `/etc/kitsune/source`.

Au redémarrage, l'**assistant de premier démarrage** s'ouvre : mot de passe, VPN WireGuard, kill-switch, mise à jour, diagnostic, démonstration.

## 3. Vérifier la machine construite

```bash
enquete version         # version installée
enquete diagnostic      # anonymat : VPN, IP, DNS, IPv6, kill-switch, firejail…
enquete outils          # santé des outils (les options non installées apparaissent en gris)
enquete demo            # enquête d'exemple complète
enquete autotest        # contrôle complet du poste réel (navigateur, bac à sable, réseau, Tor, programmes)
bash ~/Kitsune/tests/essai.sh   # essai de bout en bout, sans réseau (20 étapes)
```

## 4. Mettre à jour une machine construite

```bash
cd ~/Kitsune && git pull && sudo bash install.sh
```
Ou depuis l'interface (bandeau « nouvelle version ») : `sudo kitsune-maj kitsune`. Retour à la version précédente : `sudo kitsune-maj retour`. Les outils se mettent à jour seuls chaque semaine quand un VPN est actif (`sudo kitsune-maj` pour forcer).

## 5. Fabriquer l'image (OVA)

Sur une VM installée, à jour et testée :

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
2. Exportez-la : VirtualBox, *Fichier → Exporter un appareil virtuel*, format OVF 2.0, politique d'adresses MAC « retirer toutes les adresses ».

## 6. Publier dans le dépôt de distribution

Une seule fois, créez le dépôt de distribution (outil [`gh`](https://cli.github.com) connecté à votre compte) :

```bash
gh repo create sniper71/Kitsune-image --public --description "Kitsune : image OSINT prête à l'emploi"
```

Puis, à chaque version, depuis ce dépôt (sur la machine où se trouve l'OVA) :

```bash
./publier.sh kitsune.ova --phrase-disque "PHRASE"             # prépare tout dans dist/kitsune-VERSION/
./publier.sh kitsune.ova --phrase-disque "PHRASE" --envoyer   # … et publie
```

`publier.sh` :
- découpe l'image en morceaux de 1900 Mio si elle dépasse la limite de GitHub (2 Gio par fichier) ;
- calcule les empreintes `SHA256SUMS` et les **signe avec votre clé GnuPG personnelle** (créez-en une une fois : `gpg --quick-generate-key "Votre nom <adresse>"`) ; la clé publique est jointe ;
- rédige les notes de version à partir de `CHANGELOG.md` ;
- produit `depot-image/` : `README.md`, `README.en.md`, `CONTENU.md` et `CHANGELOG.md` du dépôt de distribution, remplis à partir de `distribution/` (version, empreinte de votre clé, phrase de passe du disque, liens) ;
- avec `--envoyer` : pousse ces fichiers dans le dépôt de distribution et crée la version `vX.Y` avec l'image et ses empreintes.

Le dépôt de distribution s'appelle par défaut `<dépôt source>-image` ; autre nom : `--depot-image PROPRIO/NOM` (ou la variable `KITSUNE_DEPOT_IMAGE`).

Image hébergée ailleurs (archive.org…, sans limite de taille) : `./publier.sh kitsune.ova --lien-image https://archive.org/details/…`. Le README du dépôt de distribution pointe alors vers ce lien, et la version GitHub ne contient que les empreintes et la signature, qui font foi. Sur archive.org, renseignez l'empreinte SHA-256 dans la description et renvoyez vers GitHub pour la vérification.

Reconstruisez l'image régulièrement : les outils OSINT cassent souvent quand les sites changent. Entre deux images, les utilisateurs reçoivent les nouvelles versions de Kitsune par la mise à jour intégrée.

## Faire évoluer Kitsune

- **Numéro de version** : `VERSION` en tête de `bin/enquete`, et une section dans `CHANGELOG.md` (reprise dans les notes de version).
- **Code** : `bin/enquete` charge dans l'ordre les fichiers thématiques de `lib/enquete/` (`00-socle.py` … `23-methode.py`), dans un même espace de noms ; `VERSION` reste en tête de `bin/enquete` (les postes en service la lisent sur GitHub).
- **Essais** : `bash tests/essai.sh` avant chaque envoi (commandes, puis interface avec `tests/interface.py` si Playwright est installé : `pip install playwright && playwright install chromium`) ; GitHub le relance à chaque `push` (onglet *Actions*).
- **Diagnostic** sur une machine réelle : `enquete autotest` et `enquete erreurs --detail` (sans adresse IP ni dossier personnel).
- **Documentation** : guide utilisateur en français et en anglais (`guides/guide-utilisateur*.html`), guides de méthode (`guides/*.md`), catalogue `distribution/CONTENU.md`, référence des commandes `guides/commandes.md`.
- **Site** (GitHub Pages, dossier `docs/`) : `bash docs/maj-site.sh` après toute modification d'un guide (l'essai échoue sinon). Activation : *Settings → Pages*, branche `main`, dossier `/docs`.

### Contenu du dépôt

| Chemin | Contenu |
|---|---|
| `install.sh` | installation complète sur une Debian 13 fraîche |
| `preparer-image.sh` | nettoyage avant export de l'OVA (`--simulation` pour voir sans rien effacer) |
| `publier.sh` | publication d'une OVA : empreintes, signature, découpage, notes de version et fichiers du dépôt de distribution |
| `distribution/` | modèles des fichiers du dépôt de distribution : README (fr, en), CONTENU (catalogue des fonctions et outils) |
| `CHANGELOG.md` | journal des versions |
| `tests/essai.sh` · `tests/interface.py` · `.github/workflows/` | essai de bout en bout et essai de l'interface, relancés par GitHub à chaque envoi |
| `formation/` | exercices du mode formation (données fictives) |
| `config.json` | réglages par défaut (VPN obligatoire, capture WARC, modèle de transcription…) |
| `bin/enquete` · `lib/enquete/` | l'outil en ligne de commande : lanceur et ses 24 fichiers thématiques |
| `bin/kitsune-ui` · `ui/index.html` | l'interface graphique locale |
| `systeme/` | scripts du poste : assistant, mises à jour, VPN (`kitsune-vpn` : ajout au kill-switch), panique, capture, note rapide, fond d'écran, bureau, invite, complétion, tâche de veille (systemd) |
| `systeme/bureau/` | icônes du bureau · `systeme/menu/` : menu « Kitsune » et démarrage automatique |
| `reseau/` | kill-switch nftables (service systemd + exemple de configuration) ; `kitsune-netns` : VPN isolé par enquête |
| `firefox/` | durcissement du navigateur, lanceur de recherches, tableau de bord ; `capture/` : extension de capture automatique |
| `guides/` | guide utilisateur (HTML, en français et en anglais : `guide-utilisateur.en.html`), référence des commandes, méthodologie, OPSEC, fiches par type de cible, boîte à outils |
| `docs/` | site de présentation (GitHub Pages : Settings → Pages → branche `main`, dossier `/docs`) |
| `guides/modeles/` | checklists des modèles d'enquête (Trace Labs, entreprise, hameçonnage, image) |
| `branding/` | fond d'écran, logo, avatar de connexion |

### Personnaliser
- `branding/` : fond d'écran et icône (voir `branding/LISEZMOI.md`). Remplacez les fichiers en gardant leur nom, puis relancez `install.sh`. Ils vont dans les dossiers système et survivent donc à `preparer-image.sh`.
- `/opt/kitsune/firefox/recherches.json` : modèles du lanceur de recherches (`{q}` = valeur recherchée).
- `/opt/kitsune/firefox/ressources.json` : liens du tableau de bord.
- `/opt/kitsune/guides/modeles/*.md` : checklists des modèles d'enquête (ajoutez les vôtres sur le même format).
- `/opt/kitsune/firefox/user.js` : préférences Firefox communes.
- `/opt/kitsune/guides/*.md` : guides (ajoutez les vôtres).
- `~/.config/kitsune/config.json` : dossier des enquêtes, service de vérification d'IP, noms d'interfaces VPN, VPN obligatoire ou non, firejail.

## Ce que contient Kitsune

En bref : interface graphique locale, enquêtes cloisonnées (profil Firefox enfermé par enquête, persona, sortie VPN contrôlée, VPN isolé ou sortie Tor), capture automatique des pages et registre de preuves haché, horodaté et signé, recherche universelle et pistes détectées, liens entre sites (identifiants publicitaires, icône), authenticité des images, capture défilante et images clés des vidéos, hypothèses concurrentes et note de synthèse, rapports (français, anglais, caviardés), personas avec fiche imprimable, travail à plusieurs (transmission et fusion), audit de sa propre exposition, export Trace Labs, gestion et test des VPN, feuille de route par type de cible, alerte sur les sites qui préviennent la cible, session sans réseau, fiches entreprises, QR codes, géocodage, comparaison d'écriture, chemin entre deux pistes, archivage public, import SpiderFoot, Maltego et Hunchly, enquêtes chiffrées, bouton panique, formation, signalement de problèmes intégré, et une cinquantaine d'outils OSINT.
Le détail : [`distribution/CONTENU.md`](distribution/CONTENU.md) (c'est aussi le catalogue publié dans le dépôt de distribution).

## Limites à connaître
- **Déplier un lien** contacte le serveur de chaque étape (par le VPN) : un lien de suivi unique envoyé à vous seul peut prévenir son auteur. `--hors-ligne` se limite aux enveloppes connues sans aucune connexion.
- **Dater un identifiant** : fiable pour les formats « snowflake » (X depuis fin 2010, Discord, TikTok, Instagram, Mastodon récent, LinkedIn, Bluesky). Les très anciens identifiants de comptes X ne sont pas datables.
- **Rapport caviardé** : les masquages automatiques ne remplacent pas une relecture (un nom écrit autrement, une photo ou un nom de fichier peuvent encore identifier quelqu'un).
- **Authenticité d'une image** : sans `c2patool` (non packagé dans Debian ; à installer depuis les publications de contentauth/c2pa-rs si besoin), le manifeste C2PA est lu mais sa signature n'est pas vérifiée. L'ELA est un indice, jamais une preuve.
- **Sauvegarde automatique** : chiffrée pour la clé Kitsune du poste ; sans la clé de secours et son mot de passe, elle est irrécupérable ailleurs.
- **Contrôle d'empreinte** : il vérifie ce que voit JavaScript (fuseau, langue, WebRTC) ; pour le reste, faites un test complet (Cover Your Tracks, BrowserLeaks) avant la première enquête.
- **VPN isolé** : expérimental. Il demande firejail et une configuration WireGuard complète (avec une ligne `DNS`). Les outils lancés par `enquete scan` passent toujours par le VPN principal ; seul le navigateur de l'enquête utilise le tunnel isolé. La capture d'écran (Impr. écran) et la note rapide (Ctrl+Alt+N) visent l'enquête ouverte sans VPN isolé.
- **Interface en anglais** : bêta. Les messages renvoyés par les commandes et les guides restent en français.
- **IA locale** : sur processeur, un résumé prend une à quelques minutes ; donnez 8 Go de mémoire à la VM. Une IA peut se tromper : ses brouillons ne sont jamais des preuves.
- **Capture automatique** : elle enregistre la page telle qu'elle est affichée au chargement ; pour un fil qui se charge en défilant, utilisez la capture défilante (Alt+Maj+D, 40 écrans au plus ; les en-têtes fixes du site peuvent apparaître plusieurs fois dans l'image assemblée). L'extension est propre à Kitsune et non publiée sur le site de Mozilla : elle n'est installée que dans les profils d'enquête, où la vérification de signature des extensions est désactivée.
- **Empreinte « pays »** : le fuseau et la langue suivent la sortie VPN, mais la langue de l'interface de Firefox reste celle du système. Pour les sites les plus exigeants, le mode « uniforme » reste le plus discret.
- **Horodatage** et **veille** passent par Internet (via le VPN) ; la veille ne touche que les enquêtes déverrouillées. Les **traductions** automatiques sont à faire vérifier avant tout usage probant.
- **Non inclus** : ArchiveBox (installation lourde : le WARC intégré et la capture automatique couvrent l'archivage), Sherloq (application graphique à compiler soi-même), les outils de **reconnaissance faciale** (données biométriques, RGPD) et les **bases de données piratées**.
- **Dangerzone** s'installe depuis le dépôt officiel de Freedom of the Press. S'il n'est pas encore disponible pour votre version de Debian, le repli intégré ne traite que les PDF.
- **Mon exposition** : les outils interrogent les plateformes avec vos vrais identifiants, depuis la sortie VPN ; l'enquête d'audit ne doit jamais être reliée à une persona. Chiffrez-la (`enquete moi --chiffrer`).
- **Images clés** : la date tirée des métadonnées d'une vidéo peut être celle d'un réencodage ; elle n'est ajoutée à la chronologie que sur demande (`--chrono`).
- **Comparaison d'écriture** : un indice statistique, fiable seulement sur des textes longs (quelques milliers de caractères) ; un même sujet ou une même communauté rapprochent les scores.
- **Sites qui préviennent la cible** : la liste couvre les cas les plus courants, pas tous ; vérifiez toujours les réglages de confidentialité de la persona.
- **Archivage public** : la Wayback Machine refuse certaines pages (connexion requise, robots.txt) ; archive.today demande souvent un captcha.
- **Barème Trace Labs** : indicatif (juin 2026) ; il change d'un CTF à l'autre.
- **Signaler un problème** : le rapport retire adresses IP, dossier personnel, noms d'enquêtes et de personas, mais relisez toujours votre description avant de l'envoyer.
- **Transcription** : le modèle Whisper (~500 Mo pour « small ») se télécharge au premier usage. Il est réglable avec `modele_transcription` dans la configuration.
- **Enquêtes chiffrées** : un mot de passe oublié sans la clé de secours rend l'enquête irrécupérable. Pour que le bac à sable du navigateur accède à un coffre déverrouillé, `install.sh` active `user_allow_other` dans `/etc/fuse.conf`. gocryptfs applique alors les droits des fichiers : les autres comptes ne peuvent pas les lire, mais root le peut.
- **Bac à sable des outils** : si firejail refuse de démarrer dans un environnement particulier, l'outil est relancé sans bac à sable. Kitsune l'affiche, et l'inscrit dans la sortie du scan.
- L'outil prévient beaucoup d'erreurs, **pas toutes** : se connecter à un compte personnel reste possible.
- Les scans interrogent les plateformes depuis votre IP de sortie (VPN). `enquete capture` contacte directement le site visé.
- Dans une VM en NAT, l'adresse MAC visible sur le réseau local est celle de l'hôte.
- Le kill-switch exige les **IP** des serveurs VPN. L'assistant les résout pour vous à l'import WireGuard.
- Faites un test de fuite (ipleak.net, BrowserLeaks WebRTC) avant la première vraie enquête. Les liens sont dans le tableau de bord.
- Inscrivez chaque enquête dans un cadre légal (RGPD, vie privée). L'OSINT exploite des informations publiques, sans intrusion ni contact avec la cible.

## Licence

Kitsune est un **logiciel libre**, sous licence **GNU GPL version 3 ou ultérieure** ([LICENSE](LICENSE)) : vous pouvez l'utiliser, l'étudier, le modifier et le redistribuer, à condition que toute version diffusée reste sous GPL, avec son code source.
Le **nom « Kitsune » et le logo** restent réservés ([MARQUE.md](MARQUE.md)) : une version modifiée doit porter un autre nom et un autre logo, et ne peut pas se présenter comme officielle.
Les contributions (code, textes, traductions) sont acceptées sous la même licence. Les logiciels tiers installés par Kitsune gardent leur propre licence.

Kitsune est destiné à la recherche en sources ouvertes **légale et éthique** : l'utiliser pour harceler, traquer ou nuire à quelqu'un va contre tout ce pour quoi il a été conçu.
