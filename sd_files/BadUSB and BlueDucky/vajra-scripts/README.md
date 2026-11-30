# VAJRA BadUSB scripts

Eleven scripts, three levels. Copy this folder to the SD card. On the device:
**BadUSB → pick a script → the target gets a keyboard, not a disk.**

DuckyScript is plain text. Open any file here, read it, change it. There is nothing compiled
and nothing hidden — which is exactly what makes it checkable by the person being tested.

---

## Before you run anything

| | |
|---|---|
| **Cable** | USB-A to USB-C **data** cable into the target. A charge-only cable will power the board and type nothing. |
| **Interface** | BadUSB is a **USB HID keyboard**. If the script types nothing, the target did not enumerate the board as a keyboard — try a different port or a different cable before blaming the script. |
| **First run** | Always run `beginner/01-notepad-ping.txt` first. It proves the HID path works. If that fails, every other script will fail too. |
| **Timing** | `DELAY` values assume a modern Windows machine. On a slow laptop, double every delay. |
| **Recovery** | If a script gets stuck mid-type, unplug the board. Nothing here leaves the machine in a broken state — every script that changes something changes it back, and says where. |

---

## The levels

### Beginner — proof of access

Nothing is changed. These show **that** the attack works.

| Script | What it does |
|---|---|
| `01-notepad-ping.txt` | opens Notepad, types one line. The hardware test. |
| `02-whoami-collect.txt` | writes a plain-text system report to the Desktop. Nothing leaves the machine. |
| `03-clean-uninstall.txt` | opens the uninstall list and stops at the confirm dialog. |

### Intermediate — proof of impact

These change something small, and say so.

| Script | What it does | Reversible |
|---|---|---|
| `04-credential-prompt-phish.txt` | a fake "Windows Security" prompt, waits for a password | yes, nothing is stored by default |
| `05-reverse-shell-callback.txt` | outbound PowerShell TCP session to your listener | yes, process dies on unplug |
| `06-persistence-schtask.txt` | scheduled task at logon, then **deletes it in the same script** | yes, by design |

### Expert — proof that "we have antivirus" is not an answer

These are the ones that matter in a report, because each one defeats a specific control and
tells you what to buy instead.

| Script | Defeats | The finding it produces |
|---|---|---|
| `07-amsi-bypass-staged.txt` | AMSI / Defender string scanning | signatures did not fire; behaviour would have |
| `08-uac-bypass-fodhelper.txt` | UAC prompt | UAC is a prompt, not a boundary |
| `09-lsass-dump.txt` | credential protection in RAM | one laptop becomes a whole domain |
| `10-exfil-over-dns.txt` | outbound firewall | port 53 leaves the building with data on it |
| `11-domain-takeover-15min.txt` | the network, not one machine | **one cable → the whole building**, and why the AV never fired |

---

## Why these are written as they are

A BadUSB script that quietly steals something is worthless to a defender and dangerous to
everyone else. Each script here is written so the **client can read it and see what happened**:

- **`02`** writes to `%USERPROFILE%\Desktop\vajra-whoami.txt` — in the open, named after the tool.
- **`04`** shows a prompt and records that it was shown. It gathers no password unless you
  uncomment the block that does, and that block is commented for a reason.
- **`06`** creates a persistence task and deletes it eleven lines later.
- **`09`** parses the dump on **your** machine, never on theirs.
- **`10`** sends a fake string, not a real file.

The comments say where the line is. Cross it deliberately, in a lab, with the block uncommented —
not by accident on a client's machine.

---

## Before you run any of these

1. **Written authorisation**, naming the machines and the dates.
2. **A named contact** who knows you are on site.
3. **A rollback plan** for anything that persists.
4. **Clean up**, and say in the report that you did.

Scripts `05`, `09` and `10` need infrastructure you control. Change the IP, the port and the
domain before they will do anything, and make sure that infrastructure is yours.

---

## Testing one on your own machine

The fastest way to learn what these do is to run them on a Windows VM you own, with a snapshot
taken first. Watch what appears in Task Manager while it runs — every script here creates at
most one short-lived process, and seeing that process is the lesson.
