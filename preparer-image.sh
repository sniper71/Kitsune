#!/usr/bin/env bash
# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# =====================================================================
#  Kitsune — préparation de la VM avant export en image (OVA)
#
#  Retire tout ce qui est personnel ou propre à CETTE machine :
#  VPN et clés, Wi-Fi, enquêtes, historiques, caches, profils navigateur,
#  journaux, identifiant machine, clés SSH, mot de passe du constructeur…
#  puis remplit l'espace libre de zéros pour une image compacte.
#
#  Usage : sudo ./preparer-image.sh [options]
#    --utilisateur NOM   compte livré dans l'image (défaut : celui qui lance sudo)
#    --mdp MOTDEPASSE    mot de passe livré (défaut : osint)
#    --oui               ne pas demander de confirmation (DANGEREUX)
#    --sans-zero         ne pas remplir l'espace libre ni le swap de zéros
#    --eteindre          éteindre la VM à la fin
#    --simulation        n'effectue RIEN : affiche ce qui serait fait
#
#  CONSEIL : avant de le lancer, tapez  unset HISTFILE  dans ce terminal,
#  pour que cette session ne laisse pas d'historique dans l'image.
# =====================================================================
set -uo pipefail

UTIL="${SUDO_USER:-}"; MDP="osint"; OUI=0; ZERO=1; ETEINDRE=0; SIMU=0
while (($#)); do
  case "$1" in
    --utilisateur) UTIL="${2:-}"; shift ;;
    --mdp) MDP="${2:-}"; shift ;;
    --oui) OUI=1 ;;
    --sans-zero) ZERO=0 ;;
    --eteindre) ETEINDRE=1 ;;
    --simulation) SIMU=1; OUI=1; ZERO=0 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "Option inconnue : $1"; exit 1 ;;
  esac
  shift
done

[[ $EUID -eq 0 ]] || { echo "À lancer avec sudo (même en --simulation, pour pouvoir tout lire)."; exit 1; }
[[ -n "$UTIL" && "$UTIL" != root ]] || { echo "Précisez --utilisateur NOM (le compte livré dans l'image)."; exit 1; }
H="$(getent passwd "$UTIL" | cut -d: -f6)"
[[ -n "$H" && -d "$H" && "$H" != "/" && "$H" != "/root" ]] || { echo "Dossier personnel de $UTIL introuvable."; exit 1; }
[[ -n "$MDP" ]] || { echo "Mot de passe vide refusé."; exit 1; }

ALERTES=()
titre()     { printf '\n\033[1;31m━━ %s ━━\033[0m\n' "$*"; }
fait()      { printf '  \033[32m✓\033[0m %s\n' "$*"; }
alerte()    { printf '  \033[33m!\033[0m %s\n' "$*"; ALERTES+=("$*"); }
# act : exécute une commande, ou l'affiche seulement en mode simulation
exec 3>&1   # sortie d'affichage, insensible aux redirections des commandes
act()       { if ((SIMU)); then printf '  \033[35m(simulation)\033[0m %s\n' "$*" >&3; else "$@"; fi; }
confirmer() { ((OUI)) && return 0; local r; read -r -p "  $1 [o/N] " r; [[ "$r" =~ ^[oOyY] ]]; }

# Suppression bornée : refuse tout chemin hors des zones prévues.
suppr() {
  local p
  for p in "$@"; do
    case "$p" in
      "$H"/?*|/root/?*|/var/?*|/tmp/?*|/etc/wireguard/?*|/etc/openvpn/client/?*|/etc/kitsune/vpn-isoles/?*|/etc/ssh/ssh_host_*|/opt/kitsune/outils/?*) ;;
      *) alerte "suppression refusée (hors zone) : $p"; continue ;;
    esac
    [[ -e "$p" || -L "$p" ]] || continue
    if ((SIMU)); then printf '  \033[35m(simulation)\033[0m supprimerait : %s\n' "$p"; continue; fi
    rm -rf --one-file-system -- "$p" && fait "supprimé : ${p/#$H/\~}"
  done
}

