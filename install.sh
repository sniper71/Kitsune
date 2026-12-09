#!/usr/bin/env bash
# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# =====================================================================
#  Poste de travail OSINT — installation sur Debian 12/13 (amd64)
#  Usage : sudo bash install.sh [--avec-go] [--avec-ia] [--avec-qgis] [--sans-durcissement] [--sans-outils]
# =====================================================================
set -uo pipefail

usage() {
  cat <<'EOF'
sudo ./install.sh [options]
  --avec-go            installe aussi Go, puis compile subfinder, gau, waybackurls et mosint (plus long)
  --avec-ia            installe l'IA locale (Ollama + modèle qwen2.5:3b, ~2 Go) pour les résumés
  --avec-qgis          installe QGIS (cartographie avancée, ~1 Go)
  --sans-durcissement  ne touche pas au système (fuseau, nom d'hôte, MAC, IPv6, services)
  --sans-outils        n'installe que l'outil `enquete`, Firefox et le kill-switch
EOF
}

AVEC_GO=0; AVEC_IA=0; AVEC_QGIS=0; DURCIR=1; OUTILS=1
for arg in "$@"; do
  case "$arg" in
    --avec-go) AVEC_GO=1 ;;
    --avec-ia) AVEC_IA=1 ;;
    --avec-qgis) AVEC_QGIS=1 ;;
    --sans-durcissement) DURCIR=0 ;;
    --sans-outils) OUTILS=0 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Option inconnue : $arg"; usage; exit 1 ;;
  esac
done

[[ $EUID -eq 0 ]] || { echo "À lancer avec sudo : sudo ./install.sh"; exit 1; }
REAL_USER="${SUDO_USER:-}"
[[ -n "$REAL_USER" && "$REAL_USER" != root ]] || { echo "Lancez-le via sudo depuis votre compte utilisateur."; exit 1; }
REAL_HOME="$(getent passwd "$REAL_USER" | cut -d: -f6)"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST=/opt/kitsune
LOG=/var/log/kitsune-install.log
ECHECS=()

etape()   { printf '\n\033[1;31m==> %s\033[0m\n' "$*"; }
essayer() { local nom="$1"; shift
            if "$@" >>"$LOG" 2>&1; then printf '  \033[32mok\033[0m     %s\n' "$nom"
            else printf '  \033[31mÉCHEC\033[0m  %s (voir %s)\n' "$nom" "$LOG"; ECHECS+=("$nom"); fi; }
en_user() { sudo -u "$REAL_USER" -H env PATH="$REAL_HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" "$@"; }

: >"$LOG"
# shellcheck disable=SC1091
. /etc/os-release
[[ "${ID:-}" == debian ]] || echo "Attention : conçu pour Debian, système détecté : ${ID:-inconnu}."

# ---------------------------------------------------------------- dépôts
etape "Dépôts Debian (ajout de contrib pour torbrowser-launcher) et mise à jour"
if [[ -f /etc/apt/sources.list.d/debian.sources ]]; then
  sed -i -E '/^Components:/{/contrib/!s/$/ contrib/}' /etc/apt/sources.list.d/debian.sources
elif [[ -f /etc/apt/sources.list ]]; then
  sed -i -E '/^deb .*debian/{/contrib/!s/ main/ main contrib/}' /etc/apt/sources.list
fi
essayer "apt update" apt-get update

# ---------------------------------------------------------------- paquets
etape "Paquets système"
PAQUETS=(firefox-esr firejail nftables wireguard-tools openvpn curl wget jq git gnupg
         python3 python3-venv python3-pip pipx keepassxc libimage-exiftool-perl mat2
         whois dnsutils graphviz bash-completion libnotify-bin gocryptfs fuse3 xclip zenity weasyprint img2pdf openssl
         python3-pil python3-phonenumbers tor)
