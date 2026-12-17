#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home test"
export XDG_CONFIG_HOME="$HOME/.config" XDG_DATA_HOME="$HOME/.local/share" XDG_STATE_HOME="$HOME/.local/state"
mkdir -p "$HOME/.config/night-city"
echo original > "$HOME/.config/night-city/kitty.conf"
python3 install.py --dry-run >/dev/null
test ! -e "$XDG_DATA_HOME"
python3 install.py all
desktop-file-validate "$XDG_DATA_HOME/applications/night-city.desktop"
fish -n "$HOME/.config/night-city/init.fish"
for i in {1..18}; do
 bash "$HOME/.config/night-city/greeting.sh" "$((80+i%3*38))" 40 > "$tmp/result"
 grep -q '\[FM\]' "$tmp/result"
 current=$(cat "$XDG_STATE_HOME/night-city/last-theme")
 test "$current" != "${previous:-}"
 previous="$current"
done
for name in config arasaka david samurai-small arasaka-small david-small; do
 fastfetch -c "$HOME/.config/night-city/$name.jsonc" > "$tmp/result"
 grep -Eq 'S A M U R A I|A R A S A K A|E D G E R U N N E R S' "$tmp/result"
done
TERM=xterm-kitty script -qec 'stty rows 40 cols 150; fish --no-config -C "source ~/.config/night-city/init.fish" -i -c exit' /dev/null > "$tmp/fish"
grep -q '\[FM\]' "$tmp/fish"
diff -qr Midnight "$XDG_DATA_HOME/plasma/wallpapers/io.github.werg0d.midnight"
echo custom > "$HOME/.config/night-city/starship.toml"
python3 install.py restore --backup "$XDG_STATE_HOME/night-city-rice/"*
grep -qx original "$HOME/.config/night-city/kitty.conf"
grep -qx custom "$HOME/.config/night-city/starship.toml"
test ! -e "$XDG_DATA_HOME/plasma/wallpapers/io.github.werg0d.midnight"
echo OK
