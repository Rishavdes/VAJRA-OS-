# BadUSB payload library

Fourteen DuckyScript files ship on the SD card under
[`sd_files/BadUSB and BlueDucky/vajra-scripts/`](../sd_files/BadUSB%20and%20BlueDucky/vajra-scripts/).
Plain text, commented, readable by the person being tested — that is the point.

| Level | Scripts | What they prove |
|---|---|---|
| **Beginner** | notepad ping · whoami collect · uninstall prompt | the HID path works, the machine answers questions about itself |
| **Intermediate** | credential prompt · reverse shell · scheduled task | the attack has impact, and it is reversible |
| **Expert** | AMSI bypass · UAC bypass · LSASS dump · DNS exfil | a specific control failed, and here is what to buy instead |

Each file is written so the **client can read it and see exactly what happened**. `02` writes to
the Desktop in the open. `06` deletes the persistence task eleven lines after creating it. `09`
parses the memory dump on the tester's machine, never on theirs. `10` sends a fake string, not a
real file.

The three expert scripts are the ones worth paying for, because each defeats a specific control
and says what to replace it with:

| Script | Defeats | Replace it with |
|---|---|---|
| `07-amsi-bypass` | AMSI string scanning | behaviour monitoring — the strings were clean, the behaviour was not |
| `08-uac-bypass` | UAC prompt | a separate admin account; UAC is a prompt, not a boundary |
| `09-lsass-dump` | credential protection in RAM | Credential Guard, and LAPS so one hash is not a domain |
| `10-dns-exfil` | outbound firewall | DNS logging with rate limits — port 53 always gets out |
| `11-domain-takeover` | nothing on the host — the *network* | LAPS, SMB signing, and never reusing a local admin password |
| `12-broadcast-all-pcs` | nothing — a dialog box only | UAC remote restrictions, and why "same password" is not enough |
| `13-lab-full-takeover` | your own lab only | what a real intrusion leaves behind, and how to clean it |
| `14-user-to-domainadmin` | not knowing the admin password | one hash out of one machine opens every host — and the fix is LAPS |

### One laptop is not the target. The network is.

`11` is the answer to "I plug it into one wired PC — do I get everything?" The honest chain
takes **13 links**, and only two of them happen on the machine the cable touches:

```
LSASS hash  →  reuse it elsewhere  →  no LAPS means it works everywhere
            →  a domain admin logs on somewhere  →  their hash is now in RAM
            →  we answer a name lookup  →  they send us NetNTLMv2
            →  relay or crack it  →  SYSTEM  →  machine account
            →  read the AD database  →  domain admin
```

Links 2, 3 and the middle of 5 need **a human sitting at the machine and time**. Links 6–8 take
**ninety seconds**. That difference is the whole reason people confuse "one laptop" with "the
building" — the last three links are fast, they just are not the first three.

The script collects, sets up link 6, and **stops**. Cracking and relaying happen on the tester's
machine, because a tool that does both by itself is a weapon rather than a report.

Full notes and the before-you-run checklist:
[`vajra-scripts/README.md`](../sd_files/BadUSB%20and%20BlueDucky/vajra-scripts/README.md)

---
