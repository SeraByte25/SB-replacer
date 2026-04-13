#!/usr/bin/env bash

# ─── Config ─────────────────────────────────────────────────────────────────

TOOL_NAME="sb_replacer"
TOOL_VERSION="1.2"
SCRIPT_SRC="sb_replacer.py"
INSTALL_BIN="/usr/local/bin/${TOOL_NAME}"
MAN_SRC="${TOOL_NAME}.1"
MAN_DIR="/usr/share/man/man1"
MAN_DST="${MAN_DIR}/${TOOL_NAME}.1"

# ─── Colors ─────────────────────────────────────────────────────────────────

R="\033[91m"
G="\033[92m"
Y="\033[93m"
C="\033[96m"
GRAY="\033[90m"
BOLD="\033[1m"
RESET="\033[0m"

info()  { echo -e "${C}[*]${RESET} $1"; }
ok()    { echo -e "${G}[+]${RESET} $1"; }
warn()  { echo -e "${Y}[!]${RESET} $1"; }
err()   { echo -e "${R}[x]${RESET} $1"; }

# ─── Banner ─────────────────────────────────────────────────────────────────

print_banner() {
    echo -e "
${C}${BOLD}   ___  ___     ___            __
  / __|| _ )   | _ \\ ___  _ __ | | __ _ __ ___  _ _
  \\__ \\| _ \\   |   // -_)| '_ \\| |/ _\` |/ _/ -_)| '_|
  |___/|___/   |_|_\\\\___|| .__/|_|\\__,_|\\__\\___|_|
                          |_|${RESET}
${GRAY}  Installer · v${TOOL_VERSION}${RESET}
"
}

# ─── Root check ─────────────────────────────────────────────────────────────

check_root() {
    if [[ $EUID -ne 0 ]]; then
        err "This installer requires root privileges."
        echo -e "  ${GRAY}Run: sudo ./install.sh${RESET}"
        exit 1
    fi
}

# ─── Uninstall ───────────────────────────────────────────────────────────────

uninstall() {
    print_banner
    info "Uninstalling ${BOLD}${TOOL_NAME}${RESET}..."
    echo ""

    local removed=0

    if [[ -f "$INSTALL_BIN" ]]; then
        rm -f "$INSTALL_BIN"
        ok "Removed binary: ${BOLD}${INSTALL_BIN}${RESET}"
        removed=1
    else
        warn "Binary not found: ${INSTALL_BIN}"
    fi

    if [[ -f "$MAN_DST" ]]; then
        rm -f "$MAN_DST"
        mandb -q 2>/dev/null
        ok "Removed man page: ${BOLD}${MAN_DST}${RESET}"
        removed=1
    else
        warn "Man page not found: ${MAN_DST}"
    fi

    echo ""
    if [[ $removed -eq 1 ]]; then
        ok "${BOLD}${TOOL_NAME}${RESET} uninstalled successfully."
    else
        warn "Nothing to uninstall."
    fi
}

# ─── Install ─────────────────────────────────────────────────────────────────

install() {
    print_banner
    info "Installing ${BOLD}${TOOL_NAME}${RESET} v${TOOL_VERSION}..."
    echo ""

    # Check source script exists
    if [[ ! -f "$SCRIPT_SRC" ]]; then
        err "Source file not found: ${BOLD}${SCRIPT_SRC}${RESET}"
        echo -e "  ${GRAY}Make sure you run this from the sb_replacer directory.${RESET}"
        exit 1
    fi

    # Check python3
    if ! command -v python3 &>/dev/null; then
        err "python3 is not installed or not in PATH."
        exit 1
    fi

    # If already installed, ask before overwriting
    if [[ -f "$INSTALL_BIN" ]]; then
        warn "${BOLD}${TOOL_NAME}${RESET} is already installed at ${INSTALL_BIN}"
        echo -ne "${Y}[?]${RESET} Overwrite? (y/N): "
        read -r answer
        if [[ ! "$answer" =~ ^[Yy]([Ee][Ss])?$ ]]; then
            warn "Installation cancelled."
            exit 0
        fi
    fi

    # Install binary
    info "Copying script to ${BOLD}${INSTALL_BIN}${RESET}..."
    cp "$SCRIPT_SRC" "$INSTALL_BIN"
    chmod +x "$INSTALL_BIN"
    ok "Binary installed: ${BOLD}${INSTALL_BIN}${RESET}"

    # Install man page if source exists
    if [[ -f "$MAN_SRC" ]]; then
        info "Installing man page..."
        mkdir -p "$MAN_DIR"
        cp "$MAN_SRC" "$MAN_DST"
        gzip -f "$MAN_DST"
        mandb -q 2>/dev/null
        ok "Man page installed: ${BOLD}${MAN_DST}.gz${RESET}"
    else
        warn "Man page source not found (${MAN_SRC}), skipping."
        echo -e "  ${GRAY}You can create it later and re-run the installer.${RESET}"
    fi

    # Verify
    echo ""
    info "Verifying installation..."
    if command -v "$TOOL_NAME" &>/dev/null; then
        ok "${BOLD}${TOOL_NAME}${RESET} is ready. Try it:"
        echo -e "  ${C}${TOOL_NAME} -h${RESET}"
        echo -e "  ${C}${TOOL_NAME} -f file.txt -s old:new${RESET}"
    else
        warn "Installed but not found in PATH. Try opening a new terminal."
    fi

    echo ""
    ok "Done."
}

# ─── Entry point ─────────────────────────────────────────────────────────────

case "$1" in
    --uninstall|-u)
        check_root
        uninstall
        ;;
    --help|-h)
        echo -e "Usage: sudo ./install.sh [option]"
        echo -e ""
        echo -e "  (no option)     Install ${TOOL_NAME}"
        echo -e "  --uninstall     Remove ${TOOL_NAME} from the system"
        echo -e "  --help          Show this message"
        ;;
    "")
        check_root
        install
        ;;
    *)
        err "Unknown option: $1"
        echo -e "  ${GRAY}Use --help for usage.${RESET}"
        exit 1
        ;;
esac
