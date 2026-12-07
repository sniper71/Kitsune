# 🦊 Kitsune {{VERSION}} — image prête à l'emploi

> 🇬🇧 [English version](README.en.md)

**Kitsune** est un poste de travail pour l'**OSINT** (recherche en sources ouvertes), livré sous forme de **machine virtuelle** Debian 13 prête à importer.
Chaque enquête y est **cloisonnée** : son propre navigateur, sa persona, sa sortie VPN, son journal et son registre de preuves. Des garde-fous empêchent les erreurs classiques ; des outils automatisés collectent, rangent, relient et produisent le rapport.

Ce dépôt contient **l'image** (dans les [versions publiées](https://github.com/{{DEPOT_IMAGE}}/releases)) et la description de ce qu'elle contient.
Le code source et la construction depuis une Debian sont dans le dépôt [**{{DEPOT_SOURCE}}**](https://github.com/{{DEPOT_SOURCE}}).

- 📦 [Ce que contient l'image](CONTENU.md) : fonctions, garde-fous, une cinquantaine d'outils
- 📝 [Nouveautés](CHANGELOG.md)
- 🌐 [Site de présentation et guide en ligne](https://{{PAGES}}/)

## Configuration requise

| | Minimum | Conseillé |
|---|---|---|
| Logiciel | VirtualBox 7 (ou VMware, KVM après conversion) | VirtualBox 7 |
| Mémoire donnée à la VM | 4 Go | 8 Go (IA locale, transcription) |
| Disque | 40 Go libres | 60 Go |
| Processeur | 2 cœurs, virtualisation activée dans le BIOS | 4 cœurs |
| Réseau | un abonnement **VPN WireGuard** (Mullvad, Proton, IVPN…) | |

## 1. Télécharger

Dans la [dernière version](https://github.com/{{DEPOT_IMAGE}}/releases/latest), téléchargez :
- `kitsune-{{VERSION}}.ova` — ou, si l'image est découpée (limite de 2 Go par fichier de GitHub), **tous** les morceaux `kitsune-{{VERSION}}.ova.part00`, `part01`… ;
- `SHA256SUMS`, et si présents `SHA256SUMS.asc` et `cle-publique-mainteneur.asc`.

Image découpée ? Recollez les morceaux dans le dossier de téléchargement :

```bash
cat kitsune-{{VERSION}}.ova.part* > kitsune-{{VERSION}}.ova            # Linux, macOS
```
```powershell
cmd /c copy /b kitsune-{{VERSION}}.ova.part00+kitsune-{{VERSION}}.ova.part01 kitsune-{{VERSION}}.ova   # Windows (ajoutez chaque morceau)
```

## 2. Vérifier (indispensable)

Une image d'outil de sécurité se vérifie toujours avant usage :

```bash
sha256sum --ignore-missing -c SHA256SUMS          # doit afficher « kitsune-{{VERSION}}.ova: OK »
gpg --import cle-publique-mainteneur.asc
gpg --verify SHA256SUMS.asc SHA256SUMS            # « Bonne signature »
```
Sous Windows : `Get-FileHash kitsune-{{VERSION}}.ova -Algorithm SHA256` et comparez avec la ligne de `SHA256SUMS`.
Empreinte de la clé du mainteneur : **{{EMPREINTE_CLE}}** — vérifiez-la par un autre canal (site, échange direct).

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
Ensuite : icône **Kitsune** du bureau pour l'interface, **Guide Kitsune** pour le mode d'emploi, et le bouton **Formation** pour trois exercices guidés.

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