if [[ $OUTILS == 1 ]]; then
  PAQUETS+=(
    # navigation, anonymat
    torbrowser-launcher network-manager-openvpn-gnome torsocks proxychains4
    # notes, preuves, médias
    cherrytree flameshot vlc gimp ffmpeg imagemagick mediainfo poppler-utils
    tesseract-ocr tesseract-ocr-fra tesseract-ocr-eng zbar-tools httrack webhttrack
    # domaines et infrastructure (passif / semi-passif)
    dnstwist dnsrecon whatweb amass recon-ng theharvester
    # données
    sqlitebrowser csvkit ripgrep fd-find hashdeep jq xclip tree unzip p7zip-full
    # compilation (outils Python à dépendances natives, ex. SpiderFoot)
    build-essential python3-dev libxml2-dev libxslt1-dev libffi-dev libssl-dev
    # bureau
    x11-xserver-utils xdg-user-dirs)
fi
[[ $AVEC_GO == 1 ]] && PAQUETS+=(golang-go)
export DEBIAN_FRONTEND=noninteractive
# Paquets qui n'existent pas dans toutes les versions de Debian : leur absence n'est pas une erreur
OPTIONNELS=" theharvester recon-ng amass whatweb dnsrecon dnstwist webhttrack "
for p in "${PAQUETS[@]}"; do
  if [[ "$OPTIONNELS" == *" $p "* ]]; then
    if apt-get install -y "$p" >>"$LOG" 2>&1; then echo "  ok     apt:$p"
    else echo "  --     apt:$p (indisponible dans cette version de Debian, ignoré)"; fi
  else
    essayer "apt:$p" apt-get install -y "$p"
  fi
done

# ---------------------------------------------------------------- outil enquete
etape "Outil « enquete », guides et configuration Firefox"
mkdir -p "$DEST/outils"
# Version installée conservée : retour arrière possible avec « sudo kitsune-maj retour »
if [[ -f "$DEST/bin/enquete" ]]; then
  rm -rf /opt/kitsune.precedent && mkdir -p /opt/kitsune.precedent
  for d in bin distribution firefox formation guides lib reseau systeme tests ui; do [[ -d "$DEST/$d" ]] && cp -a "$DEST/$d" /opt/kitsune.precedent/; done
  for f in README.md README.en.md CHANGELOG.md LICENSE MARQUE.md preparer-image.sh publier.sh; do [[ -f "$DEST/$f" ]] && cp -a "$DEST/$f" /opt/kitsune.precedent/; done
fi
mkdir -p /etc/kitsune && echo "$SRC" >/etc/kitsune/source
for d in bin distribution firefox formation guides lib reseau systeme tests ui; do
  [[ -d "$SRC/$d" ]] || continue
  rm -rf "${DEST:?}/$d"; cp -r "$SRC/$d" "$DEST/"
done
for f in README.md README.en.md CHANGELOG.md LICENSE MARQUE.md preparer-image.sh publier.sh; do [[ -f "$SRC/$f" ]] && cp "$SRC/$f" "$DEST/"; done
[[ -f "$DEST/config.json" ]] || cp "$SRC/config.json" "$DEST/"
chmod 755 "$DEST/bin/enquete" "$DEST/bin/kitsune-ui" "$DEST/reseau/killswitch.sh" "$DEST/reseau/kitsune-netns" "$DEST/preparer-image.sh" "$DEST"/systeme/kitsune-*
[[ -f "$DEST/publier.sh" ]] && chmod 755 "$DEST/publier.sh"
chmod 644 "$DEST"/systeme/kitsune-prompt.sh
ln -sf "$DEST/bin/enquete" /usr/local/bin/enquete
ln -sf "$DEST/bin/kitsune-ui" /usr/local/bin/kitsune-ui
install -m755 "$DEST/systeme/kitsune-maj" /usr/local/sbin/kitsune-maj
install -m755 "$DEST/systeme/kitsune-vpn" /usr/local/sbin/kitsune-vpn
for b in kitsune-assistant kitsune-bureau kitsune-nouvelle kitsune-ouvrir kitsune-aide kitsune-capture kitsune-panique kitsune-note; do
  install -m755 "$DEST/systeme/$b" "/usr/local/bin/$b"
