# APLTROOL2

One place for all your tools in Termux. Install once and every tool is included.

## Install
```
pkg install git
git clone https://github.com/mdsumon25721725-lab/APLTROOL2
cd APLTROOL2
bash install.sh
```

## Commands
```
apl                    # logo + commands, type a command and press Enter
apl network            # network tools         (aliases: net, netcheck)
apl network scan       # scan my Wi-Fi devices
apl network ports      # port scan my phone
apl phone              # phone health          (aliases: info, devinfo)
apl phone battery      # battery level and health
apl bluetooth          # Bluetooth + speaker   (aliases: bt, speaker)
apl bluetooth on       # turn Bluetooth ON  (off, up, down, test ...)
apl files              # send and receive files
apl files receive      # get files over Wi-Fi
apl speed              # internet speed test
apl wifi               # Wi-Fi security check
apl router             # router weak-point check (your own)
apl network deepscan   # scan all 1024 ports, nmap-style
apl network nmap       # install / run real nmap (own IP only)
apl desktop            # full GUI desktop, like Kali (VNC)
apl security           # audit, antivirus, web & password test
apl security audit     # Lynis system audit
apl security virus     # ClamAV virus scan
apl security web       # Nikto scan (your own website)
apl security password  # Test password strength (Hashcat)
apl power               # root-like abilities, no root (ADB)
apl power pair          # connect wireless debugging
apl note                # quick notes on this phone
apl calc                # calculator and unit converter
apl genpass             # generate a strong password
apl qr                  # make a QR code
apl site                # check a website + SSL certificate
apl download            # download a file or video
apl geoip               # look up an IP's rough location
apl clean               # clear cache and junk files
apl backup              # zip a folder with a timestamp
apl hash                # checksum a file (verify downloads)
apl torch               # flashlight on/off
apl notify              # send yourself a notification
apl clip                # get/set the clipboard
apl weather             # quick weather lookup
apl contacts            # search your own contacts
apl sms                 # view recent messages (read-only)
apl vibrate             # vibrate the phone
apl brightness          # set screen brightness
apl cooler              # keep the phone cooler for gaming
apl kali                 # real Kali Linux terminal, no root
apl desktop start      # start the desktop
apl desktop stop       # stop the desktop
apl update             # upgrade APL Tool
apl list               # show the 10 featured commands
apl list all           # show every tool (there are 28!)
```
Inside any menu type a word (or its first letters) instead of a number.

## Notes
- `apl desktop` needs a VNC viewer app (e.g. bVNC) to connect to.
- Install the Termux:API app (F-Droid) for battery info, volume and sharing.
- Bluetooth on/off and media keys need root or ADB permission on many phones.
  If Android refuses, the tool opens Bluetooth settings for you.

## Adding a new tool
1. Add the tool file to the repo
2. Add an entry in `tools.json`

Use only on your own network and your own devices.
