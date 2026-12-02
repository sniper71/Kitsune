#!/usr/bin/env bash
# =====================================================================
#  Poste de travail OSINT — installation sur Debian 12/13 (amd64)
#  Usage : sudo ./install.sh [--avec-go] [--sans-durcissement] [--sans-outils]
# =====================================================================
set -uo pipefail

usage() {
  cat <<'EOF'
sudo ./install.sh [options]
  --avec-go            installe aussi Go + subfinder (plus long)
  --sans-durcissement  ne touche pas au système (fuseau, nom d'hôte, MAC, IPv6, services)
  --sans-outils        n'installe que l'outil `enquete`, Firefox et le kill-switch
EOF
}

AVEC_GO=0; DURCIR=1; OUTILS=1
for arg in "$@"; do
  case "$arg" in
    --avec-go) AVEC_GO=1 ;;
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
         whois dnsutils graphviz bash-completion)
if [[ $OUTILS == 1 ]]; then
  PAQUETS+=(torbrowser-launcher network-manager-openvpn-gnome cherrytree ffmpeg imagemagick
            sqlitebrowser xclip tree unzip p7zip-full)
fi
[[ $AVEC_GO == 1 ]] && PAQUETS+=(golang-go)
export DEBIAN_FRONTEND=noninteractive
for p in "${PAQUETS[@]}"; do essayer "apt:$p" apt-get install -y "$p"; done

# ---------------------------------------------------------------- outil enquete
etape "Outil « enquete », guides et configuration Firefox"
mkdir -p "$DEST/outils"
for d in bin firefox guides reseau systeme; do rm -rf "${DEST:?}/$d"; cp -r "$SRC/$d" "$DEST/"; done
cp "$SRC/README.md" "$SRC/preparer-image.sh" "$DEST/"
[[ -f "$DEST/config.json" ]] || cp "$SRC/config.json" "$DEST/"
chmod 755 "$DEST/bin/enquete" "$DEST/reseau/killswitch.sh" "$DEST/preparer-image.sh" \
          "$DEST/systeme/kitsune-maj" "$DEST/systeme/kitsune-assistant"
ln -sf "$DEST/bin/enquete" /usr/local/bin/enquete
install -m755 "$DEST/systeme/kitsune-maj" /usr/local/sbin/kitsune-maj
install -m755 "$DEST/systeme/kitsune-assistant" /usr/local/bin/kitsune-assistant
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
# Lecture de l'état du kill-switch sans mot de passe (pour `enquete diagnostic`)
echo 'ALL ALL=(root) NOPASSWD: /usr/local/sbin/kitsune-killswitch status' >/etc/sudoers.d/kitsune-killswitch
chmod 440 /etc/sudoers.d/kitsune-killswitch
visudo -cf /etc/sudoers.d/kitsune-killswitch >/dev/null || rm -f /etc/sudoers.d/kitsune-killswitch
ln -sf "$DEST/bin/enquete" /usr/local/bin/kitsune
echo "  ok     invite (enquête active / SANS VPN), complétion, menu « Kitsune », assistant au premier démarrage"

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
    printf '[greeter]\nbackground=%s\n' "$FOND" >/usr/share/lightdm/lightdm-gtk-greeter.conf.d/90-kitsune.conf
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
[[ -n "${SUDO_USER:-}" ]] && en_user env DISPLAY="${DISPLAY:-}" kitsune-fond >/dev/null 2>&1 || true
install -Dm644 "$DEST/firefox/policies.json" /etc/firefox/policies/policies.json
[[ -d /usr/lib/firefox-esr ]] && install -Dm644 "$DEST/firefox/policies.json" /usr/lib/firefox-esr/distribution/policies.json
en_user mkdir -p "$REAL_HOME/Enquetes"
echo "  ok     enquete → /usr/local/bin/enquete ; enquêtes dans $REAL_HOME/Enquetes"

# ---------------------------------------------------------------- outils OSINT
if [[ $OUTILS == 1 ]]; then
  etape "Outils OSINT Python (pipx, pour $REAL_USER)"
  en_user pipx ensurepath >>"$LOG" 2>&1 || true
  PIPX=(sherlock-project maigret holehe h8mail socialscan waybackpy ghunt yt-dlp
        "git+https://github.com/laramies/theHarvester.git")
  for t in "${PIPX[@]}"; do essayer "pipx:${t##*/}" en_user pipx install --force "$t"; done

  etape "PhoneInfoga"
  essayer phoneinfoga bash -c 'set -e; t=$(mktemp -d)
    curl -fsSL -o "$t/p.tgz" https://github.com/sundowndev/phoneinfoga/releases/latest/download/phoneinfoga_Linux_x86_64.tar.gz
    tar -xzf "$t/p.tgz" -C "$t"; install -m755 "$t/phoneinfoga" /usr/local/bin/phoneinfoga; rm -rf "$t"'

  etape "SpiderFoot"
  essayer spiderfoot bash -c "set -e; rm -rf '$DEST/outils/spiderfoot'
    git clone --depth 1 https://github.com/smicallef/spiderfoot.git '$DEST/outils/spiderfoot'
    python3 -m venv '$DEST/outils/spiderfoot/.venv'
    '$DEST/outils/spiderfoot/.venv/bin/pip' install -q -r '$DEST/outils/spiderfoot/requirements.txt'"
  cat >/usr/local/bin/spiderfoot <<EOF
#!/bin/sh
cd "$DEST/outils/spiderfoot" && exec "$DEST/outils/spiderfoot/.venv/bin/python" sf.py "\$@"
EOF
  chmod 755 /usr/local/bin/spiderfoot
  chown -R "$REAL_USER" "$DEST/outils/spiderfoot" 2>/dev/null || true

  if [[ $AVEC_GO == 1 ]]; then
    etape "Outils Go"
    essayer subfinder env GOBIN=/usr/local/bin go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
  fi
fi

# ---------------------------------------------------------------- kill-switch
etape "Kill-switch VPN (installé, NON activé)"
install -Dm755 "$DEST/reseau/killswitch.sh" /usr/local/sbin/kitsune-killswitch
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
  cat >/etc/NetworkManager/conf.d/90-kitsune-mac.conf <<'EOF'
[device]
wifi.scan-rand-mac-address=yes

[connection]
wifi.cloned-mac-address=random
ethernet.cloned-mac-address=random
EOF
  echo "  ok     adresses MAC aléatoires (NetworkManager)"
  cat >/etc/sysctl.d/90-kitsune.conf <<'EOF'
# IPv6 désactivé : évite les fuites hors tunnel VPN IPv4
net.ipv6.conf.all.disable_ipv6 = 1
net.ipv6.conf.default.disable_ipv6 = 1
net.ipv6.conf.lo.disable_ipv6 = 1
kernel.dmesg_restrict = 1
EOF
  essayer "sysctl" sysctl --system
  for s in avahi-daemon cups cups-browsed bluetooth; do
    systemctl list-unit-files "$s.service" >/dev/null 2>&1 && essayer "désactivation $s" systemctl disable --now "$s"
  done
fi

# ---------------------------------------------------------------- bilan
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
