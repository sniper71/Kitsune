#!/usr/bin/env bash
# Kill-switch VPN (nftables) : tout trafic sortant hors tunnel est bloqué.
# Usage : kitsune-killswitch on | off | status | show
set -euo pipefail
CONF="${KITSUNE_KILLSWITCH_CONF:-/etc/kitsune/killswitch.conf}"
TABLE=kitsune_killswitch

generer() {
  [[ -r "$CONF" ]] || { echo "Configuration absente : $CONF" >&2; exit 1; }
  # shellcheck disable=SC1090
  source "$CONF"
  [[ -n "${VPN_INTERFACES:-}" ]] || { echo "VPN_INTERFACES vide dans $CONF" >&2; exit 1; }
  [[ -n "${VPN_ENDPOINTS:-}" ]] || { echo "VPN_ENDPOINTS vide dans $CONF" >&2; exit 1; }
  local ifaces="" i ep ip reste port proto lan=""
  for i in $VPN_INTERFACES; do ifaces+="\"$i\", "; done
  ifaces="${ifaces%, }"
  [[ "${AUTORISER_LAN:-0}" == 1 ]] && lan="    ip daddr { 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 } accept"

  echo "table inet $TABLE {"
  echo "  set vpn_isoles {"
  echo "    type ipv4_addr . inet_service"
  echo "  }"
  echo "  chain sortie {"
  echo "    type filter hook output priority 0; policy drop;"
  echo "    oifname \"lo\" accept"
  echo "    ct state established,related accept"
  echo "    oifname { $ifaces } accept"
  echo "    ip daddr . udp dport @vpn_isoles accept   # tunnels des enquêtes à VPN isolé (kitsune-netns)"
  for ep in $VPN_ENDPOINTS; do
    ip="${ep%%:*}"; reste="${ep#*:}"; port="${reste%%/*}"; proto="${reste#*/}"
    [[ "$ip" =~ ^[0-9]{1,3}(\.[0-9]{1,3}){3}$ ]] || { echo "IPv4 attendue (pas de nom de domaine) : $ep" >&2; exit 1; }
    [[ "$port" =~ ^[0-9]+$ && "$proto" =~ ^(udp|tcp)$ ]] || { echo "Format attendu IP:PORT/udp|tcp : $ep" >&2; exit 1; }
    echo "    ip daddr $ip $proto dport $port accept"
  done
  echo "    udp sport 68 udp dport 67 accept"
  [[ -n "$lan" ]] && echo "$lan"
  echo "  }"
  echo "  chain entree {"
  echo "    type filter hook input priority 0; policy drop;"
  echo "    iifname \"lo\" accept"
  echo "    ct state established,related accept"
  echo "    udp sport 67 udp dport 68 accept"
  echo "  }"
  echo "}"
}

case "${1:-}" in
  on)
    [[ $EUID -eq 0 ]] || { echo "À lancer en root." >&2; exit 1; }
    regles="$(generer)"
    nft delete table inet "$TABLE" 2>/dev/null || true
    nft -f - <<<"$regles"
    echo "Kill-switch ACTIF : seul le trafic via ${VPN_INTERFACES:-?} (et vers les points d'entrée VPN) peut sortir."
    ;;
  off)
    [[ $EUID -eq 0 ]] || { echo "À lancer en root." >&2; exit 1; }
    nft delete table inet "$TABLE" 2>/dev/null || true
    echo "Kill-switch DÉSACTIVÉ : le trafic peut sortir sans VPN."
    ;;
  status)
    if nft list table inet "$TABLE" >/dev/null 2>&1; then echo "actif"; else echo "inactif"; exit 3; fi
    ;;
  show)
    generer
    ;;
  *)
    echo "Usage : $0 on | off | status | show" >&2; exit 2 ;;
esac
