#!/usr/bin/env bash
set -eu
state="${XDG_STATE_HOME:-$HOME/.local/state}/night-city"
mkdir -p "$state"
# Serialize the selection and display across simultaneous Fish sessions.
exec 9>"$state/greeting.lock"
flock -x 9
last=''
if [[ -f "$state/last-theme" ]]; then
    read -r last < "$state/last-theme" || true
fi
choices=()
for theme in samurai arasaka david; do
    [[ "$theme" == "$last" ]] || choices+=("$theme")
done
theme=${choices[RANDOM % ${#choices[@]}]}
profile=$theme
placement=left
if (( $1 < 126 || $2 < 34 )); then
    profile="$theme-small"
    if (( $1 < 98 )); then placement=top; fi
elif [[ $theme == samurai ]]; then
    profile=config
fi
fastfetch -c "${BASH_SOURCE[0]%/*}/$profile.jsonc" --logo-position "$placement" 9>&-
printf '%s\n' "$theme" > "$state/last-theme.tmp"
mv -f "$state/last-theme.tmp" "$state/last-theme"
