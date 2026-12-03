# Guide : entreprise ou organisation

## Avant de commencer
- [ ] Dénomination exacte, SIREN si connu, pays

## Étapes
1. Identité légale : Annuaire des entreprises (data.gouv), Pappers, Infogreffe : SIREN, dirigeants, adresse, capital, bénéficiaires effectifs, comptes déposés.
2. Historique : BODACC (créations, modifications, procédures collectives), Journal officiel pour les associations.
3. International : OpenCorporates, registres nationaux.
4. Réseau de dirigeants : autres mandats des mêmes personnes (Pappers), sociétés à la même adresse (domiciliation).
5. Présence en ligne : site → `enquete guide domaine` ; réseaux sociaux ; offres d'emploi (technologies, implantations, organigramme).
6. Presse, décisions de justice publiées, marchés publics.
7. Employés : `crosslinked -f '{first}.{last}@domaine.fr' "Nom"` (via les moteurs de recherche, sans compte).
8. Documents publics du domaine et leurs métadonnées (auteurs, logiciels) : `metagoofil -d domaine.fr -t pdf,docx -o exports/docs`, puis `enquete securiser` avant toute lecture.
9. Ou tout d'un coup : `enquete scan organisation "Nom"`. Modèle prêt à l'emploi : `enquete nouvelle NOM --modele entreprise`.

## Pièges
- Holdings et domiciliations : une adresse partagée ne prouve pas un lien opérationnel
- Données parfois anciennes : vérifier la date de chaque information

## À consigner
- Fiche légale, organigramme, liens entre entités (avec source et date)
