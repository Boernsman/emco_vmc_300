#!/usr/bin/env bash
# Sets up a LinuxCNC PC for the EMCO VMC 300 / Mesa 7i92T + 7i77 + 7i84 configuration.
# Usage:
#   ./setup.sh --iface <network interface for the 7i92T> [--dry-run] [--skip-net] [--skip-install]
#              [--skip-services] [--no-autostart] [--autologin] [--sim] [--host-ip a.b.c.d/24]
#   ./setup.sh --sim --skip-net         # simulation only (no Mesa card, no network setup)
# Run it on the LinuxCNC PC (LinuxCNC 2.9.x ISO, Debian 12 Bookworm or 13 Trixie) as a normal user;
# it asks for sudo where needed.
# Steps:
#   1. checks the LinuxCNC version (2.9.1 or newer)
#   2. installs mesaflash, linuxcnc-uspace-dev (halcompile), ethtool and the screen fonts
#   3. gives the Mesa interface an address in the card's /24 ([HMOT]BOARD_IP of vmc300.ini,
#      default 10.10.10.10 -> PC 10.10.10.100/24; --host-ip to choose) with no gateway, no DNS,
#      IPv6 off and interrupt coalescing disabled (rx-usecs 0), via NetworkManager "mesa-7i92t"
#   4. pings the card and reads its firmware (mesaflash --readhmid); flashing: firmware/README.md
#   5. copies this config (HAL, INI, subroutines, remap, QtVCP screen bitcrush_mill) to
#      ~/linuxcnc/configs/vmc300, compiles and installs vmc300_atc.comp and vmc300_carousel_sim.comp,
#      and runs tools/check_config.py on the result
#   6. systemd user service emco-vmc300-linuxcnc (LinuxCNC + screen after desktop login;
#      --no-autostart leaves it disabled, --sim starts the simulation instead of the machine).
#      Setting: ~/.config/emco-vmc300/linuxcnc.env (created once, never overwritten).
#      --autologin also logs the current user into the desktop automatically (LightDM) and turns off
#      screen blanking/locking, so LinuxCNC comes up after power-on.
# Nothing is overwritten without asking. --dry-run prints the commands instead of running them.
set -euo pipefail

CON_NAME="mesa-7i92t"
CFG_NAME="vmc300"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
BOARD_IP="$(sed -n 's/^BOARD_IP *= *"\{0,1\}\([0-9.]*\)"\{0,1\}.*/\1/p' "$SRC_DIR/$CFG_NAME.ini" | head -n 1)"
HOST_IP=""
DST_DIR="$HOME/linuxcnc/configs/$CFG_NAME"

IFACE=""; DRY=0; SKIP_NET=0; SKIP_INSTALL=0; SKIP_SERVICES=0; AUTOSTART=1; AUTOLOGIN=0; SIM=0
while [ $# -gt 0 ]; do
    case "$1" in
        --iface) IFACE="${2:-}"; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --skip-net) SKIP_NET=1; shift ;;
        --skip-install) SKIP_INSTALL=1; shift ;;
        --skip-services) SKIP_SERVICES=1; shift ;;
        --no-autostart) AUTOSTART=0; shift ;;
        --autologin) AUTOLOGIN=1; shift ;;
        --sim) SIM=1; shift ;;
        --host-ip) HOST_IP="${2:-}"; shift 2 ;;
        -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
        *) echo "unknown option $1 (see --help)"; exit 1 ;;
    esac
done

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
warn() { printf '\033[33mWARNING: %s\033[0m\n' "$*" >&2; }
die()  { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }
run()  { if [ "$DRY" = 1 ]; then printf '  [dry-run] %s\n' "$*"; else "$@"; fi; }
ask()  { [ "$DRY" = 1 ] && return 0; read -r -p "$1 [y/N] " a; [ "$a" = y ] || [ "$a" = Y ]; }

# ---------------------------------------------------------------- addresses
printf '%s' "$BOARD_IP" | grep -Eq '^([0-9]{1,3}\.){3}[0-9]{1,3}$' || die "no valid [HMOT]BOARD_IP in $SRC_DIR/$CFG_NAME.ini"
if [ -z "$HOST_IP" ]; then
    case "$BOARD_IP" in
        *.100) HOST_IP="${BOARD_IP%.*}.101/24" ;;
        *)     HOST_IP="${BOARD_IP%.*}.100/24" ;;
    esac
