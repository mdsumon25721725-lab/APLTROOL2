#!/data/data/com.termux/files/usr/bin/bash
pkg update -y
pkg install -y python git iputils
pkg install -y termux-api || true
chmod +x apl
ln -sf "$(pwd)/apl" "$PREFIX/bin/apl"
clear
cat << 'LOGO'

    _    ____  _
   / \  |  _ \| |
  / _ \ | |_) | |
 / ___ \|  __/| |___
/_/   \_\_|   |_____|

      T  O  O  L   M  A  N  A  G  E  R

LOGO
echo "  APL Tool installed. All tools are included."
echo "  To start, type: apl"
echo ""
