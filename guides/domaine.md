# Guide : nom de domaine et infrastructure

## Avant de commencer
- [ ] Niveau de discrétion choisi : passif (sources tierces uniquement) ou semi-passif (visite du site)

## Étapes passives (sans toucher aux serveurs de la cible)
1. Enregistrement : `whois domaine.fr`. Historique WHOIS : ViewDNS, SecurityTrails.
2. DNS : `dig domaine.fr ANY`, `dig MX domaine.fr`, `dig TXT domaine.fr` (SPF/DKIM : services utilisés).
3. Sous-domaines par les certificats : crt.sh, `subfinder -d domaine.fr` (si installé), `theHarvester -d domaine.fr -b crtsh`.
4. Historique du site : Wayback Machine, `waybackpy --url "https://domaine.fr" --known_urls`.
5. Infrastructure : Shodan, Censys (IP, services exposés, autres domaines sur la même IP).
6. urlscan.io : captures existantes, technologies, liens.
7. Identifiants partagés : code Google Analytics / AdSense / pixel identique sur plusieurs sites = même propriétaire probable.

## Étape semi-passive
- Visite ou `enquete capture https://domaine.fr --ecran` : la cible peut voir votre IP dans ses journaux.

## Outil tout-en-un
- `spiderfoot -l 127.0.0.1:5001` puis http://127.0.0.1:5001 dans le navigateur de l'enquête (choisir des modules passifs).

## Dans la durée
- `enquete surveiller ajouter S00X` sur le domaine : nouveaux sous-domaines et variantes enregistrées signalés automatiquement
- `enquete surveiller ajouter S00Y` sur une URL : alerte si la page change (site d'hameçonnage qui évolue, mentions légales modifiées…)
- Clés API (Shodan, SecurityTrails, VirusTotal…) : `enquete cles ajouter NOM`, subfinder les utilise alors automatiquement
- Indicateurs à partager avec une équipe de sécurité : `enquete exporter misp --tlp amber`

## Pièges
- Pas de scan de ports ni de force brute de répertoires : ce n'est plus de l'OSINT et cela peut être illégal
- WHOIS souvent masqué (RGPD) : s'appuyer sur l'historique et les recoupements

## À consigner
- Registrar, dates, serveurs DNS, IP, hébergeur, sous-domaines, identifiants partagés
