# APLTROOL2

One place for all your tools in Termux. Install once and every tool is included.

## Install
```
pkg install git
git clone https://github.com/mdsumon25721725-lab/APLTROOL2
cd APLTROOL2
bash install.sh
```

## Usage
```
apl              # logo + command box, enter a number to run a tool
apl list         # show the command box
apl netcheck     # network check (ports, devices, ping, DNS)
apl devinfo      # phone health and hardware info
apl speaker      # Bluetooth speaker / sound control
apl files        # send and receive files (Bluetooth, Wi-Fi, USB help)
apl update       # upgrade APL Tool (new tools and fixes)
```

## Included tools
1. netcheck - network check (ports, devices, ping, DNS)
2. devinfo - phone health (battery, storage, RAM, CPU, health check)
3. speaker - volume, sound test, media keys, Bluetooth on/off
4. files - send/receive files: Bluetooth share, Wi-Fi/hotspot, USB help

Install the Termux:API app (F-Droid) for battery info and volume control.
Bluetooth on/off and media keys need root or ADB permission on many phones.

## Adding a new tool
1. Add the tool file to the repo
2. Add an entry in `tools.json`

Use only on your own network and your own devices.