done
mkdir -p /etc/kitsune
echo "Kitsune — outil enquete $(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$DEST/bin/enquete") — installé le $(date -u +%F)" >/etc/kitsune/version

etape "Intégration au bureau et au terminal"
install -Dm644 "$DEST/systeme/kitsune-prompt.sh" /etc/kitsune/kitsune-prompt.sh
grep -q 'kitsune-prompt.sh' /etc/bash.bashrc || \
  printf '\n# Kitsune : enquête active et alerte VPN dans l'"'"'invite\n[ -r /etc/kitsune/kitsune-prompt.sh ] && . /etc/kitsune/kitsune-prompt.sh\n' >>/etc/bash.bashrc
install -Dm644 "$DEST/systeme/enquete-completion.bash" /usr/share/bash-completion/completions/enquete
for f in "$DEST"/systeme/menu/kitsune-*.desktop; do
  [[ "$f" == *autostart* ]] && continue
  install -Dm644 "$f" "/usr/share/applications/$(basename "$f")"
done
install -Dm644 "$DEST/systeme/menu/kitsune.directory" /usr/share/desktop-directories/kitsune.directory
install -Dm644 "$DEST/systeme/menu/kitsune.menu" /etc/xdg/menus/applications-merged/kitsune.menu
install -Dm644 "$DEST/systeme/menu/kitsune-assistant-autostart.desktop" /etc/xdg/autostart/kitsune-assistant.desktop
install -Dm644 "$DEST/systeme/menu/kitsune-bureau-autostart.desktop" /etc/xdg/autostart/kitsune-bureau.desktop
rm -f "$REAL_HOME/.config/kitsune/bureau-cree"   # raccourcis du bureau (re)créés à la prochaine session
# Enquêtes chiffrées : autorise « allow_other » pour que le bac à sable firejail accède au coffre déverrouillé
# (gocryptfs active alors les contrôles de droits : les autres comptes ne peuvent toujours pas lire les fichiers)
if [[ -f /etc/fuse.conf ]] && ! grep -q '^user_allow_other' /etc/fuse.conf; then
  sed -i 's/^#\s*user_allow_other/user_allow_other/' /etc/fuse.conf
  grep -q '^user_allow_other' /etc/fuse.conf || echo user_allow_other >>/etc/fuse.conf
fi
# Lecture de l'état du kill-switch sans mot de passe (pour `enquete diagnostic`)
echo 'ALL ALL=(root) NOPASSWD: /usr/local/sbin/kitsune-killswitch status' >/etc/sudoers.d/kitsune-killswitch
chmod 440 /etc/sudoers.d/kitsune-killswitch
visudo -cf /etc/sudoers.d/kitsune-killswitch >/dev/null || rm -f /etc/sudoers.d/kitsune-killswitch
ln -sf "$DEST/bin/enquete" /usr/local/bin/kitsune
# Veille horaire sur les pistes surveillées (session de l'utilisateur, VPN exigé)
install -Dm644 "$DEST/systeme/kitsune-surveillance.service" /etc/systemd/user/kitsune-surveillance.service
install -Dm644 "$DEST/systeme/kitsune-surveillance.timer" /etc/systemd/user/kitsune-surveillance.timer
systemctl --global enable kitsune-surveillance.timer >>"$LOG" 2>&1 || true
# Mise à jour hebdomadaire des outils (seulement si un VPN est actif ; journal : /var/log/kitsune-maj.log)
install -Dm644 "$DEST/systeme/kitsune-maj-outils.service" /etc/systemd/system/kitsune-maj-outils.service
install -Dm644 "$DEST/systeme/kitsune-maj-outils.timer" /etc/systemd/system/kitsune-maj-outils.timer
systemctl daemon-reload >>"$LOG" 2>&1 || true
systemctl enable kitsune-maj-outils.timer >>"$LOG" 2>&1 || true
echo "  ok     invite (enquête active / SANS VPN), complétion, menu « Kitsune », raccourcis du bureau, assistant"

