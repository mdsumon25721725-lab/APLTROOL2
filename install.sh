#!/data/data/com.termux/files/usr/bin/bash
pkg update -y
pkg install -y python git iputils
pkg install -y termux-api || true
chmod +x apl
ln -sf "$(pwd)/apl" "$PREFIX/bin/apl"
clear
python3 apl intro
echo ""
echo "  APL Tool installed. All tools are included."
echo "  To start, type: apl"
echo ""
