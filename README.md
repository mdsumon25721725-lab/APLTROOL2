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
apl                  # logo + command box (type a tool name + Enter)
apl network          # ports, devices, ping, DNS     (aliases: net, netcheck)
apl phone            # phone health and hardware     (aliases: info, devinfo)
apl bluetooth        # Bluetooth speaker control     (aliases: bt, speaker)
apl files            # send and receive files
apl speed            # internet speed test
apl update           # upgrade APL Tool (new tools and fixes)
apl list             # show the command box
```

## Quick actions (no menu)
```
apl network ip        apl network devices     apl network ping
apl phone battery     apl phone health        apl phone storage
apl bluetooth on      apl bluetooth off       apl bluetooth up
apl bluetooth down    apl bluetooth volume 8  apl bluetooth test
apl files received    apl files share         apl files receive
```
Inside any menu you can type a word (or just its first letters) instead of a number.

## Notes
- Install the Termux:API app (F-Droid) for battery info, volume and sharing.
- Bluetooth on/off and media keys need root or ADB permission on many phones.
  If Android refuses, the tool opens Bluetooth settings for you.

## Adding a new tool
1. Add the tool file to the repo
2. Add an entry in `tools.json`

Use only on your own network and your own devices.