fi
printf '%s' "$HOST_IP" | grep -Eq '^([0-9]{1,3}\.){3}[0-9]{1,3}/24$' || die "--host-ip must look like a.b.c.d/24"
[ "${HOST_IP%.*}" = "${BOARD_IP%.*}" ] || die "PC address $HOST_IP is not in the card's subnet ${BOARD_IP%.*}.0/24"
[ "${HOST_IP%/*}" != "$BOARD_IP" ] || die "PC address must differ from the card address $BOARD_IP"
echo "7i92T at $BOARD_IP, Mesa port of this PC: $HOST_IP"

# ---------------------------------------------------------------- 1. LinuxCNC version
say "1/6 LinuxCNC version"
ver="$(dpkg-query -W -f='${Version}' linuxcnc-uspace 2>/dev/null || true)"
[ -n "$ver" ] || die "linuxcnc-uspace is not installed. Install the LinuxCNC 2.9.x ISO from linuxcnc.org first."
echo "linuxcnc-uspace $ver"
base="$(printf '%s' "${ver#*:}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"
printf '%s\n%s\n' "2.9.1" "$base" | sort -V -C || die "LinuxCNC $base is too old: this config needs 2.9.1 or newer."

# ---------------------------------------------------------------- 2. packages
say "2/6 packages: mesaflash, linuxcnc-uspace-dev, ethtool, screen fonts"
missing=()
for p in mesaflash linuxcnc-uspace-dev ethtool; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || missing+=("$p")
done
if [ ${#missing[@]} -gt 0 ]; then
    echo "missing: ${missing[*]}"
    run sudo apt-get update
    run sudo apt-get install -y "${missing[@]}"
else
    echo "all installed"
fi
mfv="$(mesaflash --version 2>&1 | grep -Eo '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n1 || true)"
if [ -n "$mfv" ] && ! printf '%s\n%s\n' "3.5" "$mfv" | sort -V -C; then
    warn "mesaflash $mfv is old: do NOT write firmware with it (an old mesaflash can brick a 7i92T). See firmware/README.md."
fi
if [ "$(dpkg-query -W -f='${Status}\n' fonts-inter fonts-jetbrains-mono 2>/dev/null | grep -c 'install ok installed')" = 2 ]; then
    echo "screen fonts installed"
else
    run sudo apt-get install -y fonts-inter fonts-jetbrains-mono || warn "screen fonts not installed; the screen uses the default fonts"
fi

# ---------------------------------------------------------------- 3. network
if [ "$SKIP_NET" = 0 ]; then
    say "3/6 network interface for the 7i92T"
    if [ -z "$IFACE" ]; then
        echo "Available interfaces:"; ip -br link | grep -v '^lo ' || true
        die "give the interface the 7i92T is plugged into: --iface <name> (use one NOT on your normal network)"
    fi
    ip link show "$IFACE" >/dev/null 2>&1 || die "no interface '$IFACE'"
    clash="$(ip -o -4 addr show | awk -v i="$IFACE" -v n="${BOARD_IP%.*}." '$2!=i && index($4,n)==1{print $2" "$4}')"
    [ -z "$clash" ] || die "subnet ${BOARD_IP%.*}.0/24 is already used by: $clash. Give the card another address (INI BOARD_IP + jumpers / mesaflash --set ip=...)"
    command -v nmcli >/dev/null || die "nmcli (NetworkManager) not found; configure $IFACE by hand: $HOST_IP, no gateway, ethtool -C $IFACE rx-usecs 0"
    drv="$(basename "$(readlink -f /sys/class/net/"$IFACE"/device/driver 2>/dev/null)" 2>/dev/null || true)"
    echo "interface $IFACE, driver ${drv:-unknown}"
    case "$drv" in
        igb|igc|e1000e|e1000) ;;
        r8169|r8168) warn "Realtek NIC: usually works, but if hm2_eth reports read errors try an Intel NIC." ;;
        *) warn "untested NIC driver '${drv:-unknown}' – Intel NICs (igb/igc/e1000e) work best with hm2_eth." ;;
    esac
    if grep -qsE "^[[:space:]]*(auto|allow-hotplug|iface)[[:space:]]+$IFACE([[:space:]]|$)" /etc/network/interfaces; then
        warn "$IFACE is configured in /etc/network/interfaces, so NetworkManager does not manage it."
        ask "Comment out its lines there (backup: /etc/network/interfaces.vmc300-bak) and hand $IFACE to NetworkManager?" \
            || die "aborted; remove $IFACE from /etc/network/interfaces by hand"
        run sudo cp -n /etc/network/interfaces /etc/network/interfaces.vmc300-bak
        run sudo sed -i -E "/^[[:space:]]*(auto|allow-hotplug|iface)[[:space:]]+$IFACE([[:space:]]|$)/s/^/# (setup.sh) /" /etc/network/interfaces
        run sudo ip addr flush dev "$IFACE" || true
        run sudo systemctl restart NetworkManager
        [ "$DRY" = 1 ] || sleep 3
    fi
    run sudo nmcli dev set "$IFACE" managed yes || true
    other="$(nmcli -t -f NAME,DEVICE con show --active | awk -F: -v i="$IFACE" '$2==i{print $1}')"
    if [ -n "$other" ] && [ "$other" != "$CON_NAME" ]; then
        warn "$IFACE is currently used by connection '$other'."
        ask "Take $IFACE over for the 7i92T (that connection will be deactivated)?" || die "aborted"
        run sudo nmcli con down "$other" || true
        run sudo nmcli con mod "$other" connection.autoconnect no
    fi
    if nmcli -t -f NAME con show | grep -qx "$CON_NAME"; then
        run sudo nmcli con mod "$CON_NAME" connection.interface-name "$IFACE"
    else
        run sudo nmcli con add type ethernet con-name "$CON_NAME" ifname "$IFACE"
    fi
    run sudo nmcli con mod "$CON_NAME" \
        ipv4.method manual ipv4.addresses "$HOST_IP" ipv4.gateway "" ipv4.dns "" ipv4.never-default yes \
        ipv6.method disabled connection.autoconnect yes ethtool.coalesce-rx-usecs 0
    if [ "$DRY" != 1 ] && [ "$(cat /sys/class/net/"$IFACE"/carrier 2>/dev/null)" != 1 ]; then
        warn "$IFACE has no link (7i92T not connected or not powered). '$CON_NAME' comes up by itself once it is."
    else
        run sudo nmcli con up "$CON_NAME" || warn "could not activate '$CON_NAME' now; it comes up by itself once $IFACE has a link"
        run sudo ethtool -C "$IFACE" rx-usecs 0 || warn "ethtool could not set rx-usecs on $IFACE"
    fi
