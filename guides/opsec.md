# Principes OPSEC du poste

## Les couches de cloisonnement
1. VM : une VM d'enquête, jamais votre machine personnelle. Snapshot propre restauré régulièrement.
2. Réseau : VPN obligatoire, kill-switch nftables, IPv6 coupé, DNS via le tunnel. Une sortie (pays/interface) par persona.
3. Navigateur : un profil Firefox par enquête, enfermé par firejail dans le dossier de l'enquête.
4. Identité : une persona par enquête, avec son e-mail, son téléphone, ses comptes.
5. Données : un dossier par enquête, chiffré (coffre gocryptfs, verrouillé à chaque fermeture), registre de preuves chaîné, archive chiffrée à la fin.
6. Outils : les outils de scan tournent dans un bac à sable firejail, sans accès à vos autres enquêtes.

## Documents et navigation hors enquête
- Jamais d'ouverture d'un document de la cible : `enquete securiser` d'abord.
- Vérification rapide sans enquête : `enquete jetable` (jamais votre navigateur personnel).

## VPN isolé (expérimental)
- Une enquête peut avoir son propre tunnel WireGuard dans un espace réseau séparé : son navigateur n'a aucune autre sortie, même si le VPN principal tombe.
- Utile pour mener deux enquêtes en parallèle avec deux sorties différentes. Les outils en ligne de commande passent toujours par le VPN principal.

## Sauvegardes et transmissions
- Une sauvegarde non chiffrée sur une clé USB annule tout le reste : `enquete sauvegarder` chiffre toujours (AES-256), et les coffres restent chiffrés.
- Ne transmettez jamais une enquête par un service en ligne non chiffré : `enquete transmettre --pour CLE.asc` produit un paquet que seul votre collègue peut ouvrir.
- Vérifiez l'empreinte de la clé d'un collègue par un autre canal (téléphone, en personne) avant de lui faire confiance.

## Ce que Kitsune envoie en ligne (et ce qu'il n'envoie pas)
- Horodatage certifié : uniquement l'empreinte SHA-256 du registre, à l'autorité d'horodatage (via le VPN).
- Veille : les mêmes requêtes que vos scans, à intervalle régulier, seulement si le VPN est actif. Un intervalle très court finit par se remarquer.
- Historique (Wayback Machine) : l'adresse étudiée est envoyée à Internet Archive (via le VPN). Photos de profil : téléchargées depuis le site de la plateforme (via le VPN).
- Domaines sosies (`enquete sosies`) : des milliers de requêtes DNS vers des noms proches de celui étudié (via le VPN) ; le domaine visé ne voit rien, mais un serveur DNS peut voir la rafale.
- Icône d'un site (`enquete favicon`) : le site cible est contacté (via le VPN), comme une visite. Météo historique : les coordonnées et la date sont envoyées à Open-Meteo (via le VPN).
- Déplier un lien : chaque étape de redirection est contactée (via le VPN). **Un lien de suivi envoyé à vous seul prévient son auteur** dès la première étape : dans le doute, `enquete deplier --hors-ligne`, qui n'utilise aucune connexion.
- Traduction, transcription, résumés par IA, calcul du soleil, datation des identifiants, hypothèses, caviardage, identifiants publicitaires, auteurs des documents, analyse de numéro, authenticité des images, analyse d'e-mails et d'images, recherche, croisement : rien, tout est local.
- Signaler un problème : rien n'est envoyé automatiquement. Kitsune prépare le texte (sans IP, dossier personnel, nom d'enquête ni de persona) ; c'est vous qui ouvrez le ticket GitHub ou l'envoyez.
- Mon exposition (`enquete moi`) : vos **vrais** identifiants sont envoyés aux plateformes par les outils (via le VPN). Jamais depuis une persona ; enquête d'audit chiffrée de préférence.
- Nouvelle version : le numéro de version et le journal des versions sont lus sur GitHub (via le VPN), toutes les 6 heures au plus.
- Capture défilante, images clés, fusion, export Trace Labs, fiche persona : rien ne quitte la machine.
- Fiche entreprise : la requête (SIREN ou nom) part vers l'API publique de l'État (recherche-entreprises.api.gouv.fr), via le VPN.
- Géocodage : l'adresse ou les coordonnées partent vers OpenStreetMap (Nominatim), via le VPN.
- Archivage public : la Wayback Machine reçoit l'adresse de la page et en garde une copie **publique** ; la cible peut le remarquer.
- Comparaison d'écriture, chemin entre pistes, QR codes, feuille de route, imports : rien ne quitte la machine.

## Sites qui préviennent la cible
- Certains sites signalent votre visite ou votre lecture à la personne observée : LinkedIn (« qui a consulté votre profil »), stories Instagram, Facebook et Snapchat, vues de profil TikTok (si activées), Telegram et WhatsApp (lu, en ligne), sites de rencontre. Le navigateur de l'enquête affiche un bandeau rouge sur ces sites.
- Avant d'y aller avec une persona connectée : mode de navigation privé du site (LinkedIn), historique des vues désactivé (TikTok), et jamais de story ouverte.
- L'interface Kitsune n'ouvre jamais elle-même les sites des cibles ni les moteurs : liens Overpass et recherche inversée sont à ouvrir dans le navigateur de l'enquête.
- Clés API : transmises aux seuls outils lancés par Kitsune, jamais écrites dans les preuves.