# ---------------------------------------------------------------- identité visuelle
etape "Identité visuelle (fond d'écran, icône, écran de connexion)"
rm -rf "${DEST:?}/branding"; cp -r "$SRC/branding" "$DEST/"
FOND=/usr/share/backgrounds/kitsune/fond-ecran.png
if [[ -f "$DEST/branding/fond-ecran.png" ]]; then
  install -Dm644 "$DEST/branding/fond-ecran.png" "$FOND"
  # 1) fond par défaut du système (paquet desktop-base de Debian, utilisé par Xfce)
  if update-alternatives --list desktop-background >/dev/null 2>&1; then
    update-alternatives --install /usr/share/images/desktop-base/desktop-background desktop-background "$FOND" 90 >>"$LOG" 2>&1
    update-alternatives --set desktop-background "$FOND" >>"$LOG" 2>&1
  fi
  # 2) application à l'ouverture de session (tous écrans, une fois par compte)
  install -m755 "$DEST/systeme/kitsune-fond" /usr/local/bin/kitsune-fond
  install -Dm644 "$DEST/systeme/menu/kitsune-fond-autostart.desktop" /etc/xdg/autostart/kitsune-fond.desktop
  # 3) écran de connexion LightDM
  if [[ -d /etc/lightdm ]]; then
    mkdir -p /usr/share/lightdm/lightdm-gtk-greeter.conf.d
    {
      printf '[greeter]\nbackground=%s\n' "$FOND"
      printf 'theme-name=Adwaita-dark\n'
      [[ -f "$DEST/branding/avatar.png" ]] && printf 'default-user-image=/usr/share/pixmaps/kitsune-avatar.png\n'
    } >/usr/share/lightdm/lightdm-gtk-greeter.conf.d/90-kitsune.conf
  fi
  echo "  ok     fond d'écran : $FOND"
fi
if [[ -f "$DEST/branding/kitsune.svg" ]]; then
  install -Dm644 "$DEST/branding/kitsune.svg" /usr/share/icons/hicolor/scalable/apps/kitsune.svg
else
  rm -f /usr/share/icons/hicolor/scalable/apps/kitsune.svg   # ancienne icône provisoire
fi
if [[ -f "$DEST/branding/kitsune.png" ]]; then
  install -Dm644 "$DEST/branding/kitsune.png" /usr/share/icons/hicolor/512x512/apps/kitsune.png
  install -Dm644 "$DEST/branding/kitsune.png" /usr/share/pixmaps/kitsune.png
  echo "  ok     icône : kitsune.png"
fi
gtk-update-icon-cache -q /usr/share/icons/hicolor 2>/dev/null || true
# Avatar du renard : écran de connexion (comptes sans photo) et compte actuel
if [[ -f "$DEST/branding/avatar.png" ]]; then
  install -Dm644 "$DEST/branding/avatar.png" /usr/share/pixmaps/kitsune-avatar.png
  install -Dm644 "$DEST/branding/avatar.png" /var/lib/AccountsService/icons/"$REAL_USER"
  mkdir -p /var/lib/AccountsService/users
  if [[ -f /var/lib/AccountsService/users/"$REAL_USER" ]] && grep -q '^Icon=' /var/lib/AccountsService/users/"$REAL_USER"; then
    sed -i "s|^Icon=.*|Icon=/var/lib/AccountsService/icons/$REAL_USER|" /var/lib/AccountsService/users/"$REAL_USER"
  elif [[ -f /var/lib/AccountsService/users/"$REAL_USER" ]]; then
    sed -i "/^\[User\]/a Icon=/var/lib/AccountsService/icons/$REAL_USER" /var/lib/AccountsService/users/"$REAL_USER"
  else
    printf '[User]\nIcon=/var/lib/AccountsService/icons/%s\nSystemAccount=false\n' "$REAL_USER" >/var/lib/AccountsService/users/"$REAL_USER"
  fi
  install -m644 -o "$REAL_USER" "$DEST/branding/avatar.png" "$REAL_HOME/.face"
  install -Dm644 "$DEST/branding/avatar.png" /etc/skel/.face
  echo "  ok     avatar du renard (écran de connexion)"