else
    say "3/6 network: skipped"
fi

# ---------------------------------------------------------------- 4. card
if [ "$SIM" = 1 ] && [ "$SKIP_NET" = 1 ]; then
    say "4/6 card check: skipped (simulation)"
else
    say "4/6 7i92T at $BOARD_IP"
    if [ "$DRY" = 1 ]; then
        echo "  [dry-run] ping -c 3 $BOARD_IP; mesaflash --device 7i92t --addr $BOARD_IP --readhmid"
    elif ping -c 3 -W 1 "$BOARD_IP" >/dev/null 2>&1; then
        echo "card answers"
        hmid="$(mesaflash --device 7i92t --addr "$BOARD_IP" --readhmid 2>&1 || true)"
        printf '%s\n' "$hmid" | sed -n '1,12p'
        enc="$(printf '%s\n' "$hmid" | grep -ci 'QCount\|Encoder' || true)"
        ss="$(printf '%s\n' "$hmid" | grep -ci 'SSerial' || true)"
        echo "firmware lines: encoder $enc, SSerial $ss (expect 6 encoders and the sserial port of the 7i77 bitfile)"
        [ "$enc" -gt 0 ] || warn "no encoders in the firmware: flash the 7i77 bitfile first (firmware/README.md, firmware/flash.sh)"
    else
        warn "no answer from $BOARD_IP: check the cable, the 7i92T's 5 V supply and its IP jumpers (10.10.10.10)."
    fi
fi

