# Boîte à outils Kitsune

> Légende : (P) passif, ne contacte pas la cible · (S) semi-passif, la cible peut voir votre IP de sortie · (C) clé API ou compte requis.
> Lancez toujours ces outils depuis une enquête ouverte, VPN actif. Rangez leurs sorties : `enquete preuve FICHIER`.
> `enquete scan TYPE VALEUR` lance déjà les principaux outils, dans un bac à sable, et range les résultats pour vous.
> `enquete outils` (ou le panneau « Santé des outils » de l'interface) vérifie que chaque outil fonctionne encore.

## Pseudonymes
- `sherlock pseudo` : présence du pseudo sur 400+ sites (S)
- `maigret pseudo --html` : idem, plus de sites et un rapport HTML (S)
- `socialscan pseudo` : disponibilité sur les grandes plateformes (S)
- `social-analyzer --username pseudo` : analyse multi-sites avec score de confiance (S)
- `blackbird --username pseudo` / `blackbird --email adresse` : recherche de comptes sur de nombreux sites (S)

## E-mails
- `holehe adresse@exemple.fr` : services où l'adresse est inscrite (S)
- `h8mail -t adresse@exemple.fr` : présence dans des fuites connues (P)
- `ghunt email adresse@gmail.com` : compte Google public, après `ghunt login` avec la persona (C)

## Téléphones
- `phoneinfoga scan -n "+33612345678"` : pays, opérateur d'origine, pistes de recherche (P)
- `ignorant 33 612345678` : comptes liés au numéro sur quelques services (S)

## Réseaux sociaux et médias
- `instaloader profil` : profil Instagram public, publications et métadonnées (S)
- `toutatis -u profil -s SESSIONID` : infos Instagram avancées, session de la persona (C)
- `gallery-dl URL` : télécharge les médias de très nombreux sites (S)
- `yt-dlp URL` : télécharge une vidéo et ses métadonnées (S)

## Domaines et infrastructure
- `whois domaine.fr`, `dig domaine.fr ANY` : enregistrement et DNS (P)
- `theHarvester -d domaine.fr -b crtsh,duckduckgo` : sous-domaines, e-mails, hôtes (P)
- `subfinder -d domaine.fr` : sous-domaines par sources passives (P)
- `amass enum -passive -d domaine.fr` : cartographie passive des sous-domaines (P)
- `dnstwist --registered domaine.fr` : domaines sosies enregistrés (typosquatting, hameçonnage) (P)
- `dnsrecon -d domaine.fr` : énumération DNS (S)
- `whatweb https://domaine.fr` : technologies du site (S)
- `recon-ng` : framework modulaire de reconnaissance (P/S selon modules)
- `spiderfoot -l 127.0.0.1:5001` : interface web d'automatisation (choisir les modules passifs) (P/S)
- `shodan host IP`, `censys search …` : services exposés (C)

## Infrastructure (semi-passif : ces outils contactent les serveurs de la cible)
- `subfinder -d domaine.fr -silent | dnsx -silent -a -resp` : sous-domaines qui existent vraiment, avec leurs adresses (P puis S)
- `httpx -l sous-domaines.txt -title -status-code -tech-detect` : quels sites répondent, titre, technologies (S)

## Organisations
- `crosslinked -f '{first}.{last}@domaine.fr' "Nom de l'entreprise"` : employés repérés via les moteurs de recherche (P)
- `metagoofil -d domaine.fr -t pdf,docx -o exports/docs` : documents publics du domaine et leurs métadonnées (auteurs, logiciels) (S)

## Cryptomonnaies et e-mails
- `enquete scan crypto ADRESSE` : solde et transactions (Blockchair) (P)
- `enquete scan eml message.eml` : en-têtes, parcours, SPF/DKIM/DMARC, liens ; pièces jointes en quarantaine (local)

## Archives du web
- `waybackpy --url "https://site" --known_urls` : URL archivées (P)
- `waymore -i domaine.fr -mode U` : URL et réponses archivées, plusieurs sources (P)
- `gau domaine.fr`, `echo domaine.fr | waybackurls` : URL connues (P, avec --avec-go)
- `httrack https://site -O exports/miroir` : copie locale d'un site (S, discrétion faible)

## Images, documents, vidéos
- `exiftool fichier` : métadonnées (appareil, date, GPS) (P)
- `tesseract image.png stdout -l fra+eng` : extraire le texte d'une image (OCR) (P)
- `pdfinfo doc.pdf`, `pdftotext doc.pdf` : métadonnées et texte d'un PDF (P)
- `mediainfo video.mp4` : métadonnées d'une vidéo (P)
- `ffmpeg -i video.mp4 -vf fps=1 img_%04d.png` : extraire une image par seconde (P)
- `mat2 fichier` : nettoyer VOS fichiers avant de les partager (P)
- `enquete scan media video.mp4` : métadonnées + transcription locale Whisper (local)
- `enquete securiser document.pdf` : version sûre d'un document de la cible (Dangerzone), à lire à la place de l'original
- Sherloq (analyse de retouche d'images) : non inclus, à compiler soi-même (github.com/GuidoBartoli/sherloq)
- Touche Impr. écran (ou raccourci « Capture d'écran ») : capture annotée, versée directement aux preuves de l'enquête ouverte
- `enquete extraire` : repère e-mails, pseudos, téléphones, sous-domaines et URL dans le dernier scan, pour les ajouter aux pistes
- GIMP, VLC : examen visuel des images et des vidéos

## Fonctions intégrées à Kitsune
- `enquete analyser VALEUR` : recherche universelle, reconnaît le type et lance les outils adaptés (P)
- `enquete chercher TEXTE [--toutes]` : recherche plein texte dans les enquêtes (local)
- `enquete variantes` : variantes des pseudos suivis dans les fichiers de l'enquête (local)
- `enquete similaires [--toutes]` : photos semblables par empreinte perceptuelle (local)
- `enquete profil-horaire` : heures et jours d'activité d'après la chronologie (local)
- `enquete tache` : tâches à faire avec échéance (local)
- `enquete dater LIEN` : date de création cachée dans un identifiant (local)
- `enquete historique URL|DOMAINE` : versions archivées par la Wayback Machine (P)
- `enquete avatars` : photos de profil des pages capturées et comptes qui partagent la même (P)
- `enquete deplier LIEN` : redirections d'un lien sans l'ouvrir (P ; `--hors-ligne` : local)
- `enquete hypotheses` · `enquete synthese` : analyse des hypothèses concurrentes, note de synthèse (local)
- `enquete traceurs` : identifiants publicitaires partagés entre sites (local)
- `enquete favicon DOMAINE` : empreinte de l'icône pour Shodan, Censys, FOFA (P ; local pour un fichier)
- `enquete auteurs` : métadonnées de tous les documents (local)
- `enquete numero NUMERO` : analyse hors ligne d'un numéro, libphonenumber (local)
- `enquete authenticite IMAGE` : Content Credentials (C2PA), marques d'IA, analyse ELA (local) ; `c2patool` (option) vérifie les signatures C2PA
- `enquete meteo LAT LON DATE` : météo historique, Open-Meteo (P)
- `enquete ocr` : texte des images, Tesseract (local)
- `enquete sosies DOMAINE` : domaines sosies enregistrés, dnstwist (P)
- `enquete portrait` : portrait d'une page d'une cible (local)
- `enquete autotest` · `enquete erreurs` : contrôle du poste, journal des erreurs (local ; l'autotest interroge le service de vérification d'IP si le VPN est actif)
- `enquete croiser [--toutes]` : pistes communes entre enquêtes (local)
- `enquete traduire FICHIER` : traduction hors ligne, Argos Translate (local ; modèle téléchargé au premier usage)
- `enquete surveiller ajouter S001` : veille sur une piste (P)
- `enquete exporter graphml|maltego|misp` : vers Gephi/yEd, Maltego, MISP (local)
- `enquete horodater` : horodatage certifié RFC 3161 (seule l'empreinte part en ligne)
- `enquete soleil LAT LON DATE` : position du soleil et des ombres (local)
- `enquete overpass [MODELE]` : requêtes Overpass Turbo prêtes à l'emploi
- `enquete recherche-image FICHIER` : recherche inversée préparée dans le navigateur de l'enquête
- `enquete resumer [FICHIER]` : résumé / brouillon de synthèse par IA locale (Ollama, option `--avec-ia`) (local)
- `enquete sauvegarder` · `transmettre` · `recevoir` : sauvegarde chiffrée, échange chiffré et signé entre analystes (local)
- `enquete cles` : coffre des clés API (Shodan, Hunter, Censys, Numverify…), transmises automatiquement à subfinder, h8mail et aux outils lancés par Kitsune

## Analyse
- Gephi (menu Kitsune) : graphe des pistes exporté par `enquete exporter graphml`, mise en page, communautés, centralité (local)
- OpenRefine (menu Kitsune, `openrefine`) : nettoyer, dédoublonner, croiser de gros tableaux ; serveur local 127.0.0.1:3333 (local)
- QGIS (option `--avec-qgis`) : cartographie avancée, couches, mesures (local, fonds de carte en ligne)
- `mosint adresse@exemple.fr` (option `--avec-go`) : OSINT d'e-mail tout-en-un ; exige `~/.mosint.yaml` (modèle : example-config.yaml du projet) (P)

## Données et recherche
- `rg "motif" dossier/` : recherche ultra-rapide dans de gros volumes de texte
- `fdfind nom` : trouver des fichiers
- `csvlook`, `csvgrep`, `csvstat` (csvkit) : explorer des CSV
- `jq` : explorer du JSON
- `nth --text HASH` (name-that-hash) : identifier un type de hachage
- `hashdeep -r dossier` : empreintes de tout un dossier
- DB Browser for SQLite : ouvrir les bases SQLite (applications, exports)

## Anonymat en ligne de commande
- `torsocks commande` : faire passer UN outil par Tor (Tor Browser lancé, ou paquet tor)
- `proxychains4 commande` : faire passer un outil par une chaîne de proxys (/etc/proxychains4.conf)

## Non inclus, à installer vous-même si besoin
- Maltego CE (graphes de liens) : gratuit, mais avec un compte, et sa licence interdit de le redistribuer dans l'image. `enquete exporter maltego` prépare une table à importer (Import → Import a 3rd Party Table)
- yEd (visualisation de graphes) : ouvre aussi le fichier de `enquete exporter graphml`
- Obsidian : propriétaire. CherryTree est fourni pour les notes