cat <<EOF

  ╔══════════════════════════════════════════════════════════════╗
  ║   PRÉPARATION DE L'IMAGE — opération DESTRUCTIVE             ║
  ╚══════════════════════════════════════════════════════════════╝
  Compte livré : $UTIL ($H)   ·   mot de passe livré : $MDP

  Seront supprimés : VPN et clés, Wi-Fi enregistrés, enquêtes, historiques,
  caches, profils navigateur, trousseaux, journaux, identifiants machine.
  Faites un SNAPSHOT avant si vous voulez pouvoir revenir en arrière.
EOF
[[ -n "${HISTFILE:-}" ]] && echo "  (Rappel : « unset HISTFILE » dans votre terminal avant de lancer ce script.)"
((SIMU)) && echo "  >>> MODE SIMULATION : rien ne sera modifié. <<<"
confirmer "Continuer ?" || { echo "  Annulé."; exit 0; }

# ---------------------------------------------------------------- 1. réseau
titre "1/8  VPN, kill-switch et réseaux enregistrés"
if command -v kitsune-killswitch >/dev/null; then
  act kitsune-killswitch off >/dev/null 2>&1 && fait "kill-switch désactivé"
  act systemctl disable kitsune-killswitch >/dev/null 2>&1 && fait "kill-switch retiré du démarrage"
fi
if [[ -f /opt/kitsune/reseau/killswitch.conf.exemple ]]; then
  act install -Dm600 /opt/kitsune/reseau/killswitch.conf.exemple /etc/kitsune/killswitch.conf
  fait "killswitch.conf remis à l'exemple"
fi
if command -v nmcli >/dev/null; then
  while IFS=: read -r uuid type nom; do
    case "$type" in
      wireguard|vpn|802-11-wireless)
        act nmcli connection delete uuid "$uuid" >/dev/null 2>&1 && fait "connexion supprimée : $nom ($type)" ;;
    esac
  done < <(nmcli -t -f UUID,TYPE,NAME connection show 2>/dev/null)