## Partager et effacer
- Rapport destiné à une diffusion large : `enquete rapport --caviarder --garder S001` masque les données des tiers ; relisez toujours la version caviardée.
- La note de synthèse ne contient ni persona ni conditions de collecte : c'est le document à faire circuler.
- Durée de conservation : `enquete conservation` liste les enquêtes inactives depuis 12 mois ; supprimez-les (`enquete purger`, inscrit au registre des suppressions) ou motivez leur conservation.

## Sauvegarde automatique
- Chiffrée pour votre clé Kitsune : qui récupère le support ne lit rien sans la clé de secours ET son mot de passe. Ne rangez jamais ce mot de passe sur le même support.

## En cas d'urgence
- Ctrl+Alt+P (ou l'icône PANIQUE) : navigateurs fermés, enquêtes verrouillées, presse-papiers vidé, écran verrouillé.

## Personas
- Une persona = une enquête. `enquete persona verifier` doit être sans alerte avant chaque session.
- E-mail, téléphone et photo propres à chaque persona. Photo générée, puis vérifiée par recherche inversée.
- Pays de la persona = sortie VPN de l'enquête. Horaires d'activité cohérents avec son fuseau.
- Comptes « réchauffés » régulièrement par une activité banale, jamais liée à la cible.
- Au moindre doute (blocage, vérification demandée, interaction accidentelle) : `enquete persona griller`.

## Chiffrement du disque
- Les enquêtes chiffrées sont protégées, mais le reste du disque (historiques système, caches, configuration) l'est seulement si le disque est chiffré (LUKS, à l'installation de Debian).
- Image reçue avec un disque chiffré : changez la phrase de passe (l'assistant le propose : `sudo cryptsetup luksChangeKey PARTITION`).

## Ce que la VM ne protège PAS
- Vos erreurs : se connecter à un compte personnel, réutiliser un pseudo, un style d'écriture reconnaissable
- Les horaires d'activité de la persona (toujours aux heures de bureau françaises = indice)
- L'empreinte du navigateur si vous désactivez la protection (mode « persona »)
- Les clés API : un compte de service (Shodan, Hunter…) créé avec votre vraie identité vous relie à toutes vos recherches. Créez-le avec une persona, rangez la clé dans `enquete cles`
- Un VPN compromis, ou un compte VPN payé avec votre carte bancaire nominative
- La corrélation : mêmes requêtes inhabituelles, même jour, même ordre, sur plusieurs plateformes

## Empreinte : pays, uniforme ou persona ?
- pays (défaut) : le fuseau horaire et la langue suivent le pays de sortie du VPN. Une IP allemande avec une horloge et une langue françaises est un indice qui vous distingue ; ici tout est cohérent. La protection anti-empreinte de Firefox reste active pour tout le reste (écran, polices, canvas…).
- uniforme : resistFingerprinting complet, fuseau UTC, langue en-US. Vous ressemblez à tous les utilisateurs de ce mode (et de Tor Browser). Le plus discret techniquement, mais l'incohérence avec le pays de l'IP est visible.
- Quel que soit le mode, le **contrôle d'empreinte** du tableau de bord vérifie à chaque ouverture que le fuseau, la langue et WebRTC vus par les sites sont ceux attendus. Rouge = on ne travaille pas.
- persona : langue et fuseau de la persona. Plus crédible pour un compte qui doit « vivre » (réseaux sociaux), mais plus identifiable. À combiner avec une sortie VPN dans le pays de la persona.

## Vérifier son VPN
- `enquete vpn test` (bouton « Tester les fuites » de la carte VPN) : tunnel actif, route par défaut dans le tunnel, serveurs DNS joints par le tunnel, IPv6 coupé, kill-switch, WebRTC désactivé, pays de sortie. Une seule « FUITE » suffit : corrigez avant d'enquêter.
- Un fichier WireGuard sans ligne `DNS` laisse les requêtes DNS sortir par le réseau local : ajoutez-la (votre fournisseur indique l'adresse) et réimportez.
- Le fichier `.conf` contient votre clé privée : supprimez-le après import (`--supprimer-source`, fait automatiquement depuis l'interface).

## Tor ou VPN ?
- VPN : rapide, accepté par la plupart des sites, mais le fournisseur voit tout.
- Tor Browser : beaucoup plus anonyme, mais bloqué ou soumis à des captchas sur de nombreux sites. Ne jamais se connecter à un compte de persona via Tor puis via VPN (vous reliez les deux).
- **Sortie Tor d'une enquête** (`enquete modifier --sortie tor`) : le navigateur de l'enquête passe par Tor, lui-même derrière le VPN (le fournisseur d'accès ne voit pas Tor, le site ne voit pas le VPN). Kitsune vérifie la sortie auprès de check.torproject.org, impose l'empreinte uniforme (comme tous les utilisateurs de Tor) et désactive WebRTC. Tor n'est démarré que pendant ces sessions. Le navigateur Firefox d'enquête n'est pas Tor Browser : il est moins uniforme que lui ; pour les sites .onion les plus sensibles, préférez Tor Browser dans le navigateur jetable.
- Une enquête choisit **une** sortie et s'y tient : une persona vue tantôt par Tor, tantôt par le VPN est reliée par ces deux chemins.

## Se protéger soi-même
- **Mode flou** (`enquete modifier --flou oui`) pour les enquêtes sur des contenus violents : images floutées, révélées une à une au survol ou toutes par Alt+Maj+F.
- **Rappel de pause** (90 min par défaut, `enquete pause`) : la fatigue fait commettre les erreurs (mauvais onglet, mauvaise persona, clic sur « suivre »).
- L'exposition répétée à des contenus choquants a des effets réels : parlez-en, fixez-vous des limites, alternez avec des tâches moins exposantes.
