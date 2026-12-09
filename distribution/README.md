<div align="center">

<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/branding/logo-96.png" width="96" alt="">

# Kitsune {{VERSION}}

**Poste de travail OSINT cloisonné — machine virtuelle Debian 13 prête à importer**

[![Version](https://img.shields.io/badge/version-{{VERSION}}-c8102e)](CHANGELOG.md)
[![Debian 13](https://img.shields.io/badge/Debian-13-a80030)](#configuration-requise)
[![VirtualBox](https://img.shields.io/badge/VirtualBox-OVA-183a61)](#3-importer)
[![Code source](https://img.shields.io/badge/code%20source-{{DEPOT_SOURCE_BADGE}}-333)](https://github.com/{{DEPOT_SOURCE}})

**[⬇️ Télécharger l'image]({{LIEN_TELECHARGEMENT}})** · [Ce qu'elle contient](CONTENU.md) · [Nouveautés](CHANGELOG.md) · [Site et guide](https://{{PAGES}}/) · 🇬🇧 [English](README.en.md)

</div>

---

**Kitsune** est un poste de travail pour l'**OSINT** (recherche en sources ouvertes). Chaque enquête y est **cloisonnée** : son propre navigateur isolé, sa persona, sa sortie VPN contrôlée, son journal et son registre de preuves. Des garde-fous empêchent les erreurs classiques ; des outils automatisés collectent, rangent, relient et produisent le rapport.

| | |
|---|---|
| 🔒 **OPSEC** | VPN vérifié à chaque ouverture et test de fuites, kill-switch, alerte sur les sites qui préviennent la cible, session sans réseau, empreinte du navigateur cohérente avec le pays de sortie, sortie Tor par enquête, personas avec alertes de cloisonnement, enquêtes chiffrées, bouton panique |
| 🧾 **Preuves** | capture automatique des pages visitées et défilante des fils sans fin, registre SHA-256 chaîné, horodatage certifié RFC 3161, rapports PDF signés, cotation des sources |
| 🔎 **Recherche** | une cinquantaine d'outils intégrés, recherche universelle, pistes détectées, croisement entre enquêtes, texte des captures (OCR) |
| 🧭 **Pivots** | date cachée dans les identifiants, historique Wayback, sites reliés par leurs identifiants publicitaires, domaines sosies, images clés des vidéos, fiches entreprises, QR codes, même photo de profil, auteurs des documents |
| 🧠 **Analyse** | feuille de route par type de cible, chemin entre deux pistes, comparaison d'écriture, hypothèses concurrentes, note de synthèse avec niveau de confiance, portrait d'une cible, rapports en anglais, caviardés ou selon un gabarit |
| 🤝 **Équipe** | fusion du travail d'un collègue, transmission chiffrée, export Trace Labs, fiche imprimable des personas |
| 🎓 **Formation** | six exercices guidés sur des cibles fictives, hors ligne, et visite guidée de l'interface |

<p align="center">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/accueil.jpg" width="49%" alt="Accueil">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/graphe.jpg" width="49%" alt="Graphe des pistes">
</p>

**Sommaire :** [Fonctionnement](#comment-ça-fonctionne) · [Configuration](#configuration-requise) · [Télécharger](#1-télécharger) · [Vérifier](#2-vérifier-indispensable) · [Importer](#3-importer) · [Premier démarrage](#4-premier-démarrage)

Ce dépôt contient la description de l'image et ses **empreintes signées**. Le code source et la construction depuis une Debian sont dans [**{{DEPOT_SOURCE}}**](https://github.com/{{DEPOT_SOURCE}}).

## Comment ça fonctionne

### Le principe : une enquête = une boîte étanche

Quand vous ouvrez une enquête, Kitsune met en place plusieurs couches autour d'elle :

| Couche | Ce que fait Kitsune |
|---|---|
| **Machine** | tout se passe dans la VM, jamais sur votre ordinateur personnel ; disque chiffré |
| **Réseau** | VPN obligatoire et vérifié, kill-switch (si le VPN tombe, plus rien ne sort), IPv6 coupé, DNS dans le tunnel ; sortie Tor possible par enquête |
| **Navigateur** | un Firefox par enquête, enfermé dans son dossier, avec une empreinte cohérente avec le pays de sortie du VPN |
| **Identité** | une persona (faux profil) par enquête, avec ses comptes ; alerte si vous la réutilisez ailleurs |
| **Données** | un dossier par enquête, chiffré si vous le souhaitez, verrouillé à la fermeture |
| **Outils** | les outils de recherche tournent dans un bac à sable, sans accès à vos autres enquêtes |

Rien ne part en ligne sans le VPN, et le guide OPSEC intégré liste précisément ce que chaque fonction envoie (ou non) sur Internet.

### Le déroulé d'une enquête

```mermaid
flowchart LR
  A[Créer] --> B[Ouvrir] --> C[Collecter] --> D[Relier et analyser] --> E[Restituer] --> F[Fermer et archiver]
```

1. **Créer** — `enquete nouvelle NOM` lance un assistant : objectif, cadre légal, persona, pays de sortie, chiffrement. Des modèles existent (Trace Labs, entreprise, hameçonnage, image).
2. **Ouvrir** — `enquete ouvrir NOM` vérifie le VPN, l'adresse IP visible et le kill-switch **avant** de lancer le navigateur isolé. Si quelque chose cloche, il refuse et explique pourquoi.
3. **Collecter** — vous naviguez normalement : chaque page visitée est **capturée automatiquement** et versée aux preuves. Collez un pseudo, un e-mail, un numéro, un domaine ou une image dans la recherche universelle (`enquete analyser VALEUR`) : Kitsune reconnaît le type, lance les bons outils et range les résultats.
4. **Relier et analyser** — les nouvelles pistes trouvées dans les pages et les résultats sont proposées automatiquement. Le graphe montre les liens, la chronologie se remplit, et des outils de pivot aident à aller plus loin : date cachée dans un identifiant, anciennes versions d'un site, sites reliés par leurs identifiants publicitaires, même photo de profil, auteurs des documents, domaines sosies, analyse des hypothèses concurrentes…
5. **Restituer** — `enquete rapport --pdf --signer` produit un rapport complet (méthode, pistes cotées, preuves avec empreintes, chronologie, graphe), signé et horodaté. Aussi : note de synthèse d'une page avec niveau de confiance, portrait d'une cible, version en anglais, version caviardée pour une diffusion large, gabarits judiciaire, journalistique ou entreprise.
6. **Fermer et archiver** — `enquete fermer` verse l'historique aux preuves et reverrouille le dossier. En fin d'enquête : archive chiffrée, transmission chiffrée à un collègue, durée de conservation suivie (RGPD).

À tout moment, **Ctrl+Alt+P** (bouton panique) ferme les navigateurs d'enquête, verrouille les enquêtes chiffrées, vide le presse-papiers et verrouille l'écran.

### Interface ou terminal, au choix

Tout se fait depuis l'**interface graphique** (icône Kitsune sur le bureau) : tableau de bord, pistes, fiches cibles, preuves, chronologie, graphe, carte, hypothèses, rapports. Les mêmes fonctions existent en ligne de commande (`enquete aide`), pratique pour aller vite ou automatiser.

<p align="center">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/pistes.jpg" width="49%" alt="Pistes">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/chrono.jpg" width="49%" alt="Chronologie">
</p>

### Essayer en cinq minutes

Après le premier démarrage, sans VPN ni cible réelle :

```bash
enquete demo                 # crée une enquête d'exemple complète, à explorer dans l'interface
enquete formation            # six exercices guidés sur des cibles fictives, hors ligne
enquete autotest --hors-ligne   # vérifie que le poste et ses outils fonctionnent
```

Un bug, une idée ? Bouton **Signaler un problème** en haut de l'interface (`enquete retour`) : il prépare un rapport anonymisé et un ticket GitHub pré-rempli.

### Pour qui ?

Analystes, journalistes, chercheurs, enquêteurs d'entreprise, participants aux CTF Trace Labs, formateurs et étudiants en OSINT — toute personne qui fait de la recherche en sources ouvertes et veut **ne pas se faire repérer, ne rien perdre et pouvoir prouver** ce qu'elle a trouvé.

### Ce que Kitsune ne fait pas

- Il ne rend pas anonyme par magie : un mauvais comportement (se connecter à son compte personnel, réutiliser une persona) annule les protections. La checklist OPSEC (`enquete checklist`) est là pour ça.
- Il ne fournit pas de VPN : il vous faut un abonnement compatible WireGuard.
- La VM ne protège pas votre ordinateur hôte s'il est lui-même compromis.
- Il n'autorise rien : vous restez responsable du cadre légal de vos recherches.

## Configuration requise

| | Minimum | Conseillé |
|---|---|---|
| Logiciel | VirtualBox 7 (ou VMware, KVM après conversion) | VirtualBox 7 |
| Mémoire donnée à la VM | 4 Go | 8 Go (IA locale, transcription) |
| Disque | 40 Go libres | 60 Go |
| Processeur | 2 cœurs, virtualisation activée dans le BIOS | 4 cœurs |
| Réseau | un abonnement **VPN WireGuard** (Mullvad, Proton, IVPN…) | |

## 1. Télécharger

{{BLOC_TELECHARGEMENT}}

## 2. Vérifier (indispensable)

Une image d'outil de sécurité se vérifie toujours avant usage :

```bash
sha256sum --ignore-missing -c SHA256SUMS          # doit afficher « kitsune-{{VERSION}}.ova: OK »
gpg --import cle-publique-mainteneur.asc
gpg --verify SHA256SUMS.asc SHA256SUMS            # « Bonne signature »
```
Sous Windows : `Get-FileHash kitsune-{{VERSION}}.ova -Algorithm SHA256` et comparez avec la ligne de `SHA256SUMS`.
Empreinte SHA-256 officielle de `kitsune-{{VERSION}}.ova` : `{{SHA256_IMAGE}}`  
Empreinte de la clé du mainteneur : **{{EMPREINTE_CLE}}** — vérifiez-la par un autre canal (site, échange direct).

> L'image peut être hébergée ailleurs que sur GitHub, mais **ses empreintes ne sont publiées qu'ici** : si le fichier téléchargé ne correspond pas, ne l'utilisez pas.

## 3. Importer

VirtualBox : *Fichier → Importer un appareil virtuel*, choisissez l'OVA, cochez **« Générer de nouvelles adresses MAC »**, puis *Importer*.

Avant de démarrer, dans la configuration de la VM :
- *Général → Avancé* : presse-papiers partagé et glisser-déposer **désactivés** (déjà réglés dans l'image, vérifiez) ;
- *Dossiers partagés* : **aucun** ;
- *Système* : donnez-lui plus de mémoire si vous le pouvez.

## 4. Premier démarrage

| | |
|---|---|
| Compte | `osint` |
| Mot de passe | `osint` — **l'assistant vous oblige à le changer** |
| Phrase de passe du disque (demandée au démarrage) | {{PHRASE_DISQUE}} — l'assistant propose de la changer : faites-le, elle est connue de tous |

L'**assistant de configuration** s'ouvre tout seul et vous guide en 10 minutes : nouveau mot de passe, import de votre VPN WireGuard (fichier `.conf` de votre fournisseur), kill-switch, mise à jour, diagnostic d'anonymat, enquête de démonstration.
Ensuite : icône **Kitsune** du bureau pour l'interface, **Guide Kitsune** pour le mode d'emploi, et le bouton **Formation** pour six exercices guidés.

> Conseil : une fois l'assistant terminé, prenez un **instantané** de la VM (VirtualBox : *Machine → Prendre un instantané*). Restaurez-le entre deux enquêtes sensibles.

## 5. Mettre à jour

- **Outils** : chaque semaine automatiquement (seulement quand le VPN est actif), ou icône « Mettre à jour Kitsune ».
- **Kitsune lui-même** : un bandeau de l'interface annonce chaque nouvelle version ; « Mettre à jour » l'installe depuis le dépôt source sans changer d'image (`sudo kitsune-maj kitsune` ; retour arrière : `sudo kitsune-maj retour`).
- **Nouvelle image** : utile surtout pour repartir d'un système propre. Sauvegardez d'abord vos enquêtes (carte « Sauvegarde » de l'accueil), importez la nouvelle image, puis restaurez.

## Sécurité et cadre

- Kitsune **réduit** les erreurs, il ne rend pas anonyme à lui seul : votre fournisseur VPN voit votre trafic, une VM ne protège pas d'un ordinateur hôte compromis, une persona se grille par son propre comportement. Lisez la partie OPSEC du guide.
- Faites un test de fuite (liens dans le tableau de bord du navigateur) avant la première vraie enquête.
- Usage dans un **cadre légitime et légal** uniquement : informations publiques, sans intrusion ni interaction avec la cible, dans le respect du RGPD et de la vie privée. Les outils de reconnaissance faciale et les bases de données piratées ne sont volontairement pas inclus.

## Problème ?

Ouvrez un ticket sur le [dépôt source](https://github.com/{{DEPOT_SOURCE}}/issues) en indiquant la version (`enquete version`) et, pour un souci réseau, le résultat de `enquete reseau`.

## Licence

Kitsune est un **logiciel libre** (GNU GPL version 3 ou ultérieure, [LICENSE](LICENSE)) ; le **nom et le logo** sont réservés ([MARQUE.md](https://github.com/{{DEPOT_SOURCE}}/blob/main/MARQUE.md)) : une image modifiée doit porter un autre nom et un autre logo. Debian et les outils inclus gardent chacun leur propre licence ; leurs codes sources sont disponibles auprès de leurs projets (Debian : https://sources.debian.org).