fi
# Le fond sera (ré)appliqué à la prochaine ouverture de session
rm -f "$REAL_HOME/.config/kitsune/fond-applique"
install -Dm644 "$DEST/firefox/policies.json" /etc/firefox/policies/policies.json
[[ -d /usr/lib/firefox-esr ]] && install -Dm644 "$DEST/firefox/policies.json" /usr/lib/firefox-esr/distribution/policies.json
en_user mkdir -p "$REAL_HOME/Enquetes"
echo "  ok     enquete → /usr/local/bin/enquete ; enquêtes dans $REAL_HOME/Enquetes"

# ---------------------------------------------------------------- outils OSINT
if [[ $OUTILS == 1 ]]; then
  etape "Outils OSINT Python (pipx, pour $REAL_USER)"
  en_user pipx ensurepath >>"$LOG" 2>&1 || true
  PIPX=(
    sherlock-project maigret socialscan social-analyzer   # pseudos
    holehe h8mail ghunt                                   # e-mails
    ignorant                                              # téléphones
    instaloader toutatis gallery-dl yt-dlp                # réseaux sociaux, médias
    whisper-ctranslate2                                   # transcription locale audio/vidéo
    crosslinked                                           # employés d'une organisation (moteurs de recherche)
    waybackpy waymore                                     # archives du web
    shodan censys                                         # infrastructure (clé API)
    name-that-hash                                        # identification de hachages
  )
  for t in "${PIPX[@]}"; do essayer "pipx:$t" en_user pipx install --force "$t"; done
  command -v dnstwist >/dev/null || essayer "pipx:dnstwist" en_user pipx install --force dnstwist
  # theHarvester exige un Python plus récent que celui de Debian : uv installe un Python
  # dédié (sans toucher au système), sauf si le paquet Debian est disponible.
  # shodan a besoin de setuptools (pkg_resources), absent des environnements Python 3.12+
  essayer "pipx:shodan (setuptools)" en_user pipx inject --force shodan "setuptools<81"
  # Traduction hors ligne : version « processeur » de PyTorch si une dépendance l'exige (évite ~2 Go de CUDA)
  essayer "pipx:argostranslate" en_user pipx install --force \
    --pip-args="--extra-index-url https://download.pytorch.org/whl/cpu" argostranslate
  if ! command -v theHarvester >/dev/null && ! command -v theharvester >/dev/null; then
    essayer "pipx:uv" en_user pipx install --force uv
    essayer "theHarvester (uv, Python 3.14)" en_user uv tool install --force --python 3.14 \
      "git+https://github.com/laramies/theHarvester.git"
  fi

  etape "Binaires GitHub (PhoneInfoga, subfinder, gau, amass, waybackurls), empreintes vérifiées"
  install -m755 "$DEST/systeme/kitsune-binaires" /usr/local/sbin/kitsune-binaires
  /usr/local/sbin/kitsune-binaires 2>&1 | tee -a "$LOG" | grep -E "ok|ÉCHEC|--" || true

  etape "Outils depuis GitHub (Blackbird, metagoofil)"
  outil_git() {  # nom dépôt script
    local nom="$1" depot="$2" script="$3" dir="$DEST/outils/$1"
    rm -rf "$dir" && git clone -q --depth 1 "https://github.com/$depot.git" "$dir" &&
      python3 -m venv "$dir/.venv" && "$dir/.venv/bin/pip" install -q -U pip &&
      { [[ ! -f "$dir/requirements.txt" ]] || "$dir/.venv/bin/pip" install -q -r "$dir/requirements.txt"; } &&
      printf '#!/bin/sh\ncd "%s" && exec "%s/.venv/bin/python" "%s/%s" "$@"\n' "$dir" "$dir" "$dir" "$script" >/usr/local/bin/"$nom" &&
      chmod 755 /usr/local/bin/"$nom" && chown -R "$REAL_USER" "$dir"
  }
  essayer blackbird outil_git blackbird p1ngul1n0/blackbird blackbird.py
  essayer metagoofil outil_git metagoofil opsdisk/metagoofil metagoofil.py

  etape "Dangerzone (version sûre des documents, dépôt officiel Freedom of the Press)"
  if ! command -v dangerzone-cli >/dev/null; then
    essayer dangerzone bash -c 'set -e
      apt-get install -y -q gpg ca-certificates >/dev/null
      mkdir -p /etc/apt/keyrings
      CLE=/etc/apt/keyrings/fpf-apt-tools-archive-keyring.gpg; rm -f "$CLE"
      # Format « gnupg-ring » (et non keybox) : seul format lu par sqv, le vérificateur d apt depuis Debian 13
      t=$(mktemp -d)
      gpg -q --keyserver hkps://keys.openpgp.org --no-default-keyring --no-permission-warning --homedir "$t" \
          --keyring "gnupg-ring:$CLE" --recv-keys DE28AB241FA48260FAC9B8BAA7C9B38522604281
      gpg -q --homedir "$t" --no-default-keyring --keyring "gnupg-ring:$CLE" --with-colons --fingerprint \
        | grep -q "^fpr:::::::::DE28AB241FA48260FAC9B8BAA7C9B38522604281:" || { echo "empreinte de clé inattendue"; exit 1; }
      rm -rf "$t"; chmod 644 "$CLE"
      . /etc/os-release
      echo "deb [signed-by=$CLE] https://packages.freedom.press/apt-tools-prod ${VERSION_CODENAME} main" \
        >/etc/apt/sources.list.d/fpf-apt-tools.list
      apt-get update -q >/dev/null && apt-get install -y -q dangerzone >/dev/null'
    command -v dangerzone-cli >/dev/null || { rm -f /etc/apt/sources.list.d/fpf-apt-tools.list; echo "  --     Dangerzone indisponible : repli « PDF uniquement » utilisé par enquete securiser"; }
  fi

  etape "Java (OpenRefine) et lanceurs de Gephi / OpenRefine"
  essayer "apt:default-jre" apt-get install -y -q default-jre
  printf '#!/bin/sh\nexec /opt/kitsune/outils/gephi/bin/gephi "$@"\n' >/usr/local/bin/gephi
  printf '#!/bin/sh\n# OpenRefine : serveur local (127.0.0.1:3333), ses projets restent sur la machine\nexec /opt/kitsune/outils/openrefine/refine -i 127.0.0.1 "$@"\n' >/usr/local/bin/openrefine
  chmod 755 /usr/local/bin/gephi /usr/local/bin/openrefine
  if [[ $AVEC_QGIS == 1 ]]; then
    etape "QGIS (cartographie)"
    essayer "apt:qgis" apt-get install -y -q qgis
  fi

  if [[ $AVEC_IA == 1 ]]; then
    etape "IA locale (Ollama, écoute sur 127.0.0.1 uniquement) + modèle de résumé"
    if ! command -v ollama >/dev/null; then
      apt-get install -y -q zstd >/dev/null
      essayer ollama bash -c 'curl -fsSL https://ollama.com/install.sh | sh'
    fi
    if command -v ollama >/dev/null; then
      systemctl enable --now ollama >>"$LOG" 2>&1 || true
      sleep 3
      essayer "modèle qwen2.5:3b" ollama pull qwen2.5:3b
    fi
  fi

  etape "SpiderFoot"
  essayer spiderfoot bash -c "set -e; rm -rf '$DEST/outils/spiderfoot'
    git clone --depth 1 https://github.com/smicallef/spiderfoot.git '$DEST/outils/spiderfoot'
    python3 -m venv '$DEST/outils/spiderfoot/.venv'
    '$DEST/outils/spiderfoot/.venv/bin/pip' install -q -U pip wheel
    if ! '$DEST/outils/spiderfoot/.venv/bin/pip' install -q -r '$DEST/outils/spiderfoot/requirements.txt'; then
      # versions épinglées trop anciennes pour le Python de Debian : on prend les versions récentes
      sed -E 's/[<>=~!].*$//' '$DEST/outils/spiderfoot/requirements.txt' > /tmp/sf-req.txt
      '$DEST/outils/spiderfoot/.venv/bin/pip' install -q -r /tmp/sf-req.txt
    fi"
  cat >/usr/local/bin/spiderfoot <<EOF
