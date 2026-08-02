# FastTrack v4.0 - Hacking Koans
# Interactive pentesting trainer inspired by Ruby Koans
# Package for Termux User Repository (TUR)

TERMUX_PKG_HOMEPAGE=https://github.com/mrivaslezama/fasttrack
TERMUX_PKG_DESCRIPTION="Interactive pentesting trainer inspired by Ruby Koans. Teaches the full HTB/OSCP kill chain through progressive challenges."
TERMUX_PKG_LICENSE="MIT"
TERMUX_PKG_MAINTAINER="@mrivaslezama"
TERMUX_PKG_VERSION=4.0.0
TERMUX_PKG_SRCURL=https://github.com/mrivaslezama/fasttrack/archive/refs/heads/main.tar.gz
TERMUX_PKG_SHA256=SKIP_CHECKSUM
TERMUX_PKG_DEPENDS="python"
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_BUILD_IN_SRC=true

termux_step_make() {
    echo "No compilation needed (pure Python)"
}

termux_step_make_install() {
    local(pkg_dir="$TERMUX_PREFIX/share/fasttrack")
    mkdir -p "$pkg_dir"
    
    # Copy game files
    cp fasttrack.py "$pkg_dir/"
    cp -r core "$pkg_dir/"
    cp -r tools "$pkg_dir/"
    cp -r machines "$pkg_dir/"
    cp -r guides "$pkg_dir/"
    cp HOWTOPLAY.md "$pkg_dir/"
    cp README.md "$pkg_dir/"
    
    # Create launcher script
    mkdir -p "$TERMUX_PREFIX/bin"
    cat > "$TERMUX_PREFIX/bin/fasttrack" << 'EOF'
#!/bin/bash
cd "$PREFIX/share/fasttrack"
python3 fasttrack.py "$@"
EOF
    chmod 755 "$TERMUX_PREFIX/bin/fasttrack"
    
    # Create uninstall script
    cat > "$TERMUX_PREFIX/bin/fasttrack-uninstall" << 'EOF'
#!/bin/bash
echo "Uninstalling FastTrack v4.0..."
rm -rf "$PREFIX/share/fasttrack"
rm -f "$PREFIX/bin/fasttrack"
rm -f "$PREFIX/bin/fasttrack-uninstall"
echo "Done."
EOF
    chmod 755 "$TERMUX_PREFIX/bin/fasttrack-uninstall"
}
