# FastTrack - Termux Package

## Installation Options

### Option 1: Termux User Repository (TUR)

```bash
# Add TUR repository
pkg install tur-repo

# Install fasttrack
pkg install fasttrack

# Run
fasttrack
```

### Option 2: Manual Install (Recommended)

```bash
# Clone the repository
git clone https://github.com/mrivaslezama/fasttrack.git
cd fasttrack

# Install
chmod +x install.sh
./install.sh

# Run
fasttrack
```

### Option 3: pip Install

```bash
# Clone
git clone https://github.com/mrivaslezama/fasttrack.git
cd fasttrack

# Install with pip
pip install .

# Run
fasttrack
```

## Why not `pkg install fasttrack` from official repos?

Termux's official package repository does not accept pentesting/security
training tools. FastTrack is available through:

1. **Termux User Repository (TUR)** - Community-maintained
2. **Direct installation** - Clone and run

## Uninstall

If installed via TUR:
```bash
pkg uninstall fasttrack
```

If installed manually:
```bash
fasttrack-uninstall
```

## Requirements

- Python 3.8+
- Termux (Android) or Linux

## Links

- GitHub: https://github.com/mrivaslezama/fasttrack
- Issues: https://github.com/mrivaslezama/fasttrack/issues
