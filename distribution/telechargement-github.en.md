From the [latest release](https://github.com/{{DEPOT_IMAGE}}/releases/latest), download:
- `kitsune-{{VERSION}}.ova` — or, if the image is split (GitHub's 2 GB per-file limit), **all** parts `kitsune-{{VERSION}}.ova.part00`, `part01`…;
- `SHA256SUMS`, and if present `SHA256SUMS.asc` and `cle-publique-mainteneur.asc` (maintainer's public key).

Split image? Join the parts:

```bash
cat kitsune-{{VERSION}}.ova.part* > kitsune-{{VERSION}}.ova            # Linux, macOS
```
```powershell
cmd /c copy /b kitsune-{{VERSION}}.ova.part00+kitsune-{{VERSION}}.ova.part01 kitsune-{{VERSION}}.ova   # Windows (list every part)
```
