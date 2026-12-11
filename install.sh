#!/data/data/com.termux/files/usr/bin/bash
pkg update -y
pkg install -y python git iputils
chmod +x apl
ln -sf "$(pwd)/apl" "$PREFIX/bin/apl"
echo ""
echo "APL Tool installed. All tools are included."
echo "To start, type: apl"
