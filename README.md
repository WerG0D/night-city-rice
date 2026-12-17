# Night City Rice

An audio-reactive ASCII wallpaper for KDE Plasma 6 and a Kitty terminal that changes its look every time you open it. Install either one or both. Tested on CachyOS with Wayland at 2560 × 1440.

![Night City skyline with a crescent moon, neon towers and reflections on the water](docs/midnight.jpg)

The city runs in real time using QML and a Qt 6 shader. CAVA splits your audio output into 16 frequency bands. Bass lights up Arasaka, mids illuminate Biotechnica, and treble reaches Kang Tao. Watch the reflections for the equalizer. Even in silence, the rain falls, traffic moves, and a shuttle lifts off every 24 seconds.

## Terminal

![Three ASCII terminal logos, from left to right: Samurai, Arasaka and Edgerunners](docs/logos.png)

Open a new window and Fish picks one of the two themes you didn't see last time. A shared lock keeps the rotation in order even when several windows open together. Fastfetch pairs the artwork with system information, a song credit and a random quote from `fortune`.

| Theme | Track shown in the header | Artist |
| --- | --- | --- |
| SAMURAI | One of six tracks, including *Never Fade Away* and *Black Dog* | SAMURAI |
| ARASAKA | Battleground Arasaka | Paul Leonard-Morgan |
| EDGERUNNERS | I Really Want to Stay at Your House | Rosa Walton & Hallie Coggins |

The header displays song titles only. Opening the terminal won't play music.

## Installation

These commands assume Arch Linux or CachyOS, Bash and the standard home directory layout. The terminal works independently of Plasma. The wallpaper needs Plasma 6, GPU acceleration, and either PulseAudio or PipeWire with PulseAudio compatibility.

### 1. Get the project

Install Git and Python 3.10 or later, then clone the repository.

```bash
sudo pacman -S --needed git python
git clone https://github.com/WerG0D/night-city-rice.git
cd night-city-rice
```

### 2. Install dependencies

**For the terminal**, install Kitty, Fish and the tools used by the greeting.

```bash
sudo pacman -S --needed kitty fish fastfetch starship fortune-mod ttf-jetbrains-mono-nerd bash coreutils util-linux
```