#!/bin/sh
cd "$DEST/outils/spiderfoot" && exec "$DEST/outils/spiderfoot/.venv/bin/python" sf.py "\$@"
EOF
  chmod 755 /usr/local/bin/spiderfoot
  chown -R "$REAL_USER" "$DEST/outils/spiderfoot" 2>/dev/null || true

  if [[ $AVEC_GO == 1 ]]; then
    etape "Outils Go"
    essayer subfinder env GOBIN=/usr/local/bin go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
    essayer gau env GOBIN=/usr/local/bin go install github.com/lc/gau/v2/cmd/gau@latest
    essayer waybackurls env GOBIN=/usr/local/bin go install github.com/tomnomnom/waybackurls@latest
    # mosint (e-mails) : compilé depuis les sources ; il exige un fichier ~/.mosint.yaml (clés des services)
    essayer mosint env GOBIN=/usr/local/bin go install github.com/alpkeskin/mosint/v3/cmd/mosint@latest
  fi
fi

# ---------------------------------------------------------------- kill-switch
etape "Kill-switch VPN (installé, NON activé)"
install -Dm755 "$DEST/reseau/killswitch.sh" /usr/local/sbin/kitsune-killswitch
# VPN isolé par enquête (expérimental) : utilitaire root, appelé sans mot de passe pour monter/contrôler/démonter seulement
install -Dm755 "$DEST/reseau/kitsune-netns" /usr/local/sbin/kitsune-netns
install -d -m 755 /etc/kitsune/vpn-isoles
printf '%s ALL=(root) NOPASSWD: /usr/local/sbin/kitsune-netns monter *, /usr/local/sbin/kitsune-netns etat *, /usr/local/sbin/kitsune-netns demonter *, /usr/local/sbin/kitsune-netns liste\n' \
  "$REAL_USER" >/etc/sudoers.d/kitsune-netns
