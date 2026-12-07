# 🦊 Kitsune {{VERSION}} — ready-to-use image

> 🇫🇷 [Version française](README.md)

**Kitsune** is a workstation for **OSINT** (open-source intelligence), shipped as a ready-to-import Debian 13 **virtual machine**.
Every investigation is **compartmentalised**: its own browser, persona, VPN exit, log and evidence register. Safeguards prevent the classic mistakes; automated tools collect, file, link and produce the report.

The interface can be switched to English (beta). Commands, folders and terminal messages are in French (`enquete` = investigation). The user guide exists in English.

This repository holds **the image** (in the [releases](https://github.com/{{DEPOT_IMAGE}}/releases)) and the description of its contents.
Source code and building from Debian live in the [**{{DEPOT_SOURCE}}**](https://github.com/{{DEPOT_SOURCE}}) repository.

- 📦 [What the image contains](CONTENU.md) (French): features, safeguards, about fifty tools
- 📝 [Changelog](CHANGELOG.md) (French)
- 🌐 [Website and online guide](https://{{PAGES}}/)

## Requirements

| | Minimum | Recommended |
|---|---|---|
| Software | VirtualBox 7 (or VMware, KVM after conversion) | VirtualBox 7 |
| VM memory | 4 GB | 8 GB (local AI, transcription) |
| Disk | 40 GB free | 60 GB |
| CPU | 2 cores, virtualisation enabled in BIOS | 4 cores |
| Network | a **WireGuard VPN** subscription (Mullvad, Proton, IVPN…) | |

## 1. Download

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

## 2. Verify (essential)

```bash
sha256sum --ignore-missing -c SHA256SUMS          # must print "kitsune-{{VERSION}}.ova: OK"
gpg --import cle-publique-mainteneur.asc
gpg --verify SHA256SUMS.asc SHA256SUMS            # "Good signature"
```
On Windows: `Get-FileHash kitsune-{{VERSION}}.ova -Algorithm SHA256` and compare with the line in `SHA256SUMS`.
Maintainer key fingerprint: **{{EMPREINTE_CLE}}** — check it through another channel.

## 3. Import

VirtualBox: *File → Import Appliance*, choose the OVA, select **"Generate new MAC addresses for all network adapters"**, then *Import*.
Before starting: shared clipboard and drag-and-drop **disabled**, **no** shared folders, more memory if you can.

## 4. First boot

| | |
|---|---|
| Account | `osint` |
| Password | `osint` — **the assistant forces you to change it** |
| Disk passphrase (asked at boot) | {{PHRASE_DISQUE}} — the assistant offers to change it: do so, everyone knows it |

The **setup assistant** opens by itself and guides you in 10 minutes: new password, import of your WireGuard VPN (`.conf` file from your provider), kill-switch, update, anonymity check, demo investigation.
Then: the **Kitsune** desktop icon for the interface, **Guide Kitsune** for the manual (English version linked at the top), and **Training** for three guided exercises.

> Tip: once the assistant is done, take a **snapshot** of the VM and restore it between sensitive investigations.

## 5. Updating

- **Tools**: weekly and automatic (only when the VPN is up), or the « Mettre à jour Kitsune » icon.
- **Kitsune itself**: a banner in the interface announces each new version; « Update » installs it from the source repository without a new image (`sudo kitsune-maj kitsune`; roll back: `sudo kitsune-maj retour`).
- **New image**: back up your investigations first (« Backup » card on the home page), import the new image, then restore.

## Security and framework

Kitsune reduces mistakes; it does not make you anonymous on its own. Your VPN provider sees your traffic, a VM does not protect against a compromised host, and a persona can be burnt by its own behaviour. Run a leak test before the first real investigation.
Use it only within a **legitimate and lawful framework**: public information, no intrusion, no interaction with the target, respect for data protection law and privacy. Facial recognition tools and leaked databases are deliberately not included.

## Problem?

Open an issue on the [source repository](https://github.com/{{DEPOT_SOURCE}}/issues) with the version (`enquete version`) and, for a network problem, the output of `enquete reseau`.
