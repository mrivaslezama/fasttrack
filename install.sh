#!/bin/bash
# FastTrack v4.0 - Termux Installation Script
# Installs fasttrack as a command-line game

set -e

INSTALL_DIR="$PREFIX/share/fasttrack"
BIN_DIR="$PREFIX/bin"
TERMUX_DIR="$HOME/.local/share/fasttrack"

echo "╔══════════════════════════════════════╗"
echo "║  FastTrack v4.0 - Hacking Koans     ║"
echo "║  Termux Installation                ║"
echo "╚══════════════════════════════════════╝"
echo ""

# Detect Termux
if [ -d "/data/data/com.termux" ]; then
    echo "[*] Termux detected"
    INSTALL_DIR="$PREFIX/share/fasttrack"
    BIN_DIR="$PREFIX/bin"
elif [ -d "$HOME/.termux" ]; then
    echo "[*] Termux environment detected"
    INSTALL_DIR="$HOME/.local/share/fasttrack"
    BIN_DIR="$HOME/.local/bin"
else
    echo "[*] Standard Linux environment"
    INSTALL_DIR="$HOME/.local/share/fasttrack"
    BIN_DIR="$HOME/.local/bin"
fi

echo "[*] Install directory: $INSTALL_DIR"
echo "[*] Binary directory: $BIN_DIR"
echo ""

# Create directories
echo "[*] Creating directories..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# Copy files
echo "[*] Installing FastTrack files..."
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

cp "$SCRIPT_DIR/fasttrack.py" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/core" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/tools" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/machines" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/guides" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/HOWTOPLAY.md" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/README.md" "$INSTALL_DIR/"

# Create wrapper script
echo "[*] Creating fasttrack command..."
cat > "$BIN_DIR/fasttrack" << 'WRAPPER'
#!/bin/bash
# FastTrack v4.0 - Hacking Koans launcher

INSTALL_DIR="${FASTTRACK_DIR:-$HOME/.local/share/fasttrack}"

if [ ! -d "$INSTALL_DIR" ]; then
    # Try Termux prefix
    INSTALL_DIR="${PREFIX:-/usr}/share/fasttrack"
fi

if [ ! -f "$INSTALL_DIR/fasttrack.py" ]; then
    echo "Error: FastTrack not found at $INSTALL_DIR"
    echo "Please reinstall or set FASTTRACK_DIR environment variable"
    exit 1
fi

cd "$INSTALL_DIR"
python3 fasttrack.py "$@"
WRAPPER

chmod +x "$BIN_DIR/fasttrack"

# Create uninstall script
cat > "$BIN_DIR/fasttrack-uninstall" << 'UNINSTALL'
#!/bin/bash
echo "Uninstalling FastTrack v4.0..."
INSTALL_DIR="${FASTTRACK_DIR:-$HOME/.local/share/fasttrack}"
rm -rf "$INSTALL_DIR"
rm -f "$HOME/.local/bin/fasttrack"
rm -f "$HOME/.local/bin/fasttrack-uninstall"
echo "FastTrack has been uninstalled."
UNINSTALL

chmod +x "$BIN_DIR/fasttrack-uninstall"

# Install Python dependencies (minimal)
echo "[*] Checking Python..."
if command -v python3 &>/dev/null; then
    echo "[*] Python3 found: $(python3 --version)"
else
    echo "[!] Python3 not found. Installing..."
    if command -v pkg &>/dev/null; then
        pkg install python -y
    elif command -v apt &>/dev/null; then
        apt install python3 -y
    fi
fi

echo ""
echo "╔══════════════════════════════════════╗"
echo "║  Installation Complete!              ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "Run FastTrack with:"
echo ""
echo "  fasttrack"
echo ""
echo "Or manually:"
echo ""
echo "  cd $INSTALL_DIR && python3 fasttrack.py"
echo ""
echo "To uninstall:"
echo ""
echo "  fasttrack-uninstall"
echo ""