chmod 440 /etc/sudoers.d/kitsune-netns
visudo -cf /etc/sudoers.d/kitsune-netns >/dev/null || rm -f /etc/sudoers.d/kitsune-netns
# Tor (sortie Tor par enquête) : installé mais jamais démarré au boot — Kitsune le lance à l'ouverture d'une
# session « sortie Tor » (donc VPN déjà vérifié) et l'arrête à la fermeture.
if systemctl list-unit-files tor.service >/dev/null 2>&1; then
  systemctl disable --now tor.service >/dev/null 2>&1 || true
  printf '%s ALL=(root) NOPASSWD: /usr/bin/systemctl start tor, /usr/bin/systemctl stop tor\n' "$REAL_USER" >/etc/sudoers.d/kitsune-tor
  chmod 440 /etc/sudoers.d/kitsune-tor
  visudo -cf /etc/sudoers.d/kitsune-tor >/dev/null || rm -f /etc/sudoers.d/kitsune-tor
fi
[[ -f /etc/kitsune/killswitch.conf ]] || install -Dm600 "$DEST/reseau/killswitch.conf.exemple" /etc/kitsune/killswitch.conf
install -Dm644 "$DEST/reseau/kitsune-killswitch.service" /etc/systemd/system/kitsune-killswitch.service
systemctl daemon-reload >>"$LOG" 2>&1 || true
echo "  ok     configurez /etc/kitsune/killswitch.conf puis : sudo kitsune-killswitch on"

