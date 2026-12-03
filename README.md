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
- **Rapport HTML** imprimable en PDF : notes, graphe, pistes, chronologie, registre des preuves et attestation d'intégrité.

**Preuves**
- Chaque élément est horodaté en UTC, avec son empreinte SHA-256 et sa source.
- Le registre est chaîné : chaque ligne contient le hachage de la précédente. `enquete verifier` détecte toute retouche, d'un fichier comme du registre.
- Captures de pages : HTML, en-têtes, contexte, capture d'écran, archivage Wayback.
- Archive finale chiffrée (GPG AES-256).

**Bureau prêt à l'emploi**
- Raccourcis sur le bureau : Kitsune (interface), Nouvelle enquête, Ouvrir une enquête, Mes enquêtes, Diagnostic, Boîte à outils, Tor Browser, Coffre de mots de passe, Capture d'écran, Assistant de configuration, Mise à jour, Guide utilisateur, PANIQUE.

**Une cinquantaine d'outils**, présentés dans `enquete guide outils` (ou le raccourci « Boîte à outils ») :
- pseudos : Sherlock, Maigret, socialscan, social-analyzer ;
- e-mails : Holehe, h8mail, GHunt ;
- téléphones : PhoneInfoga, ignorant ;
- réseaux sociaux : Instaloader, Toutatis, gallery-dl, yt-dlp ;
- domaines : theHarvester, subfinder, Amass, dnstwist, dnsrecon, WhatWeb, recon-ng, SpiderFoot, Shodan, Censys ;
- archives : waybackpy, waymore, gau, waybackurls, HTTrack ;
- médias : ExifTool, Tesseract (OCR), poppler, MediaInfo, FFmpeg, mat2, Flameshot, GIMP, VLC ;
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
enquete scan pseudo jdupont75           # sherlock + maigret + socialscan, résultats rangés
enquete ajouter email j.dupont@exemple.fr --lien S001 -s "bio GitHub"
enquete scan email j.dupont@exemple.fr  # holehe + h8mail + socialscan
enquete chrono 2021-04-02 "Création du compte GitHub" -s https://github.com/jdupont75
enquete preuve ~/Enquetes/dupont-fraude/navigateur/Downloads/profil.html -s https://…
enquete pistes                          # ce qui reste à explorer
enquete fermer
enquete rapport --ouvrir                # rapport HTML → Imprimer → PDF
enquete archiver dupont-fraude --chiffrer
```

## Toutes les commandes

| Commande | Rôle |
|---|---|
| `nouvelle NOM` | créer une enquête (assistant interactif si options absentes) |
| `ouvrir NOM` | contrôles puis navigateur isolé (`--essai`, `--forcer`, `--sans-vpn`, `-y`) |
| `fermer` | clore la session, signaler les téléchargements non versés |
| `liste` · `statut` | vue d'ensemble · enquête active, VPN et IP |
| `ajouter TYPE VALEUR [--lien ID]` | ajouter une piste (pseudo, email, domaine, ip, url…) |
| `pistes [--tout]` · `marquer ID STATUT` | suivre les pistes (à explorer, en cours, exploré, écarté) |
| `scan TYPE VALEUR` | lancer les outils adaptés, ranger et hacher les résultats |
| `extraire [DOSSIER] [--ajouter]` | repérer les nouvelles pistes dans un scan ou une capture |
| `nouvelle NOM --chiffrer` | créer une enquête chiffrée (mot de passe demandé) |
| `deverrouiller NOM` · `verrouiller NOM\|--tout` | ouvrir / refermer le coffre d'une enquête chiffrée |
| `chiffrer NOM` | convertir une enquête en clair en enquête chiffrée |
| `outils` | santé des outils OSINT |
| `persona [liste\|ajouter\|voir\|modifier\|compte\|griller\|verifier]` | gérer les personas et leurs comptes |
| `persona init [--chiffrer]` · `deverrouiller` · `verrouiller` · `chiffrer` | répertoire des personas |
| `chrono [DATE "événement"]` | lister ou compléter la chronologie |
| `graphe` · `rapport [--avec-opsec] [--ouvrir]` | graphe des liens · rapport HTML |
| `note "texte"` | ligne de journal horodatée |
| `preuve FICHIER… -s URL` · `capture URL [--ecran] [--archiver]` | verser aux preuves · capturer une page |
| `verifier` | contrôle d'intégrité des preuves |
| `guide [sujet]` · `checklist` | guides de méthode · checklist OPSEC interactive |
| `diagnostic` | contrôle d'anonymat du poste |
| `demo` | enquête d'exemple complète |
| `aide` | ouvrir le guide utilisateur |
| `archiver NOM [--chiffrer] [--supprimer]` | archive tar.gz (+ GPG) |
| `dossier` · `notes` | chemin du dossier · ouvrir les notes |

Autres commandes du poste : `kitsune-ui` (interface), `kitsune-panique` (Ctrl+Alt+P), `kitsune-capture` (capture vers les preuves), `kitsune-assistant` (assistant), `sudo kitsune-maj` (mises à jour), `sudo kitsune-killswitch on|off|status`.

## Structure d'une enquête

```
~/Enquetes/dupont-fraude/
├── enquete.json        fiche (type, persona, pays, VPN, couleur, statut)
├── journal.md          toutes les actions, horodatées UTC
├── selecteurs.csv      pistes et liens entre elles
├── chronologie.csv     événements datés
├── notes/notes.md      cadre, hypothèses, faits confirmés
├── identite/persona.md fiche de l'identité fictive
├── preuves/            éléments versés + registre.csv (SHA-256 chaîné)
├── captures/           captures de pages
├── exports/            scans/, graphe, rapports
└── navigateur/         « $HOME » du navigateur isolé (profil + Downloads)
```

## Personnaliser
- `branding/` : fond d'écran et icône (voir `branding/LISEZMOI.md`). Remplacez les fichiers en gardant leur nom, puis relancez `install.sh`. Ils vont dans les dossiers système et survivent donc à `preparer-image.sh`.
- `/opt/kitsune/firefox/recherches.json` : modèles du lanceur de recherches (`{q}` = valeur recherchée).
- `/opt/kitsune/firefox/ressources.json` : liens du tableau de bord.
- `/opt/kitsune/firefox/user.js` : préférences Firefox communes.
- `/opt/kitsune/guides/*.md` : guides (ajoutez les vôtres).
- `~/.config/kitsune/config.json` : dossier des enquêtes, service de vérification d'IP, noms d'interfaces VPN, VPN obligatoire ou non, firejail.

## Limites à connaître
- **Enquêtes chiffrées** : un mot de passe oublié sans la clé de secours rend l'enquête irrécupérable. Pour que le bac à sable du navigateur accède à un coffre déverrouillé, `install.sh` active `user_allow_other` dans `/etc/fuse.conf`. gocryptfs applique alors les droits des fichiers : les autres comptes ne peuvent pas les lire, mais root le peut.
- **Bac à sable des outils** : si firejail refuse de démarrer dans un environnement particulier, l'outil est relancé sans bac à sable. Kitsune l'affiche, et l'inscrit dans la sortie du scan.
- L'outil prévient beaucoup d'erreurs, **pas toutes** : se connecter à un compte personnel reste possible.
- Les scans interrogent les plateformes depuis votre IP de sortie (VPN). `enquete capture` contacte directement le site visé.
- Dans une VM en NAT, l'adresse MAC visible sur le réseau local est celle de l'hôte.
- Le kill-switch exige les **IP** des serveurs VPN. L'assistant les résout pour vous à l'import WireGuard.
- Faites un test de fuite (ipleak.net, BrowserLeaks WebRTC) avant la première vraie enquête. Les liens sont dans le tableau de bord.
- Inscrivez chaque enquête dans un cadre légal (RGPD, vie privée). L'OSINT exploite des informations publiques, sans intrusion ni contact avec la cible.