fi
suppr /etc/wireguard/* /etc/openvpn/client/* /etc/kitsune/vpn-isoles/*   # clés privées WireGuard (VPN principal et VPN isolés)
if grep -rlsE '^\s*(private-key|psk)=' /etc/NetworkManager/system-connections/ >/dev/null 2>&1; then
  alerte "des connexions NetworkManager contiennent encore des secrets : $(grep -rlsE '^\s*(private-key|psk)=' /etc/NetworkManager/system-connections/ | xargs -n1 basename | tr '\n' ' ')"
fi

# ---------------------------------------------------------------- 2. enquêtes
titre "2/8  Enquêtes et données de travail"
# Enquêtes chiffrées encore déverrouillées : démontage avant toute suppression
while read -r mp; do
  [[ "$mp" == "$H/Enquetes/"* ]] || continue
  act fusermount3 -uz "$mp" 2>/dev/null || act fusermount -uz "$mp" 2>/dev/null
  fait "coffre démonté : ${mp/#$H/\~}"
done < <(awk '{print $2}' /proc/mounts)
n=$(find "$H/Enquetes" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)
if ((n > 0)); then
  echo "  $n élément(s) dans ~/Enquetes (enquêtes et archives)."
  # y compris les dossiers cachés : .coffres (enquêtes chiffrées, personas et clés API), verrous…
  if confirmer "Les supprimer définitivement ?"; then suppr "$H"/Enquetes/* "$H"/Enquetes/.[!.]*; else alerte "enquêtes conservées dans l'image"; fi
else
  fait "aucune enquête"
fi
act mkdir -p "$H/Enquetes" && act chown "$UTIL:" "$H/Enquetes"
for d in Downloads Téléchargements Desktop Bureau Documents Images Pictures Vidéos Videos Musique Music; do
  [[ -d "$H/$d" ]] || continue
  c=$(find "$H/$d" -mindepth 1 2>/dev/null | wc -l)
  ((c == 0)) && continue
  if confirmer "Vider ~/$d ($c élément(s)) ?"; then suppr "$H/$d"/* "$H/$d"/.[!.]*; else alerte "~/$d non vidé"; fi
done
mapfile -t kdbx < <(find "$H" -xdev -name '*.kdbx' 2>/dev/null)
if ((${#kdbx[@]})); then
  printf '  Bases KeePassXC trouvées :\n'; printf '    %s\n' "${kdbx[@]}"
  if confirmer "Les supprimer ?"; then suppr "${kdbx[@]}"; else alerte "bases KeePassXC conservées"; fi
fi

# ---------------------------------------------------------------- 3. traces utilisateur
titre "3/8  Historiques, caches, profils et identifiants de $UTIL"
suppr "$H"/.bash_history "$H"/.python_history "$H"/.lesshst "$H"/.viminfo "$H"/.wget-hsts \
      "$H"/.sqlite_history "$H"/.node_repl_history "$H"/.zsh_history "$H"/.xsession-errors* \
      "$H"/.local/share/recently-used.xbel "$H"/.local/share/Trash "$H"/.cache \
      "$H"/.mozilla "$H"/.local/share/torbrowser "$H"/.config/torbrowser \
      "$H"/.local/state/kitsune "$H"/.config/kitsune \
      "$H"/.local/share/keyrings "$H"/.config/keepassxc "$H"/.cache/keepassxc \
      "$H"/.spiderfoot "$H"/.malfrats "$H"/.maigret "$H"/.config/h8mail \
      "$H"/.local/share/cherrytree "$H"/.config/cherrytree/*.cfg.bak \
      "$H"/.config/xfce4/xfce4-screenshooter "$H"/.config/gtk-3.0/bookmarks \
      "$H"/.local/share/gvfs-metadata "$H"/.thumbnails \
      "$H"/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
suppr /opt/kitsune/outils/spiderfoot/spiderfoot.db
for d in .ssh .gnupg; do
  if [[ -d "$H/$d" ]] && [[ -n "$(ls -A "$H/$d" 2>/dev/null)" ]]; then
    if confirmer "Supprimer ~/$d (clés personnelles) ?"; then suppr "$H/$d"; else alerte "~/$d conservé"; fi
  fi
done
suppr /root/.bash_history /root/.python_history /root/.lesshst /root/.viminfo /root/.wget-hsts /root/.cache

# ---------------------------------------------------------------- 4. compte
titre "4/8  Compte livré"
if ((SIMU)); then act chpasswd "$UTIL:****"; else echo "$UTIL:$MDP" | chpasswd && fait "mot de passe de $UTIL réinitialisé à la valeur livrée"; fi
act chfn -f "OSINT" "$UTIL" >/dev/null 2>&1 && fait "nom complet du compte neutralisé (« OSINT »)"
if passwd -S root 2>/dev/null | awk '{exit !($2=="P")}'; then
  if confirmer "Le compte root a un mot de passe (le vôtre). Le verrouiller ? (sudo reste utilisable)"; then
    act passwd -l root >/dev/null && fait "mot de passe root verrouillé"
  else
    alerte "le mot de passe root du constructeur reste dans l'image"
  fi
fi
fait "l'assistant de premier démarrage se lancera à la première connexion"
[[ -f /usr/share/backgrounds/kitsune/fond-ecran.png ]] && fait "fond d'écran Kitsune conservé (dossier système) et réappliqué à la connexion" \
  || alerte "fond d'écran Kitsune absent de /usr/share/backgrounds/kitsune"

# ---------------------------------------------------------------- 5. identité machine
titre "5/8  Identité de la machine"
act truncate -s 0 /etc/machine-id && fait "machine-id vidé (régénéré au prochain démarrage)"
act rm -f /var/lib/dbus/machine-id && act ln -s /etc/machine-id /var/lib/dbus/machine-id
suppr /var/lib/systemd/random-seed
act hostnamectl set-hostname workstation 2>/dev/null && act sed -i -E 's/^127\.0\.1\.1.*/127.0.1.1\tworkstation/' /etc/hosts \
  && fait "nom d'hôte : workstation"
