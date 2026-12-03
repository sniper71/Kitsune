# Guide : image ou vidéo

## Avant de commencer
- [ ] L'original est versé aux preuves AVANT toute manipulation : `enquete preuve image.jpg --source URL`
- [ ] On travaille sur une copie dans exports/

## Étapes
1. Métadonnées : `exiftool image.jpg` (appareil, date, GPS). Les réseaux sociaux les suppriment souvent.
2. Recherche inversée sur PLUSIEURS moteurs : Google Lens, Yandex (très bon pour visages et lieux), Bing, TinEye (première apparition). Bouton « Recherche inversée » de l'onglet Preuves, ou `enquete recherche-image FICHIER`.
3. Recadrer des zones (enseigne, bâtiment, paysage) et relancer les recherches sur chaque zone.
4. Géolocalisation : panneaux, langue, plaques, végétation, sens de circulation, prises électriques ; vérifier sur Google Maps / Street View, OpenStreetMap, Géoportail.
5. Requête Overpass Turbo pour trouver des combinaisons d'éléments : modèles prêts dans l'onglet Carte ou `enquete overpass` (ex. `enquete overpass enseigne --texte "Boulangerie"`), à ouvrir dans le navigateur de l'enquête.
6. Chronolocalisation : `enquete soleil LAT LON AAAA-MM-JJ` (direction et longueur des ombres heure par heure, hors ligne), `--ombre 90` pour les heures où les ombres pointent vers l'est ; météo du jour.
7. Pages de texte, captures de documents : `enquete scan image` fait aussi l'OCR.
8. Vidéo : `yt-dlp URL` pour l'original, puis `ffmpeg -i video.mp4 -vf fps=1 exports/img_%04d.png` pour extraire des images clés.
9. Audio / vidéo parlée : `enquete scan media video.mp4` (métadonnées + transcription locale Whisper, rien n'est envoyé en ligne).
10. Document (PDF, Word…) trouvé avec l'image : `enquete securiser document.pdf` avant de le lire.

## Pièges
- Une image ancienne recyclée : chercher la PREMIÈRE apparition
- Images générées par IA : incohérences (mains, textes, reflets)
- Ne pas publier de visages de tiers

## À consigner
- Chaque indice de localisation, avec la vue qui le confirme (capture versée aux preuves)
