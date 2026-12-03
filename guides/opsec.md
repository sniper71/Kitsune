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

## Ce que Kitsune envoie en ligne (et ce qu'il n'envoie pas)
- Horodatage certifié : uniquement l'empreinte SHA-256 du registre, à l'autorité d'horodatage (via le VPN).
- Veille : les mêmes requêtes que vos scans, à intervalle régulier, seulement si le VPN est actif. Un intervalle très court finit par se remarquer.
- Traduction, transcription, analyse d'e-mails et d'images, recherche, croisement : rien, tout est local.
- Clés API : transmises aux seuls outils lancés par Kitsune, jamais écrites dans les preuves.

## En cas d'urgence
- Ctrl+Alt+P (ou l'icône PANIQUE) : navigateurs fermés, enquêtes verrouillées, presse-papiers vidé, écran verrouillé.

## Personas
- Une persona = une enquête. `enquete persona verifier` doit être sans alerte avant chaque session.
- E-mail, téléphone et photo propres à chaque persona. Photo générée, puis vérifiée par recherche inversée.
- Pays de la persona = sortie VPN de l'enquête. Horaires d'activité cohérents avec son fuseau.
- Comptes « réchauffés » régulièrement par une activité banale, jamais liée à la cible.
- Au moindre doute (blocage, vérification demandée, interaction accidentelle) : `enquete persona griller`.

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
- persona : langue et fuseau de la persona. Plus crédible pour un compte qui doit « vivre » (réseaux sociaux), mais plus identifiable. À combiner avec une sortie VPN dans le pays de la persona.

## Tor ou VPN ?
- VPN : rapide, accepté par la plupart des sites, mais le fournisseur voit tout.
- Tor Browser : beaucoup plus anonyme, mais bloqué ou soumis à des captchas sur de nombreux sites. Ne jamais se connecter à un compte de persona via Tor puis via VPN (vous reliez les deux).
