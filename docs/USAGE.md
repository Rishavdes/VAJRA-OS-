# Menus

What each screen does, and what it is for in practice.


## Main menu

| Item | What it does in real life | Example |
|---|---|---|
| **Sub-GHz** | Records and replays 300–928 MHz remote signals — gates, car fobs, doorbells, sensors | Clone your own gate remote so a second one opens it |
| **2.4 GHz** | Scans and talks to NRF24 traffic | Check whether your wireless mouse is encrypted |
| **RFID 125 kHz** | Reads EM4100-family tags | Read the ID of an old office fob you own |
| **NFC 13.56 MHz** | Reads, writes and emulates MIFARE / NTAG / FeliCa | Back up your own access tag before you lose it |
| **Infrared** | Learns and replays IR commands | One device instead of five remotes on the table |
| **Signal Gen** | Outputs a real RF sine wave, 8 kHz–160 MHz | Feed a signal into a radio you are testing |
| **BadUSB** | Plugs in as a USB keyboard and types a script | Type a long command sequence on a locked-down PC |
| **Wi-Fi** | Scans, analyses and audits Wi-Fi | Find out how weak your own router's password really is |
| **Bluetooth** | BLE scan, spam, HID | Locate a lost BLE tracker |
| **iButton** | Reads, writes, emulates 1-Wire keys | Copy your own RW1990 key |
| **Config** | Brightness, sound, haptics, theme, self-test | Turn the motor off in a quiet room |
| **About** | Board, flash, PSRAM, uptime, heap | Confirm you flashed the right build |

## Sub-GHz

| Item | What it does | Example |
|---|---|---|
| **Record** | Captures a raw signal and saves it to flash | Learn the remote for your building's gate |
| **Replay** | Sends a saved signal back out | Open the gate with the VAJRA instead of the remote |
| **Saved Signals** | List, rename, delete captures | Keep gate / car / doorbell in separate slots |
| **Frequency Scan** | Sweeps the three bands and shows RSSI | Find which band your neighbour's sensor uses |
| **Spectrum** | Live bar graph of the whole band | See whether the 433 band is busy before recording |
| **Brute Force** | Tries every code in a protocol family | Recover a remote whose code you lost, on **your own** device |
| **Jammer** | Transmits noise on one frequency | Testing only — legally restricted in most places |

## NFC

| Item | What it does | Example |
|---|---|---|
| **Read Tag** | Type, UID, ATQA, SAK, sectors | Identify an unknown card |
| **Saved Dumps** | Stored dumps in flash | Keep a backup of your own tag |
| **Write** | Writes a blank NTAG / MIFARE | Make a spare copy of your own tag |
| **Emulate** | Pretends to be a card | Use VAJRA as the card, no phone needed |
| **MIFARE** | Key recovery with default + nested keys | Check your own tag's security |
| **EMV / Bank** | Reads public data only, stores nothing | Check what a contactless card exposes |

## Wi-Fi

| Item | What it does | Example |
|---|---|---|
| **Scan APs** | Lists networks, channels, encryption | Survey your own neighbourhood |
| **Deauther** | Disconnects clients from **your** AP | Prove your network is vulnerable to a client kick |
| **Evil Portal** | Captive-portal page for awareness training | Show staff how easy a fake login looks |
| **Karma** | Answers probe requests | See which networks your phone keeps asking for |
| **Packet Sniffer** | Captures 802.11 frames | Diagnose your own network |
| **Wifite** | Automates handshake capture | Audit your own WPA password strength |
| **Netcut** | ARP flood on **your** network | Demonstrate ARP spoofing on a lab network |

---
