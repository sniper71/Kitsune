# Guide : pseudonyme / nom d'utilisateur

## Avant de commencer
- [ ] Le pseudo exact est noté (casse, chiffres, tirets, underscores)
- [ ] Les variantes probables sont listées (pseudo1, pseudo_1, pseudo.officiel…)

## Étapes
1. Énumération automatique sur des centaines de sites :
   - `sherlock pseudo`
   - `maigret pseudo --html` (rapport dans le dossier courant : déplacez-le dans exports/)
   - `socialscan pseudo`
   - `blackbird --username pseudo`
   - ou tout d'un coup : `enquete scan pseudo pseudo`
   - WhatsMyName (lien dans le tableau de bord)
2. Vérification MANUELLE de chaque résultat : beaucoup de faux positifs.
3. Pour chaque compte réel : date de création, photo, bio, liens sortants, localisation déclarée, langue, horaires de publication.
4. Comparer les photos de profil (recherche inversée) et le style d'écriture entre comptes.
5. Bluesky, Mastodon (le même pseudo sur plusieurs instances : `pseudo@instance`), Telegram : via le lanceur de recherches.
6. Recherche du pseudo entre guillemets dans les moteurs, forums, dépôts de code (GitHub : commits avec e-mail).
7. Wayback Machine sur les profils : anciennes bios, anciens liens.

## Avant d'aller plus loin
- `enquete croiser` : ce pseudo apparaît-il dans une autre enquête ?
- Profil susceptible d'évoluer : `enquete surveiller ajouter S00X` (alerte si la bio, les liens ou les comptes changent)

## Pièges
- Un pseudo courant (ex. « alex92 ») ne relie rien à lui seul
- Les outils automatiques interrogent les sites depuis votre IP : faites-le via le VPN de l'enquête
- Ne pas s'abonner, ne pas liker, ne pas ouvrir de story

## À consigner
- Tableau : plateforme / URL / existe ? / éléments qui relient à la cible / preuve
