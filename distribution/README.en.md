<div align="center">

<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/branding/logo-96.png" width="96" alt="">

# Kitsune {{VERSION}}

**Compartmentalised OSINT workstation — ready-to-import Debian 13 virtual machine**

**[⬇️ Download the image]({{LIEN_TELECHARGEMENT}})** · [Contents](CONTENU.md) (French) · [Changelog](CHANGELOG.md) · [Website and guide](https://{{PAGES}}/) · 🇫🇷 [Français](README.md)

</div>

---

**Kitsune** is a workstation for **OSINT** (open-source intelligence). Every investigation is **compartmentalised**: its own isolated browser, persona, checked VPN exit, log and evidence register. Safeguards prevent the classic mistakes; automated tools collect, file, link and produce the report.

The interface can be switched to English (beta); commands and terminal messages are in French (`enquete` = investigation). The user guide exists in English.

**Contents:** [How it works](#how-it-works) · [Requirements](#requirements) · [Download](#1-download) · [Verify](#2-verify-essential) · [Import](#3-import) · [First boot](#4-first-boot)

This repository holds the image description and its **signed checksums**. Source code and building from Debian: [**{{DEPOT_SOURCE}}**](https://github.com/{{DEPOT_SOURCE}}).

## How it works

### The idea: one investigation = one sealed box

When you open an investigation, Kitsune puts several layers around it:

| Layer | What Kitsune does |
|---|---|
| **Machine** | everything happens inside the VM, never on your personal computer; encrypted disk |
| **Network** | mandatory, checked VPN, kill-switch (if the VPN drops, nothing gets out), IPv6 off, DNS inside the tunnel; optional Tor exit per investigation |
| **Browser** | one Firefox per investigation, confined to its folder, with a fingerprint consistent with the VPN exit country |
| **Identity** | one persona (sock puppet) per investigation, with its accounts; warning if you reuse it elsewhere |
| **Data** | one folder per investigation, optionally encrypted, locked when closed |
| **Tools** | search tools run in a sandbox, with no access to your other investigations |

Nothing goes online without the VPN, and the built-in OPSEC guide lists exactly what each feature sends (or does not send) to the Internet.

### An investigation, step by step

```mermaid
flowchart LR
  A[Create] --> B[Open] --> C[Collect] --> D[Link and analyse] --> E[Report] --> F[Close and archive]
```

1. **Create** — `enquete nouvelle NAME` starts a wizard: goal, legal framework, persona, exit country, encryption. Templates exist (Trace Labs, company, phishing, image).
2. **Open** — `enquete ouvrir NAME` checks the VPN, the visible IP address and the kill-switch **before** starting the isolated browser. If something is wrong, it refuses and explains why.
3. **Collect** — browse normally: every page you visit is **captured automatically** into the evidence. Paste a username, e-mail, phone number, domain or image into the universal search (`enquete analyser VALUE`): Kitsune recognises the type, runs the right tools and files the results.
4. **Link and analyse** — new leads found in pages and results are suggested automatically. The graph shows the links, the timeline fills in, and pivot tools help you go further: date hidden in an ID, old versions of a site, sites linked by their ad trackers, same profile picture, document authors, look-alike domains, analysis of competing hypotheses…
5. **Report** — `enquete rapport --pdf --signer` produces a full report (method, graded leads, evidence with hashes, timeline, graph), signed and timestamped. Also: one-page summary with confidence level, target profile, English version, redacted version for wide distribution, legal, journalistic or corporate templates.
6. **Close and archive** — `enquete fermer` adds the history to the evidence and locks the folder again. At the end: encrypted archive, encrypted hand-over to a colleague, retention period tracking (GDPR).

At any time, **Ctrl+Alt+P** (panic button) closes the investigation browsers, locks the encrypted investigations, clears the clipboard and locks the screen.

### Interface or terminal

Everything can be done from the **graphical interface** (Kitsune icon on the desktop): dashboard, leads, target files, evidence, timeline, graph, map, hypotheses, reports. The same features exist on the command line (`enquete aide`), handy to go fast or automate.

<p align="center">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/pistes.jpg" width="49%" alt="Leads">
<img src="https://raw.githubusercontent.com/{{DEPOT_SOURCE}}/main/docs/captures/chrono.jpg" width="49%" alt="Timeline">
</p>

### Try it in five minutes

After first boot, with no VPN and no real target:

```bash
enquete demo                    # creates a complete sample investigation to explore in the interface
enquete formation               # six guided exercises on fictitious targets, offline
enquete autotest --hors-ligne   # checks that the workstation and its tools work
```

A bug, an idea? **Report a problem** button at the top of the interface (`enquete retour`): it prepares an anonymised report and a pre-filled GitHub issue.

### Who is it for?

Analysts, journalists, researchers, corporate investigators, Trace Labs CTF players, OSINT trainers and students — anyone doing open-source research who wants to **stay unnoticed, lose nothing and be able to prove** what they found.

### What Kitsune does not do

- It does not make you anonymous by magic: bad habits (logging into your personal account, reusing a persona) defeat the protections. The OPSEC checklist (`enquete checklist`) is there for that.
- It does not provide a VPN: you need a WireGuard-compatible subscription.
- The VM does not protect your host computer if the host itself is compromised.
- It authorises nothing: you remain responsible for the legal framework of your research.

## Requirements

| | Minimum | Recommended |
|---|---|---|
| Software | VirtualBox 7 (or VMware, KVM after conversion) | VirtualBox 7 |
| VM memory | 4 GB | 8 GB (local AI, transcription) |
| Disk | 40 GB free | 60 GB |
| CPU | 2 cores, virtualisation enabled in BIOS | 4 cores |
| Network | a **WireGuard VPN** subscription (Mullvad, Proton, IVPN…) | |

## 1. Download

{{BLOC_TELECHARGEMENT}}

## 2. Verify (essential)

```bash
sha256sum --ignore-missing -c SHA256SUMS          # must print "kitsune-{{VERSION}}.ova: OK"
gpg --import cle-publique-mainteneur.asc
gpg --verify SHA256SUMS.asc SHA256SUMS            # "Good signature"
```
On Windows: `Get-FileHash kitsune-{{VERSION}}.ova -Algorithm SHA256` and compare with the line in `SHA256SUMS`.
Official SHA-256 of `kitsune-{{VERSION}}.ova`: `{{SHA256_IMAGE}}`  
Maintainer key fingerprint: **{{EMPREINTE_CLE}}** — check it through another channel.

> The image may be hosted outside GitHub, but **its checksums are only published here**: if the downloaded file does not match, do not use it.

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
Then: the **Kitsune** desktop icon for the interface, **Guide Kitsune** for the manual (English version linked at the top), and **Training** for six guided exercises.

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

## Licence

Kitsune is **free software** (GNU GPL version 3 or later, [LICENSE](LICENSE)); the **name and logo** are reserved ([MARQUE.md](https://github.com/{{DEPOT_SOURCE}}/blob/main/MARQUE.md)): a modified image must use another name and logo. Debian and the included tools keep their own licences; their sources are available from their projects (Debian: https://sources.debian.org).
