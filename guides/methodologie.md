# Méthodologie générale d'une enquête OSINT

## 1. Cadrer (avant toute recherche)
- [ ] La question à laquelle l'enquête doit répondre est écrite en une phrase dans notes/notes.md
- [ ] Le cadre est légitime : demandeur identifié, finalité claire, droit applicable vérifié (RGPD, vie privée, droit du travail…)
- [ ] Le périmètre est fixé : ce qu'on cherche, et surtout ce qu'on NE cherche PAS
- [ ] Le niveau de discrétion est choisi : passif strict (on ne touche pas aux serveurs de la cible) ou semi-passif

## 2. Préparer l'environnement
0. Cas courant ? Partez d'un modèle : `enquete nouvelle NOM --modele tracelabs|entreprise|hameconnage|image`.
1. `enquete nouvelle NOM --chiffrer` : une enquête = un dossier chiffré, un profil navigateur, une persona, une sortie VPN.
2. Persona : créée et « vieillie » AVANT l'enquête dans le répertoire (`enquete persona ajouter`, comptes avec `enquete persona compte`),
   jamais reliée à votre identité réelle ni à une autre enquête. Choisissez-la à la création de l'enquête.
3. `enquete checklist` au moins une fois par enquête.
4. `enquete ouvrir NOM` à chaque session : contrôles VPN/pays, puis navigateur isolé.

## 3. Collecter
1. Partir des éléments connus (sélecteurs : nom, pseudo, e-mail, téléphone, domaine, image).
2. Pour chaque sélecteur, suivre le guide dédié : `enquete guide pseudo`, `enquete guide email`…
3. Chaque nouveau sélecteur trouvé = une nouvelle piste à noter dans « Pistes à explorer ».
4. Capturer AU MOMENT où on le voit : un contenu peut disparaître dans l'heure.
   - Écran : touche Impr. écran, puis sélectionner et valider avec Entrée → versé directement aux preuves
   - Page web : extension SingleFile, puis `enquete preuve fichier.html --source URL`
   - Ou bien : `enquete capture URL --ecran`
   - Après un scan ou une capture : `enquete extraire` (ou « Pistes détectées » dans l'interface) propose les nouvelles pistes trouvées
   - Filet de sécurité : la **capture automatique** (badge REC) enregistre chaque page visitée ; Alt+Maj+K après un défilement
   - Contenu en langue étrangère : `enquete traduire FICHIER` (local, à faire vérifier)
5. Une ligne de journal pour chaque étape significative : `enquete note "…"` (ou Ctrl+Alt+N)
6. `enquete croiser` : la cible apparaît-elle déjà dans une autre enquête ? `enquete chercher TEXTE --toutes` pour retrouver une mention.
7. Une piste qui peut évoluer (profil, site, sous-domaines) : `enquete surveiller ajouter S00X` ; Kitsune signalera les changements.
8. Une nouvelle valeur à explorer : `enquete analyser VALEUR` (ou la recherche universelle de l'accueil) l'ajoute et lance tous les outils adaptés.
9. Ce qui reste à faire : `enquete tache ajouter "…" --pour AAAA-MM-JJ` ; dans les notes, citez `S002` ou `P12` pour relier une idée à sa piste ou à sa preuve.
10. Pivots supplémentaires : `enquete variantes` (pseudos proches), `enquete similaires --toutes` (une même photo ailleurs), `enquete profil-horaire` (rythme de la cible, à prendre comme un indice).
11. Dater et remonter le temps : `enquete dater LIEN` (date cachée dans les identifiants X, Discord, TikTok, Instagram…), `enquete historique URL` (versions archivées, comparaison de deux dates).
12. Relier des comptes : `enquete avatars` (même photo de profil) ; un lien suspect : `enquete deplier LIEN` avant de l'ouvrir.
13. Relier des sites : `enquete traceurs --toutes` (même identifiant Analytics ou AdSense), `enquete favicon DOMAINE` (même icône sur d'autres serveurs) ; des documents : `enquete auteurs`.
14. Vérifier une image avant de s'appuyer dessus : `enquete authenticite IMAGE` (provenance, IA, retouche), `enquete meteo` et `enquete soleil` pour la date et le lieu.
15. Une organisation ciblée par de l'hameçonnage : `enquete sosies DOMAINE --surveiller` signale chaque nouveau domaine qui l'imite.

## 4. Vérifier
- Toute information doit être recoupée par au moins deux sources indépendantes avant d'être « confirmée »
- Noter la fiabilité de la source ET de l'information (grille A-F / 1-6) : `enquete coter S002 B2`, ou la colonne « Cotation » de l'interface ; elle figure dans le rapport
- Chercher activement ce qui CONTREDIT votre hypothèse (biais de confirmation) : `enquete hypotheses` (méthode ACH) confronte chaque élément à chaque hypothèse ; retenez la moins contredite, pas la plus soutenue
- Attention aux homonymes : un même pseudo n'implique pas la même personne

## 5. Documenter et restituer
- Séparer clairement faits confirmés, hypothèses et pistes abandonnées
- Chaque fait du rapport renvoie à une preuve du registre (nom de fichier + SHA-256)
- Les « Fiches cibles » du rapport regroupent tout ce qui se rattache à chaque point de départ : relisez-les, elles révèlent les rattachements fragiles
- `enquete controle` (ou le panneau Contrôle qualité de l'onglet Rapports) : corrigez ce qui est signalé
- `enquete verifier` avant de livrer : le registre doit être intègre
- `enquete rapport --pdf --signer --horodater` : rapport signé (clé publique jointe) et date certifiée par une autorité indépendante
- Partage avec d'autres équipes ou outils : `enquete exporter graphml|maltego|misp`
- `enquete archiver NOM --chiffrer` en fin d'enquête, et une sauvegarde chiffrée régulière (`enquete sauvegarder`)
- Passage de relais à un collègue : `enquete transmettre --pour SA-CLE.asc` (chiffré, signé, registre vérifié à l'arrivée)
- Brouillon de synthèse : `enquete resumer` (IA locale, option) ; chaque affirmation se vérifie dans les sources
- Note de synthèse pour le décideur : `enquete synthese` — conclusion, niveau de confiance sur l'échelle de probabilité (quasi certain 95–99 %, très probable 80–95 %, probable 55–80 %, à peu près égal 45–55 %, improbable 20–45 %, très improbable 5–20 %, quasiment exclu 1–5 %), trois éléments clés
- Destinataires étrangers : `enquete rapport --langue en` ; diffusion large : `--caviarder` ; usage judiciaire, journalistique ou entreprise : `--gabarit`
- Briefing rapide sur une cible : `enquete portrait S001` (une page)

## Pièges classiques
- Ouvrir un compte personnel « juste deux minutes » dans le navigateur d'enquête
- Réutiliser une persona d'une enquête à l'autre (elle relie vos enquêtes entre elles)
- Liker, s'abonner ou voir une story : la cible le voit
- LinkedIn affiche qui a consulté un profil si vous êtes connecté
- Cliquer sur un lien raccourci ou traqué envoyé par la cible
- Ouvrir un document de la cible hors bac à sable (balises de pistage, macros)
