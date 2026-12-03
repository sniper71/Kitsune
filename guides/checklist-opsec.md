# Checklist OPSEC (enquete checklist)

## Machine
- [ ] La VM a été restaurée depuis un snapshot propre, ou est dédiée à cette enquête
- [ ] Le presse-papiers partagé et le glisser-déposer avec l'hôte sont désactivés
- [ ] Aucun dossier partagé avec l'hôte n'est monté en écriture
- [ ] Le système et les outils sont à jour

## Réseau
- [ ] Le VPN est actif sur la sortie prévue pour cette enquête
- [ ] Le kill-switch est actif (sudo kitsune-killswitch status)
- [ ] Un test de fuite DNS/WebRTC a été fait dans cette VM avec ce VPN
- [ ] L'empreinte du navigateur est cohérente avec la sortie (mode « pays »), ou volontairement uniforme

## Identité
- [ ] La persona est dédiée à cette enquête et n'a jamais servi ailleurs
- [ ] `enquete persona verifier` ne signale aucune alerte
- [ ] Ses identifiants sont dans KeePassXC, pas dans le navigateur
- [ ] Les clés API utilisées (Shodan, Hunter…) viennent de comptes de persona, et sont rangées dans `enquete cles`
- [ ] Le numéro et l'e-mail de la persona ne sont pas liés à moi
- [ ] La photo de profil de la persona n'est pas une vraie personne retrouvable par recherche inversée

## Comportement
- [ ] Je ne contacte pas la cible et je n'interagis pas avec ses contenus
- [ ] Je n'ouvre pas les documents de la cible : je lis leur version sûre (`enquete securiser`)
- [ ] Pour une vérification hors enquête, j'utilise le navigateur jetable, jamais un navigateur personnel
- [ ] Je ne clique pas sur des liens raccourcis/traqués sans les avoir développés
- [ ] Je sais quand m'arrêter : le périmètre est écrit dans les notes

## Données
- [ ] L'enquête est chiffrée, et sa clé de secours est rangée dans KeePassXC
- [ ] Je connais le raccourci panique (Ctrl+Alt+P)
- [ ] Les éléments collectés sont rangés dans preuves/ avec leur source
- [ ] Je ferme la session avec `enquete fermer` (pages capturées et historique de navigation versés aux preuves)
- [ ] Les pistes et preuves importantes sont cotées (A–F / 1–6)
- [ ] Avant livraison : registre horodaté et rapport signé (`enquete rapport --signer --horodater`)
- [ ] Les données personnelles hors périmètre ne sont pas conservées
- [ ] L'archive finale sera chiffrée
- [ ] Une sauvegarde chiffrée récente existe (`enquete sauvegarder`), hors de la VM
- [ ] Toute transmission à un collègue passe par `enquete transmettre` (chiffré pour sa clé, empreinte vérifiée par un autre canal)
