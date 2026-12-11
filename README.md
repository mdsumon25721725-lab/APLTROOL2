# APL Tool

One place for all your tools in Termux. Install APL Tool once and every tool is included.

## Install
```
pkg install git
git clone https://github.com/YOUR-USERNAME/apl-tool
cd apl-tool
bash install.sh
```

## Usage
```
apl              # menu with serial numbers, enter a number to run a tool
apl list         # list tools
apl netcheck     # run a tool directly
apl update       # get new tools and updates
```

## Included tools
1. netcheck - network check tool (ports, devices, ping, DNS)

## Adding a new tool
1. Put the tool in `tools/<name>/`
2. Add an entry in `tools.json`

Use only on your own network and your own devices.
