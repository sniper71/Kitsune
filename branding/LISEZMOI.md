# Identité visuelle de Kitsune

| Fichier | Rôle | Installé dans |
|---|---|---|
| `fond-ecran.png` | fond du bureau et de l'écran de connexion | `/usr/share/backgrounds/kitsune/` |
| `kitsune.png` | icône du menu « Kitsune » (512×512, fond transparent) | `/usr/share/icons/hicolor/512x512/apps/` et `/usr/share/pixmaps/` |
| `avatar.png` | photo de profil sur l'écran de connexion (carré, 512×512) | `/usr/share/pixmaps/kitsune-avatar.png`, AccountsService, `~/.face` |
| `logo-96.png` | petit logo du tableau de bord et des rapports | intégré directement dans les pages |

Pour changer un élément :

1. Remplacez le fichier en gardant **le même nom** et le même format (PNG ; fond transparent pour l'icône et le logo). Taille conseillée pour le fond d'écran : 2560×1440, ou 1920×1080 au minimum.
2. Relancez `sudo ./install.sh`. Seule la partie « identité visuelle » est réappliquée, le reste est sans effet.
3. Sur votre propre session, appliquez le nouveau fond immédiatement avec `kitsune-fond`.

Pourquoi ces emplacements système ? `preparer-image.sh` vide les dossiers personnels (Images, Bureau…) avant l'export. Une image rangée là disparaîtrait de l'OVA. Rangée dans `/usr/share`, elle est conservée et s'applique à **tout nouveau compte**, quel que soit l'hyperviseur.
