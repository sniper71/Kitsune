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
