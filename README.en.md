# 🦊 Kitsune — source repository

> In Japanese folklore, the kitsune is a fox spirit that changes its appearance and grows a new tail with each stage of its wisdom.
> Here, the disguises are your **personas** and each tail is a **compartmentalised investigation**.

Kitsune is an OSINT workstation: a Debian system where every investigation has its own browser, persona, VPN exit, log and evidence register, with safeguards against the classic mistakes and tools that collect, file, link and produce the report.

**This repository is for building Kitsune from Debian 13**, then producing the distributed image.
To simply **use** Kitsune, download the ready-to-import image from the distribution repository [**Kitsune-image**](https://github.com/sniper71/Kitsune-image).

🇫🇷 [Version française](README.md) · 📦 [What Kitsune contains](distribution/CONTENU.md) (French) · ⌨️ [All commands](guides/commandes.md) (French) · 📘 [User guide](guides/guide-utilisateur.en.html) · 📝 [Changelog](CHANGELOG.md)

Commands, folders and terminal messages are in French (`enquete` = investigation, `preuve` = evidence, `piste` = lead). The graphical interface can be switched to English (beta).

## Two repositories

| Repository | For | Contents |
|---|---|---|
| **Kitsune** (this one) | people who build or develop the tool | code, installation and image-building scripts, guides, exercises, tests |
| **Kitsune-image** | users | the `.ova` image in *Releases*, its instructions (download, verification, first boot), the list of contents and the changelog |

The distribution repository is not written by hand: `publier.sh` fills it from the templates in [`distribution/`](distribution/) at each release.

```
fresh Debian 13 ──install.sh──▶ Kitsune VM ──preparer-image.sh──▶ cleaned VM ──export──▶ kitsune.ova ──publier.sh──▶ Kitsune-image
                                    ▲                                                                                (Releases + README)
                     git pull + install.sh (update)
```

## 1. Prepare the Debian machine

1. Create a virtual machine (VirtualBox recommended; VMware or KVM work): **4 GB** RAM (8 GB for local AI), **40 GB** disk, 2+ CPUs.
2. Install **Debian 13** from the *netinst* ISO:
   - desktop: **XFCE** only; untick « SSH server »;
   - partitioning: **« Guided – use entire disk and set up encrypted LVM »**. If you will distribute the image, choose a passphrase you will publish (`publier.sh --phrase-disque`): the first-boot assistant offers every user to change it;
   - user account: **`osint`** (a generic name, never yours).
3. In the VM settings, **disable** shared clipboard, drag-and-drop and shared folders. These settings travel with the exported image.

## 2. Install Kitsune

In the VM, as `osint`:

```bash
sudo apt install -y git
git clone https://github.com/sniper71/Kitsune.git ~/Kitsune
cd ~/Kitsune && sudo bash install.sh
sudo reboot
```

Allow 30 to 60 minutes. Options: `--avec-ia` (local AI, ~2 GB), `--avec-qgis` (QGIS), `--avec-go` (Go toolchain, mosint), `--sans-durcissement` (do not touch time zone, hostname, MAC, IPv6, services), `--sans-outils` (only `enquete`, Firefox and the kill-switch).

`install.sh` installs Debian packages, isolated Python tools (pipx), binaries downloaded from their official releases and **checked against SHA-256**, hardened Firefox and investigation profiles, firejail, Tor (never started at boot), nftables kill-switch, IPv6 off, MAC address policy, desktop and menus, scheduled tasks (watch, weekly tool updates over VPN), everything into `/opt/kitsune` (previous version kept in `/opt/kitsune.precedent`), and records the source repository in `/etc/kitsune/source`.

On reboot, the **first-boot assistant** opens: password, WireGuard VPN, kill-switch, update, diagnostic, demo.

## 3. Check the built machine

```bash
enquete version         # installed version
enquete diagnostic      # anonymity: VPN, IP, DNS, IPv6, kill-switch, firejail…
enquete outils          # tool health (optional tools not installed show in grey)
enquete demo            # complete sample investigation
bash ~/Kitsune/tests/essai.sh   # end-to-end test, offline (20 steps)
```

## 4. Update a built machine

```bash
cd ~/Kitsune && git pull && sudo bash install.sh
```
Or from the interface (« new version » banner): `sudo kitsune-maj kitsune`. Roll back: `sudo kitsune-maj retour`. Tools update themselves weekly when a VPN is up (`sudo kitsune-maj` to force).

## 5. Build the image (OVA)

On an installed, updated and tested VM:

```bash
unset HISTFILE
sudo /opt/kitsune/preparer-image.sh --simulation # see what would be done
sudo /opt/kitsune/preparer-image.sh              # for real (confirmation at each step)
```

The script removes everything personal or machine-specific: VPNs and WireGuard keys, Wi-Fi, investigations (including encrypted vaults), personas, API keys, report signing key, downloads, KeePassXC databases, histories, caches, browser profiles, keyrings, SSH and GPG keys, logs, DHCP leases, `machine-id`, SSH host keys, your full name and the root password. The account password is reset to `osint` (`--mdp` to change it), the first-boot assistant is re-armed, free space and swap are zeroed, and a final check lists what remains.

Then **shut down** the VM (do not reboot) and export it: VirtualBox, *File → Export Appliance*, OVF 2.0, MAC policy « strip all ».

## 6. Publish to the distribution repository

Once, create the distribution repository ([`gh`](https://cli.github.com) logged in):

```bash
gh repo create sniper71/Kitsune-image --public --description "Kitsune: ready-to-use OSINT image"
```

Then, for each release:

```bash
./publier.sh kitsune.ova --phrase-disque "PASSPHRASE"             # prepares everything in dist/kitsune-VERSION/
./publier.sh kitsune.ova --phrase-disque "PASSPHRASE" --envoyer   # … and publishes
```

`publier.sh` splits the image into 1900 MiB parts if needed (GitHub's 2 GiB per-file limit), computes `SHA256SUMS` and **signs them with your personal GnuPG key** (public key attached), writes release notes from `CHANGELOG.md`, and produces `depot-image/` (README fr/en, CONTENU, CHANGELOG of the distribution repository, filled from `distribution/`). With `--envoyer` it pushes those files to the distribution repository and creates release `vX.Y` with the image. Default repository name: `<source repository>-image`; otherwise `--depot-image OWNER/NAME`.

Image hosted elsewhere (archive.org…, no size limit): `./publier.sh kitsune.ova --lien-image https://archive.org/details/…` — the README points to that link and the GitHub release only holds the checksums and signature, which remain the reference.

Rebuild the image regularly: OSINT tools break when websites change. Between images, users receive new Kitsune versions through the built-in update.

## Developing Kitsune

- **Version**: `VERSION` at the top of `bin/enquete`, plus a section in `CHANGELOG.md` (used for the release notes).
- **Code**: `bin/enquete` loads, in order and into one namespace, the thematic files of `lib/enquete/` (`00-socle.py` … `23-methode.py`); `VERSION` stays at the top of `bin/enquete`.
- **Tests**: `bash tests/essai.sh` before every push (commands, then the interface through `tests/interface.py` when Playwright is installed); GitHub Actions runs it on each push.
- **Diagnosis** on a real machine: `enquete autotest` and `enquete erreurs --detail` (no IP address or home folder).
- **Documentation**: user guide in French and English (`guides/guide-utilisateur*.html`), method guides (`guides/*.md`), catalogue `distribution/CONTENU.md`, command reference `guides/commandes.md`.
- **Website** (GitHub Pages, `docs/`): run `bash docs/maj-site.sh` after changing a guide (the test fails otherwise). Enable it in *Settings → Pages*, branch `main`, folder `/docs`.

| Path | Contents |
|---|---|
| `install.sh` · `preparer-image.sh` · `publier.sh` | install on Debian 13 · clean before export · publish an OVA |
| `distribution/` | templates of the distribution repository files |
| `bin/enquete` · `lib/enquete/` · `bin/kitsune-ui` · `ui/index.html` | command-line tool and its 24 thematic files · local web interface |
| `firefox/` | browser hardening, dashboard; `capture/`: automatic capture extension |
| `reseau/` | nftables kill-switch, isolated VPN (`kitsune-netns`) |
| `systeme/` | assistant, updates, VPN (`kitsune-vpn`: kill-switch entries), panic, capture, quick note, timers, menus, completion |
| `guides/` · `formation/` | guides (French; user guide also in English) · training exercises |
| `docs/` · `tests/` · `branding/` | website · end-to-end test · wallpaper, logo |

## Limits

Kitsune reduces mistakes; it does not make you anonymous on its own. A VM does not protect against a compromised host, a VPN provider sees your traffic, and a persona can be burnt by its own behaviour. Read `guides/opsec.md` (French) and the « Golden rules » of the user guide. Use it only within a legitimate, lawful framework: OSINT is limited to public information, without intrusion or interaction with the target. The detailed list of limits is in the [French README](README.md#limites-à-connaître).

## Licence

Kitsune is **free software** under the **GNU GPL version 3 or later** ([LICENSE](LICENSE)): you may use, study, modify and redistribute it, provided any distributed version stays under the GPL with its source code.
The **"Kitsune" name and logo** are reserved ([MARQUE.md](MARQUE.md)): a modified version must use another name and logo and may not present itself as official.
Contributions (code, texts, translations) are accepted under the same licence. Third-party software installed by Kitsune keeps its own licence.

Kitsune is meant for **lawful and ethical** open-source research: using it to harass, stalk or harm anyone goes against everything it was built for.