if compgen -G "/etc/ssh/ssh_host_*" >/dev/null; then
  suppr /etc/ssh/ssh_host_*
  ((SIMU)) || cat >/etc/systemd/system/kitsune-regen-ssh.service <<'EOF'
[Unit]
Description=Régénération des clés d'hôte SSH (premier démarrage de l'image)
ConditionPathExists=!/etc/ssh/ssh_host_ed25519_key
Before=ssh.service

[Service]
Type=oneshot
ExecStart=/usr/bin/ssh-keygen -A

[Install]
WantedBy=multi-user.target
EOF
  act systemctl enable kitsune-regen-ssh.service >/dev/null 2>&1 && fait "clés SSH régénérées au premier démarrage"
fi

# ---------------------------------------------------------------- 6. journaux et caches système
titre "6/8  Journaux, baux réseau et caches système"
act apt-get -y -qq autoremove; act apt-get -qq clean; fait "cache apt vidé"
act journalctl --rotate >/dev/null 2>&1; act journalctl --vacuum-time=1s >/dev/null 2>&1 && fait "journal systemd vidé"
if ((SIMU)); then act "purge et remise à zéro de /var/log"; else
find /var/log -type f \( -name '*.gz' -o -name '*.[0-9]' -o -name '*.old' \) -delete 2>/dev/null
find /var/log -type f -exec truncate -s 0 {} + 2>/dev/null && fait "fichiers de /var/log remis à zéro"
fi
suppr /var/log/kitsune-install.log /var/lib/NetworkManager/*.lease /var/lib/NetworkManager/seen-bssids \
      /var/lib/NetworkManager/timestamps /var/lib/dhcp/*.leases
# /tmp et /var/tmp, sans toucher aux dossiers privés des services en cours ni aux sockets X
((SIMU)) && act "vidage de /tmp et /var/tmp" || find /tmp /var/tmp -mindepth 1 -maxdepth 1 ! -name 'systemd-private-*' ! -name '.X*' ! -name '.ICE-unix' \
     ! -name '.font-unix' -exec rm -rf --one-file-system {} + 2>/dev/null && fait "/tmp et /var/tmp vidés"
((SIMU)) || date -u +"Kitsune — image préparée le %F" >>/etc/kitsune/version 2>/dev/null

# Dépôt source : il reste dans l'image pour la mise à jour intégrée (sudo kitsune-maj kitsune),
# mais sans vos identifiants git/GitHub ni vos fichiers de publication (dist/ peut contenir des OVA).
SRC="$(cat /etc/kitsune/source 2>/dev/null || true)"
if [[ -n "$SRC" && -d "$SRC/.git" ]]; then
  origine="$(git -C "$SRC" remote get-url origin 2>/dev/null || true)"
  case "$origine" in
    https://github.com/*) fait "dépôt source conservé pour les mises à jour : $origine" ;;
    git@*|ssh://*) alerte "le dépôt source utilise une adresse SSH ($origine) : les utilisateurs ne pourront pas mettre à jour. Corrigez : git -C $SRC remote set-url origin https://github.com/PROPRIO/Kitsune.git" ;;
    *) alerte "le dépôt source n'a pas d'adresse GitHub publique (origin = ${origine:-aucune})" ;;
  esac
  [[ -z "$(git -C "$SRC" status --porcelain --untracked-files=no 2>/dev/null)" ]] || alerte "modifications locales dans $SRC : la mise à jour intégrée (git pull) échouera"
  suppr "$SRC/dist"
  act git -C "$SRC" config --unset-all user.name 2>/dev/null; act git -C "$SRC" config --unset-all user.email 2>/dev/null
else
  alerte "dépôt source introuvable (/etc/kitsune/source) : la mise à jour intégrée de Kitsune ne fonctionnera pas dans l'image"
fi
suppr "$H/.gitconfig" "$H/.git-credentials" "$H/.config/gh" "$H/.config/git/credentials"

# ---------------------------------------------------------------- 7. vérification
titre "7/8  Vérification finale"
[[ ! -s /etc/machine-id ]] && fait "machine-id vide" || alerte "machine-id non vide"
[[ -z "$(find "$H/Enquetes" -mindepth 1 2>/dev/null | head -1)" ]] && fait "~/Enquetes vide" || alerte "~/Enquetes non vide"
ls /etc/wireguard/*.conf >/dev/null 2>&1 && alerte "configurations WireGuard présentes dans /etc/wireguard" || fait "aucune config WireGuard"
reste=$(find "$H" -xdev \( -name '*.kdbx' -o -name '*.ovpn' -o -name 'wg*.conf' -o -name 'id_rsa' -o -name 'id_ed25519' \) 2>/dev/null | tr '\n' ' ')
[[ -z "$reste" ]] && fait "aucune clé ni base de mots de passe dans ~" || alerte "fichiers sensibles restants : $reste"
echo "  Contenu restant de ~ :"
find "$H" -mindepth 1 -maxdepth 1 -printf '    %f\n' | sort

# ---------------------------------------------------------------- 8. zéros
titre "8/8  Compaction"
if ((ZERO)); then
  while read -r dev _; do
    [[ "$dev" == /dev/* || -f "$dev" ]] || continue
    uuid="$(blkid -s UUID -o value "$dev" 2>/dev/null)"
    swapoff "$dev" || continue
    if [[ -b "$dev" ]]; then dd if=/dev/zero of="$dev" bs=4M status=none 2>/dev/null
    else dd if=/dev/zero of="$dev" bs=1M count=$(( $(stat -c %s "$dev") / 1048576 )) conv=notrunc status=none; fi
    mkswap ${uuid:+-U "$uuid"} "$dev" >/dev/null && fait "swap effacé : $dev"
  done < <(tail -n +2 /proc/swaps)
  while read -r mp; do
    echo "  Remplissage de zéros : $mp (peut prendre plusieurs minutes)…"
    dd if=/dev/zero of="$mp/.zero.osint" bs=4M status=progress 2>&1 | tail -1
    sync; rm -f "$mp/.zero.osint"
  done < <(findmnt -rn -t ext4,ext3,xfs,btrfs -o TARGET)
  fait "espace libre rempli de zéros"
else
  echo "  (ignoré : --sans-zero)"
fi
suppr "$H"/.bash_history /root/.bash_history

# ---------------------------------------------------------------- bilan
titre "Terminé"
((SIMU)) && echo "  (Simulation : les alertes de vérification ci-dessous sont normales, rien n'ayant été supprimé.)"
if ((${#ALERTES[@]})); then
  printf '  \033[33m%d point(s) à revoir :\033[0m\n' "${#ALERTES[@]}"; printf '    - %s\n' "${ALERTES[@]}"
else
  echo "  Aucune alerte : la VM est prête à être exportée."
fi
cat <<'EOF'

  Étapes suivantes :
   1. Éteindre la VM (ne PAS la redémarrer avant l'export : elle recréerait des identifiants).
   2. VirtualBox : Fichier → Exporter un appareil virtuel → format OVF 2.0,
      politique d'adresse MAC : ne PAS conserver les adresses MAC des cartes réseau.
   3. Publier, depuis le dossier Kitsune de votre ordinateur (Linux, macOS ou Git Bash) :
      ./publier.sh kitsune-VERSION.ova --phrase-disque "PHRASE" --envoyer
EOF
if ((!SIMU)) && { ((ETEINDRE)) || confirmer "Éteindre la VM maintenant ?"; }; then
  history -c 2>/dev/null; systemctl poweroff
fi
