# Journal des versions

Les versions suivent le numéro affiché à côté du logo dans l'interface (`enquete --version`).

## [1.3] — 2026-12-03

**Preuves et traçabilité**
- **Capture automatique des pages visitées** : pendant une session, chaque page est enregistrée (HTML affiché + capture de la zone visible), hachée et versée aux preuves. Badge REC dans le navigateur (clic = pause), Alt+Maj+K pour capturer après un défilement. Désactivable : `enquete ouvrir NOM --sans-capture-auto` ou `"capture_auto": false`.
- **Horodatage certifié RFC 3161** du registre des preuves et des rapports (`enquete horodater`, case « Horodatage certifié »). Seule l'empreinte est envoyée à l'autorité. Vérifié par `enquete verifier`.
- **Signature des rapports** (GnuPG) avec clé publique jointe (`enquete rapport --signer`, `enquete signature`).
- **Cotation des sources** A1–F6 (code de l'Amirauté) sur les pistes et les preuves, reprise dans le rapport (`enquete coter`).

**Méthode**
- **Croisement entre enquêtes** : une piste déjà présente dans une autre enquête est signalée (pastille « aussi dans »), `enquete croiser`.
- **Recherche plein texte** dans une ou toutes les enquêtes (onglet Recherche, `enquete chercher`).
- **Veille sur cible** : contrôle régulier d'une piste (page, comptes, sous-domaines…) et alerte en cas de changement (`enquete surveiller`, bouton « Veiller », tâche horaire si le VPN est actif).
- **Exports** vers Gephi/yEd (GraphML), Maltego (CSV) et MISP (JSON, marquage TLP) : `enquete exporter`.
- **Traduction locale hors ligne** (Argos Translate) des scans, captures et e-mails : `enquete traduire`, bouton « Traduire ».

**Anonymat**
- **Navigateur cohérent avec le pays de sortie** (nouveau mode d'empreinte par défaut « pays ») : fuseau horaire et langue suivent le pays du VPN, la protection anti-empreinte de Firefox reste active pour le reste.
- **Coffre chiffré des clés API** (Shodan, Hunter, Censys, Numverify…), transmises aux seuls outils lancés par Kitsune, jamais aux preuves : `enquete cles`, carte « Clés API » de l'accueil.

**Formation et publication**
- **Mode formation** : 3 exercices guidés sur des cibles fictives, hors ligne, avec indices et corrigé (`enquete formation`, bouton Formation).
- **Publication** : `publier.sh` (empreintes, signature, découpage sous 2 Gio pour GitHub, notes de version), essai de bout en bout `tests/essai.sh`, vérifications automatiques sur GitHub.

**Corrections**
- `preparer-image.sh` supprime désormais aussi `~/Enquetes/.coffres` (enquêtes chiffrées, personas, clés API) avant l'export de l'image.
- Dangerzone s'installe sur Debian 13 (format de clé accepté par le nouveau vérificateur d'apt).
- L'icône Kitsune ne rouvre plus l'adresse d'une interface arrêtée.

## [1.2] — 2026-12-03
- Historique de navigation de chaque session versé aux preuves ; archives WARC à chaque capture ; rapport PDF direct.
- Version sûre des documents (Dangerzone) ; pièces jointes en quarantaine ; navigateur jetable.
- Scans crypto (Blockchair), e-mail reçu (.eml), audio/vidéo (transcription Whisper locale).
- Bluesky, Mastodon, Telegram ; Blackbird, metagoofil, CrossLinked ; modèles d'enquête (Trace Labs…) ; note rapide Ctrl+Alt+N.
- La vérification des outils se relance après une mise à jour ; numéro de version dans l'interface.

## [1.1]
- Interface graphique locale ; enquêtes chiffrées (gocryptfs) ; bouton panique ; outils isolés (firejail) ; santé des outils.
- Fiches cibles, carte, capture d'écran vers les preuves, extraction automatique des pistes, surveillance du VPN.
- Gestion des personas (sock puppets).

## [1.0]
- Première version : enquêtes cloisonnées (navigateur isolé par enquête, contrôles VPN), registre de preuves chaîné SHA-256, guides de méthode, kill-switch, assistant, image prête à distribuer.
