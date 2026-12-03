# 🦊 Kitsune

> In Japanese folklore, the kitsune is a fox spirit that changes its appearance and grows a new tail with each stage of its wisdom.
> Here, the disguises are your **personas** and each tail is a **compartmentalised investigation**.

> 📘 **Using Kitsune?** Read the **user guide**: « Guide Kitsune » desktop icon, `enquete aide`, or [`guides/guide-utilisateur.en.html`](guides/guide-utilisateur.en.html) (English) / [`guide-utilisateur.html`](guides/guide-utilisateur.html) (French).
> This README is for those who **build** the image. · 🇫🇷 [Version française](README.md)

Kitsune is a Debian virtual machine ready for OSINT (open-source intelligence). Every investigation is **compartmentalised**: it has its own browser, persona, VPN exit, log and evidence register. **Safeguards** prevent the classic mistakes, and **automated** tools collect, file, link and produce the report.

The interface can be switched to English (beta); commands, folders and terminal messages are in French (`enquete` = investigation, `preuve` = evidence, `piste` = lead).

```
enquete demo          ← discover everything in 10 seconds
```

## What you get

**Graphical interface** — the **Kitsune** desktop icon (or `kitsune-ui`) opens a local web app (127.0.0.1 only, secret token): investigations, session opening with checks, leads, live scans, drag-and-drop evidence, page capture, timeline, graph, map, notes, persona, reports and log.

**Compartmentation**
- One Firefox profile per investigation, caged by firejail: the browser only sees the investigation folder.
- Browser consistent with the exit country (time zone and language follow the VPN), or « uniform » (UTC, English) or « persona » mode.
- One persona and one VPN exit per investigation, checked at every opening; VPN watch closes the browser if the tunnel drops; nftables kill-switch.
- **Isolated VPN** per investigation (experimental, WireGuard in its own network namespace): several investigations open at once with different exits.
- **Tor exit** per investigation: the browser goes through Tor, behind the VPN, checked against check.torproject.org.

**Traceability** — automatic capture of every page visited (HTML + screenshot), SHA-256 evidence register, RFC 3161 trusted timestamps, GnuPG-signed reports, NATO A1–F6 source grading, session browsing history, WARC archives, PDF reports.

**Method** — universal search (paste any value: type recognised, lead added, tools run), detected leads, cross-checking between investigations, full-text search, watch on a lead, offline translation (Argos), username variants, similar photos (perceptual hash), activity-hours chart, tasks with due dates, notes linked to leads and evidence, exports to Gephi/yEd, Maltego and MISP, encrypted API key vault.

**Geolocation** — sun position and shadows (offline), ready-made Overpass Turbo queries, one-click reverse image search.

**Protecting the analyst** — blur mode for disturbing content (revealed on hover or Alt+Shift+F), break reminder, panic button (Ctrl+Alt+P: closes, locks, clears the clipboard, locks the screen), encrypted investigations and persona directory (gocryptfs), « safe version » of target documents (Dangerzone).

**Team work** — encrypted backup (AES-256) to a USB stick; signed, encrypted hand-over of an investigation to a colleague, verified on arrival.

**Training** — three guided exercises on fictitious targets, offline, with hints and answers.

**About fifty tools** — Sherlock, Maigret, Blackbird, Holehe, h8mail, GHunt, PhoneInfoga, theHarvester, Amass, subfinder, httpx, dnsx, dnstwist, SpiderFoot, ExifTool, yt-dlp, Whisper, Gephi, OpenRefine… with a health panel. Options: local AI (`--avec-ia`, Ollama), QGIS (`--avec-qgis`), mosint (`--avec-go`).

## Building the VM

1. Create a VM (VirtualBox, VMware or KVM): 4 GB RAM, 40 GB disk, Debian 12 or 13 from the netinst ISO.
   - Desktop: **XFCE**. Untick « SSH server ».
   - Partitioning: **« Guided – use entire disk and set up encrypted LVM »** (recommended).
   - User account: **`osint`**, a generic name rather than yours.
2. In the VM settings, **disable** shared clipboard, drag-and-drop and shared folders.
3. Copy this folder into the VM, then:
   ```bash
   sudo bash install.sh              # options: --avec-ia  --avec-qgis  --avec-go  --sans-durcissement  --sans-outils
   ```
4. Reboot. The **first-boot assistant** guides you: new password, WireGuard VPN import, kill-switch, update, diagnostic, demo.

Updating an installed VM: `cd ~/Kitsune && git pull && sudo bash install.sh` (or the « Update » banner in the interface; `sudo kitsune-maj retour` rolls back).

## Distributing an image (OVA)

```bash
unset HISTFILE
sudo /opt/kitsune/preparer-image.sh --simulation   # see what would be done
sudo /opt/kitsune/preparer-image.sh                # for real (confirmation at each step)
```
The script removes everything personal or machine-specific (VPNs, keys, investigations, personas, histories, logs, machine-id…). Then export the OVA and run `publier.sh` for checksums, signature and release notes.

## Main commands

| Command | Role |
|---|---|
| `nouvelle NAME` · `ouvrir NAME` · `fermer` | create · open (checks, isolated browser) · close an investigation |
| `analyser VALUE` | universal search: recognise, add, scan |
| `ajouter TYPE VALUE [--lien S001]` · `pistes` · `marquer ID STATUS` | leads |
| `scan TYPE VALUE` · `extraire` | run tools · leads spotted in results |
| `preuve FILE -s URL` · `capture URL` · `verifier` | evidence · page capture · integrity check |
| `chrono DATE "event"` · `profil-horaire` | timeline · activity hours |
| `tache ajouter "text" --pour YYYY-MM-DD` | to-do list |
| `variantes` · `similaires [--toutes]` | username variants · similar photos |
| `croiser` · `chercher TEXT` · `surveiller ajouter S001` | cross-check · search · watch |
| `coter S002 B2` · `horodater` · `rapport --pdf --signer --horodater` | grading · timestamp · report |
| `modifier --pays DE --empreinte pays --sortie tor --flou oui` | investigation settings |
| `pause [MINUTES]` | break reminder |
| `persona …` · `cles …` · `signature …` | personas · API keys · signing key |
| `sauvegarder` · `restaurer` · `transmettre` · `recevoir` | backup · hand-over |
| `soleil` · `overpass` · `recherche-image` | geolocation |
| `formation` · `demo` · `diagnostic` · `reseau` · `version` | training · demo · anonymity check · network · version |

`enquete --help` lists everything; the French [README](README.md) has the complete table.

## Repository layout

| Path | Content |
|---|---|
| `install.sh` | full installation on a fresh Debian 13 |
| `bin/enquete` · `bin/kitsune-ui` · `ui/index.html` | command-line tool · local web interface |
| `firefox/` | browser hardening, dashboard; `capture/`: automatic capture extension |
| `reseau/` | nftables kill-switch, isolated VPN (`kitsune-netns`) |
| `systeme/` | assistant, updates, panic, capture, quick note, timers, menus |
| `guides/` | user guide (French and English), methodology, OPSEC, per-target guides, toolbox |
| `formation/` | training exercises (fictitious data) |
| `docs/` | presentation website (GitHub Pages) |
| `tests/essai.sh` | end-to-end test, run by GitHub Actions |

## Limits

Kitsune reduces mistakes; it does not make you anonymous by itself. A VM does not protect against a compromised host, a VPN provider sees your traffic, and a persona can be burnt by its own behaviour. Read `guides/opsec.md` (French) and the « Golden rules » in the user guide. Use it only within a legitimate, lawful framework: OSINT is limited to public information, without intrusion.
