#!/bin/bash
set -e

echo "=== RustDesk Ubuntu Client Build Helper ==="
echo "This script helps you install the necessary dependencies and compile RustDesk on Ubuntu."
echo ""
echo "Step 1: Installing system dependencies..."
echo "Running: sudo apt update && sudo apt install -y build-essential clang cmake ninja-build pkg-config libgtk-3-dev libasound2-dev libxdo-dev libpulse-dev libnss3-dev libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev libssl-dev libpam0g-dev libx11-dev libxcb-shape0-dev libxcb-xfixes0-dev libxcb-randr0-dev libxcb-xtest0-dev libvpx-dev libaom-dev libopus-dev libyuv-dev"
echo "Note: If prompted, please enter your sudo password."
echo ""

# sudo apt update
# sudo apt install -y build-essential clang cmake ninja-build pkg-config libgtk-3-dev libasound2-dev libxdo-dev libpulse-dev libnss3-dev libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev libssl-dev libpam0g-dev libx11-dev libxcb-shape0-dev libxcb-xfixes0-dev libxcb-randr0-dev libxcb-xtest0-dev libvpx-dev libaom-dev libopus-dev libyuv-dev

# Check if rustup is installed
if ! command -v cargo &> /dev/null; then
    echo ""
    echo "Step 2: Installing Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
else
    echo "Rust/cargo is already installed."
fi

# Check if flutter is installed
if ! command -v flutter &> /dev/null; then
    echo ""
    echo "Step 3: Installing Flutter..."
    if [ ! -d "$HOME/development/flutter" ]; then
        mkdir -p "$HOME/development"
        git clone https://github.com/flutter/flutter.git -b stable "$HOME/development/flutter"
    fi
    export PATH="$PATH:$HOME/development/flutter/bin"
    flutter doctor
else
    echo "Flutter is already installed."
fi

# Setup flutter rust bridge codegen tool
echo ""
echo "Step 4: Installing flutter_rust_bridge_codegen..."
cargo install flutter_rust_bridge_codegen --version 1.80.0 --locked || true

echo ""
echo "Step 5: Fetching flutter dependencies..."
pushd flutter
flutter pub get
popd

# Generate flutter rust bridge bindings
echo ""
echo "Step 6: Generating bindings..."
flutter_rust_bridge_codegen --rust-input ./src/flutter_ffi.rs --dart-output ./flutter/lib/generated_bridge.dart

# Build RustDesk
echo ""
echo "Step 7: Building RustDesk Client..."
chmod +x res/DEBIAN/postinst res/DEBIAN/postrm res/DEBIAN/preinst res/DEBIAN/prerm
export CXXFLAGS="-include cstdint"
export PKG_CONFIG_PATH="$PWD/pkgconfig:$PKG_CONFIG_PATH"
python3 build.py --flutter

echo ""
echo "=== Build Complete! ==="
echo "The compiled .deb package is located in the root of the project folder."