**For the desktop**, start from an existing Plasma 6 session. Install CAVA and the native QML module from [Plasma Audio Visualizer](https://github.com/luisbocanegra/plasma-audio-visualizer#installation). The second command uses the AUR through `yay`. Review the PKGBUILD before building. The btop theme is optional.

```bash
sudo pacman -S --needed cava btop
yay -S plasma6-applets-audio-visualizer
```

On other distributions, follow the upstream C++ plugin instructions. The KDE Store widget alone may lack the required `com.github.luisbocanegra.audiovisualizer.process` module. You can leave the widget off your panel.

### 3. Install for your user

Run these commands from the project directory **without sudo**. The first lists the destination files. The second installs them and prints a backup path. Save that path for [restoration](#restore-or-uninstall).

```bash
python3 install.py --dry-run
python3 install.py all
```

Replace `all` with `terminal` or `desktop` for a partial installation. The installer creates a separate launcher, leaves your existing Kitty and Fish configuration in place, and saves a manifest under `~/.local/state/night-city-rice/`. Your panel layout and lock screen stay unchanged.

## Activation

- **Terminal** — Open **Night City Terminal** from the application menu or run `kitty --config "$HOME/.config/night-city/kitty.conf"`. It starts an isolated Fish session with Starship. To make it your default, select the launcher in **System Settings → Default Applications → Terminal Emulator**.
- **Wallpaper** — Right-click the desktop, open wallpaper settings and select **Night City // Midnight Capri** as the wallpaper type. Repeat on each monitor. If it doesn't appear, sign out of Plasma and sign back in.
- **Colors** — Choose **Orbital** under **System Settings → Colors & Themes → Colors** or run `plasma-apply-colorscheme Orbital`.

<details>
<summary>Optional panel, lock screen and terminal extras</summary>

- In btop, select the **Orbital** theme and the **tty** graph symbol.
- Run `cava -p "$HOME/.config/cava/night-city.conf"` for the matching terminal spectrum.
- Set the application launcher icon to `~/.local/share/icons/night-city.svg`. For the digital clock, use the custom date format `'['dd'/'MM']'`.
- For a matching lock screen, run `qml6 check-midnight.qml` from the project directory and select the generated `Midnight.png` in **Screen Locking → Appearance**.

</details>

## Capri takeover

![Pink skyline with three ASCII portraits replacing the corporate signs](docs/capri.jpg)

About 25 seconds after startup, Capri takes over all three towers for 10 seconds. The city turns pink, the windows pulse and the signs glitch. Subsequent takeovers follow random pauses of 55–110 seconds.

**This effect includes flashing lights.** To start with automatic takeovers disabled, change `property bool automatic: true` to `property bool automatic: false` in [MidnightCity.qml](Midnight/contents/ui/MidnightCity.qml) before installation.

Right-click the desktop to **Trigger Capri**, **Pause Capri takeovers** or **Disable audio response**. These controls apply to the current wallpaper session.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No response to music | Play audio and run `cava`. Check the default output with `pactl get-default-sink`. The [spectrum configuration](Midnight/contents/ui/spectrum.conf) uses `method=pulse` and `source=auto`. |
| Blank wallpaper | Run `qml6 check-midnight.qml` from the project root. Check the QML module, GPU support and Qt version. Try rebuilding the shader below. |
| Missing quote | Run `fortune -s -n 58` and check that a fortune database is installed. |
| Smaller logo | Below 126 columns or 34 rows, Fastfetch uses compact art. Below 98 columns it moves the logo above the system information. |

## Customize and test

Edit [the theme definitions](install.py), [SAMURAI tracks](terminal/config.jsonc) or [rotation logic](terminal/greeting.sh), then reinstall the terminal. To regenerate the README preview from the ASCII files, install `librsvg` and `ttf-dejavu`, then run `python3 docs/logos.py`.

The wallpaper ships with textures and a compiled shader. To regenerate the artwork or compile against your local Qt version, run the relevant commands below before reinstalling the desktop. The artwork generator uses Arch font paths.

```bash
sudo pacman -S --needed qt6-shadertools qt6-declarative python-numpy python-pillow ttf-jetbrains-mono-nerd wqy-zenhei
python3 midnight_art.py
/usr/lib/qt6/bin/qsb --qt6 -o Midnight/contents/ui/city.frag.qsb Midnight/contents/ui/city.frag
qml6 check-midnight.qml
qml6 check-events.qml
```

The last two commands save `Midnight.png` and `Capri.png`. Run `qml6 test-cycle.qml` to check event timing. With the terminal dependencies and `desktop-file-utils` installed, run `bash test.sh` to test all six Fastfetch layouts, rotation and restoration in a temporary home directory.

## Restore or uninstall

Choose another wallpaper and switch back to your previous color scheme first. Undo any manual changes to default applications, the panel and the lock screen. From the project directory, replace `BACKUP_DIRECTORY` with the directory name printed during installation.

```bash
ls -1 "$HOME/.local/state/night-city-rice"
python3 install.py restore --backup "$HOME/.local/state/night-city-rice/BACKUP_DIRECTORY"
```

Restore puts previous files back, removes files created by the installer and keeps files you edited afterward. For multiple installs, restore backups from newest to oldest. The last terminal theme is recorded separately in `~/.local/state/night-city/last-theme`.

## Credits

An unofficial fan project inspired by Cyberpunk 2077 and Cyberpunk: Edgerunners. Names, songs and visual references belong to their respective owners. This repository includes no music recordings or videos. The btop colors adapt the Dracula theme distributed with [btop](https://github.com/aristocratos/btop). Audio integration uses [CAVA](https://github.com/karlstav/cava) and [Plasma Audio Visualizer](https://github.com/luisbocanegra/plasma-audio-visualizer).
