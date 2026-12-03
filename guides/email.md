# Guide : adresse e-mail

## Avant de commencer
- [ ] L'adresse exacte est notée ; le domaine est identifié (webmail grand public ou domaine d'entreprise)

## Étapes
1. Recherche de l'adresse entre guillemets dans les moteurs, sur GitHub et Pastebin-like.
2. Comptes associés :
   - `holehe adresse@exemple.com` (inscriptions sur des services)
   - `blackbird --email adresse@exemple.com`
   - Epieos (lien dans le tableau de bord)
   - ou tout d'un coup : `enquete scan email adresse@exemple.com`
   - Compte Google : `ghunt email adresse@gmail.com` (nécessite `ghunt login` avec un compte de la PERSONA)
3. Fuites de données : Have I Been Pwned, `h8mail -t adresse@exemple.com`.
4. La partie avant @ est souvent un pseudo → `enquete guide pseudo`.
5. Domaine d'entreprise → format des adresses, autres employés → `enquete guide domaine`.

## Un e-mail REÇU de la cible (hameçonnage, menace…)
- Enregistrez-le au format .eml (« Afficher la source » / « Enregistrer sous »), puis `enquete scan eml message.eml`.
- Vous obtenez : serveurs traversés et leurs IP, SPF/DKIM/DMARC, liens, texte du message ; les pistes (domaines, IP, adresses crypto) sont repérées.
- Les pièces jointes sont mises en quarantaine : `enquete securiser` avant toute lecture.
- Un en-tête « From » se falsifie très facilement : seul le premier serveur externe dans la chaîne « Received » est fiable.

## Pièges
- Ne JAMAIS envoyer de mail à la cible ni utiliser « mot de passe oublié » à la main : un mail de réinitialisation peut lui être envoyé
- Les résultats de holehe sont des indices, pas des preuves : vérifier ce qui est vérifiable
- Contenus de fuites : ne pas télécharger de bases de données volées ; noter seulement l'existence de la fuite

## À consigner
- Services où l'adresse est inscrite, fuites connues (nom, date), pseudos dérivés
