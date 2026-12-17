if status is-interactive
    set -g fish_greeting
    set -gx STARSHIP_CONFIG "$HOME/.config/night-city/starship.toml"
    if type -q starship
        starship init fish | source
    end
    bash "$HOME/.config/night-city/greeting.sh" "$COLUMNS" "$LINES"
end