# ---------------------------------------------------------------- 5. config
if [ "$SKIP_INSTALL" = 0 ]; then
    say "5/6 install config to $DST_DIR"
    if [ -e "$DST_DIR" ] && [ "$(cd "$DST_DIR" && pwd)" != "$SRC_DIR" ]; then
        ask "$DST_DIR exists. Overwrite the files that come from this repository (others are kept)?" || die "aborted"
    fi
    run mkdir -p "$DST_DIR"
    if [ "$(cd "$DST_DIR" 2>/dev/null && pwd)" != "$SRC_DIR" ]; then
        for f in vmc300.ini sim.ini tool.tbl; do
            if [ "$f" = tool.tbl ] && [ -e "$DST_DIR/tool.tbl" ]; then
                echo "keeping $DST_DIR/tool.tbl (machine tool data)"; continue
            fi
            run cp "$SRC_DIR/$f" "$DST_DIR/"
        done
        for d in hal nc_subroutines subroutines mcodes python components bin qtvcp firmware tools; do
            [ -d "$SRC_DIR/$d" ] && run cp -r "$SRC_DIR/$d" "$DST_DIR/"
        done
        run chmod +x "$DST_DIR"/bin/* "$DST_DIR"/firmware/flash.sh
        run find "$DST_DIR" -name __pycache__ -prune -exec rm -rf {} +
    fi
    run sudo halcompile --install "$SRC_DIR/components/vmc300_atc.comp"
    run sudo halcompile --install "$SRC_DIR/components/vmc300_carousel_sim.comp"
    run mkdir -p "$HOME/linuxcnc/nc_files"
    if [ "$DRY" != 1 ]; then
        python3 "$DST_DIR/tools/check_config.py" "$DST_DIR/vmc300.ini" "$DST_DIR/sim.ini" \
            || warn "config check reported errors (see above)"
    fi
else
    say "5/6 config install: skipped"
fi

# ---------------------------------------------------------------- 6. systemd user service
if [ "$SKIP_SERVICES" = 0 ]; then
    say "6/6 systemd user service"
    UNIT_DIR="$HOME/.config/systemd/user"
    ENV_DIR="$HOME/.config/emco-vmc300"
    AUTOSTART_DIR="$HOME/.config/autostart"
    run mkdir -p "$UNIT_DIR" "$ENV_DIR" "$AUTOSTART_DIR"
    for f in emco-vmc300-linuxcnc.service emco-vmc300-desktop.target; do
        run cp "$SRC_DIR/systemd/$f" "$UNIT_DIR/"
    done
    run cp "$SRC_DIR/systemd/emco-vmc300-desktop.desktop" "$AUTOSTART_DIR/"
    if [ -e "$ENV_DIR/linuxcnc.env" ]; then
        echo "keeping $ENV_DIR/linuxcnc.env"
    elif [ "$DRY" = 1 ]; then
        echo "  [dry-run] write $ENV_DIR/linuxcnc.env"
    else
        ini="vmc300.ini"; [ "$SIM" = 1 ] && ini="sim.ini"
        sed -e "s|%h|$HOME|g" -e "s|^LINUXCNC_INI=.*|LINUXCNC_INI=$DST_DIR/$ini|" \
            "$SRC_DIR/systemd/linuxcnc.env" > "$ENV_DIR/linuxcnc.env"
    fi
    run systemctl --user daemon-reload
    if [ "$AUTOSTART" = 1 ]; then
        run systemctl --user enable emco-vmc300-linuxcnc.service
        echo "LinuxCNC starts after the next desktop login (systemctl --user disable emco-vmc300-linuxcnc to stop that)"
    else
        run systemctl --user disable emco-vmc300-linuxcnc.service || true
        echo "LinuxCNC autostart left disabled"
    fi
    if [ "$AUTOLOGIN" = 1 ]; then
        if [ -d /etc/lightdm ]; then
            warn "autologin: anybody at the PC gets the desktop of $USER without a password"
            if ask "Log $USER in automatically at boot (LightDM)?"; then
                run sudo mkdir -p /etc/lightdm/lightdm.conf.d
                if [ "$DRY" = 1 ]; then
                    echo "  [dry-run] write /etc/lightdm/lightdm.conf.d/50-emco-vmc300-autologin.conf"
                else
                    printf '[Seat:*]\nautologin-user=%s\nautologin-user-timeout=0\n' "$USER" \
                        | sudo tee /etc/lightdm/lightdm.conf.d/50-emco-vmc300-autologin.conf >/dev/null
                fi
                getent group autologin >/dev/null && run sudo usermod -aG autologin "$USER"
            fi
            if ask "Turn off screen blanking, screen lock and sleep (control PC)?"; then
                command -v xfconf-query >/dev/null && {
                    run xfconf-query -c xfce4-screensaver -p /saver/enabled -n -t bool -s false || true
                    run xfconf-query -c xfce4-screensaver -p /lock/enabled -n -t bool -s false || true
                    run xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/dpms-enabled -n -t bool -s false || true
                }
                run sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
            fi
        else
            warn "--autologin: LightDM not found, set up automatic login by hand"
        fi
    fi
else
    say "6/6 services: skipped"
fi

say "done"
echo "Start by hand:   linuxcnc $DST_DIR/vmc300.ini      (simulation: linuxcnc $DST_DIR/sim.ini)"
echo "Firmware:        $DST_DIR/firmware/README.md"
