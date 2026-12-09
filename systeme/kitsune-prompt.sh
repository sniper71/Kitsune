# Kitsune — Copyright (C) 2026 sniper71 — SPDX-License-Identifier: GPL-3.0-or-later (nom et logo réservés : MARQUE.md)
# Kitsune : affiche l'enquête active et une alerte « SANS VPN » dans l'invite bash.
# Chargé depuis /etc/bash.bashrc.

# Outils installés par pipx/uv (Sherlock, Maigret, Holehe, shodan…) : toujours accessibles dans le terminal
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$HOME/.local/bin:$PATH" ;; esac
__kitsune_prompt() {
  [[ -z "${__OSINT_PS1_BASE+x}" ]] && __OSINT_PS1_BASE="$PS1"
  local f="${XDG_STATE_HOME:-$HOME/.local/state}/kitsune/active.json" e="" v=""
  [[ -r "$f" ]] && e="$(sed -n 's/.*"slug": *"\([a-z0-9_-]*\)".*/\1/p' "$f")"
  if ! ls /sys/class/net 2>/dev/null | grep -qE '^(wg|tun|tap|proton|mullvad|nordlynx|pvpn)'; then
    v='\[\e[41;97m\] SANS VPN \[\e[0m\] '
  fi
  [[ -n "$e" ]] && e="\[\e[1;35m\][enquête : $e]\[\e[0m\] "
  PS1="${v}${e}${__OSINT_PS1_BASE}"
}
case "$-" in
  *i*) [[ "${PROMPT_COMMAND:-}" == *__kitsune_prompt* ]] || PROMPT_COMMAND="__kitsune_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}" ;;
esac