# ---------------------------------------------------------------- durcissement
if [[ $DURCIR == 1 ]]; then
  etape "Durcissement / neutralisation du système"
  essayer "fuseau UTC" timedatectl set-timezone UTC
  essayer "nom d'hôte générique" bash -c 'hostnamectl set-hostname workstation &&
    sed -i -E "s/^127\.0\.1\.1.*/127.0.1.1\tworkstation/" /etc/hosts'
  mkdir -p /etc/NetworkManager/conf.d
  # Machine virtuelle : la carte réseau virtuelle doit utiliser SA MAC d origine (« permanent ») (le NAT de VirtualBox ne répond qu'à elle :
  # une MAC aléatoire empêche d'obtenir une adresse IPv4). Derrière le NAT, la MAC de la VM n'est de toute façon
  # jamais visible à l'extérieur. Machine physique : MAC aléatoire en Wi-Fi, stable par réseau en filaire.
  if systemd-detect-virt -q 2>/dev/null; then MAC_FILAIRE=permanent; else MAC_FILAIRE=stable; fi
  cat >/etc/NetworkManager/conf.d/90-kitsune-mac.conf <<EOF
[device]
wifi.scan-rand-mac-address=yes

[connection]
wifi.cloned-mac-address=random
ethernet.cloned-mac-address=$MAC_FILAIRE
EOF
  # Les connexions existantes reprennent ce réglage (les versions précédentes imposaient « random » partout)
  while IFS=: read -r nom type; do
    case "$type" in
      *ethernet) nmcli connection modify "$nom" ethernet.cloned-mac-address "$MAC_FILAIRE" ipv6.method disabled >>"$LOG" 2>&1 || true ;;
      *wireless) nmcli connection modify "$nom" ipv6.method disabled >>"$LOG" 2>&1 || true ;;
    esac
  done < <(nmcli -t -f NAME,TYPE connection show 2>/dev/null)
  echo "  ok     adresses MAC : Wi-Fi aléatoire, filaire $MAC_FILAIRE ; IPv6 désactivé dans NetworkManager"
  cat >/etc/sysctl.d/90-kitsune.conf <<'EOF'
# IPv6 désactivé : évite les fuites hors tunnel VPN IPv4
net.ipv6.conf.all.disable_ipv6 = 1
net.ipv6.conf.default.disable_ipv6 = 1
net.ipv6.conf.lo.disable_ipv6 = 1
kernel.dmesg_restrict = 1
EOF
  essayer "sysctl" sysctl --system
  # NetworkManager réactive l'IPv6 malgré sysctl : on le coupe aussi au démarrage du noyau (effectif au prochain redémarrage)
  if [[ -f /etc/default/grub ]] && ! grep -q 'ipv6.disable=1' /etc/default/grub; then
    sed -i -E 's/^(GRUB_CMDLINE_LINUX_DEFAULT="[^"]*)"/\1 ipv6.disable=1"/' /etc/default/grub
    essayer "IPv6 coupé au démarrage (GRUB)" update-grub
  fi
  for s in avahi-daemon cups cups-browsed bluetooth; do
    systemctl list-unit-files "$s.service" >/dev/null 2>&1 && essayer "désactivation $s" systemctl disable --now "$s"
  done
fi

# ---------------------------------------------------------------- bilan
etape "Santé des outils"
en_user env HOME="$REAL_HOME" enquete outils | tail -3 || true

etape "Terminé"
if ((${#ECHECS[@]})); then
  echo "Éléments en échec (${#ECHECS[@]}) — détail dans $LOG :"
  printf '   - %s\n' "${ECHECS[@]}"
fi
cat <<EOF

Prochaines étapes :
  1. Redémarrez : l'assistant de premier démarrage s'ouvre (mot de passe, VPN,
     kill-switch, mise à jour, diagnostic). Relançable : kitsune-assistant
  2. Pour distribuer une image : sudo /opt/kitsune/preparer-image.sh (juste avant l'export)
  3. Pour votre propre usage : prenez un SNAPSHOT de la VM « propre ».
  4. Découvrir l'outil : enquete demo   puis   enquete guide methodologie
EOF
