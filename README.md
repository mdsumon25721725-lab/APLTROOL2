# APL Tool

One place for all your tools in Termux. Install APL Tool once and every tool is included.

## Install
```
pkg install git
git clone https://github.com/mdsumon25721725-lab/APLTROOL2
cd APLTROOL2
bash install.sh
```

## Usage
```
apl              # menu with serial numbers, enter a number to run a tool
apl list         # list tools
apl netcheck     # run a tool directly
apl devinfo      # phone health and hardware info
apl update       # upgrade APL Tool (new tools and fixes)
```

## Included tools
1. netcheck - network check (ports, devices, ping, DNS)
2. devinfo - phone health (battery, storage, RAM, CPU, health check)

For battery details install the Termux:API app (F-Droid) as well.

## Adding a new tool
1. Add the tool file to the repo
2. Add an entry in `tools.json`

Use only on your own network and your own devices.
