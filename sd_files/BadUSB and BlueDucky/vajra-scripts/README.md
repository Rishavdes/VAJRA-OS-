# VAJRA BadUSB scripts

Fourteen scripts, three levels. Copy this folder to the SD card. On the device:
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
| `12-broadcast-all-pcs.txt` | nothing — it only shows a dialog box | **safe**: every PC on the LAN gets a message box, at the same time |
| `13-lab-full-takeover.txt` | your own lab only | what a real intrusion leaves behind, and how to clean it |
| `14-user-to-domainadmin.txt` | not knowing the admin password | **the hash is the same on every machine — so take it from the one you can log into** |

---

## How the device connects (the USB question)

BadUSB uses **one cable: USB-A to USB-C, data pins**. The device appears to the PC as a
**USB keyboard**. Not a network adapter, not a disk, not a serial port.

That matters for what comes next:

```
VAJRA  --USB cable-->  PC you are sitting at
                          |
                          +-- this PC is already on the office router
                          |
                          +-- the payload runs HERE, on this PC
                          |
                          +-- so it can reach every other PC on that router
```

**The device does not need a network connection of its own.** It cannot reach the network
directly — but the PC it is plugged into already can, and the payload runs on that PC. That is
the whole trick, and it is why "same router, same password" is the interesting scenario.

Two practical notes:

- **No laptop needed to launch it.** Plug VAJRA into any open, logged-in PC and run the script
  from the device's own screen.
- **The PC must be unlocked.** On a lock screen Windows limits what a HID keyboard can do, and
  an admin's locked session is not reachable with a keyboard alone.
- **No ethernet needed on the device.** Wi-Fi if you want the device itself online (LAN recon),
  USB if you want to type. Different jobs, different cable.

### What you actually need: a credential, not a password

These get confused constantly, so plainly:

| Goal | What you need |
|---|---|
| Type on the PC the device is plugged into | **nothing** — that is physical access |
| Run code as *that logged-in user* on that PC | **nothing** |
| Run code as **admin** on that PC | an admin credential **for that PC** |
| Run code on **other PCs** | an admin credential **that is valid there** |

"Nothing" is doing a lot of work in the first two rows, and it is the reason BadUSB exists at
all: a keyboard needs no permission.

But the moment you want to reach a **different** machine, you need something that machine
accepts. That something is a **credential** — and a credential is not always a password:

| Form | How you get it | Does it work remotely |
|---|---|---|
| The plaintext password | you were given it, or you cracked a hash | yes |
| An **NTLM hash** | LSASS dump (script `09`) | **yes** — "pass the hash", no cracking needed |
| A **Kerberos ticket** | a domain session | yes, until it expires |
| The user's own session token | you are logged in as them | only with the *filtered* rights above |

So the accurate sentence is: **you need a credential that is an administrator on the target.**
A hash is enough. A password is one way to have a hash. Cracking is optional.

### Where the password sits in the script

`schtasks` shows it plainly:

```
schtasks /s 192.168.1.10 /u Administrator /p 123 /create ...
                              ^^^^^^^^^^^^^^^^
                              this is the credential
```

Leave `/u` and `/p` off and it uses **your current session token** instead — which is exactly the
filtered token Gate 3 gives you, so it fails for the same reason, with a less obvious error.

### In your lab, versus in a real network

**In your lab:** you set `123` yourself, so yes — you already have it. Nothing to steal, and
nothing to learn from stealing it. That is why the first thing to do with script `12` is change
one machine's password and watch that one go quiet. The silence is the lesson.

**In a real network:** nobody gives you the admin password. That is the entire reason script
`09` exists — you take the hash out of LSASS memory and use it without ever knowing the
password. **Stealing a credential and knowing a password are different jobs**, and only one of
them is blocked by a password policy.

### "All PCs have the same password — is that enough?"

No, and this surprises people. Three gates, and Windows shuts the third one by default:

| Gate | What it needs | Usually |
|---|---|---|
| 1 | port 445 reachable | open in a lab, blocked by the Windows firewall on a Public profile |
| 2 | the account is an administrator on the target | often true in a lab image |
| 3 | **UAC remote restrictions** | **shut by default** |

Gate 3 is the one that stops every copy-paste "hack all PCs" script you have seen. A **local**
admin account connecting over the network gets a **filtered token** — it can authenticate, but
it cannot execute anything elevated. `Access is denied`, nothing else.

Two ways past it, both things an admin chose to do:

- use the **built-in Administrator** account (RID 500), which is exempt
- set `LocalAccountTokenFilterPolicy = 1` on the targets

If neither is in place, the script reports failure and changes nothing. **That is the finding**,
not a bug: those machines are the only ones on the network configured correctly.

Script `12` prints exactly this, and only shows a dialog box, so the blast radius is a message
someone closes.


---

## "I know my user password. I do not know the admin password."

This is the most common real position, and it has a real answer.

**The insight:** if every machine shares one administrator password, then the **hash** of that
password is also the same on every machine. And the hash is sitting in the **SAM database of
your own PC** — the one you are allowed to log into.

You do not need the password. You need the hash, and you have legitimate access to a place
where it is stored.

### First, one question

```
net localgroup administrators
```

| Your username is in that list | Your username is not in that list |
|---|---|
| **You are already a local admin.** Windows runs you with a filtered token until you click UAC. A bypass removes the prompt — **no password needed.** | You are a standard user. A bypass will not help. You need a credential from somewhere. |

**Case A is far more common than people expect.** Try it before assuming you need to steal
anything.

### The chain, in four steps

```
1  UAC bypass            -> unfiltered admin token on your own PC   (no password)
2  service as SYSTEM     -> sc create, reg save SAM + SYSTEM       (no password)
3  parse on your machine -> impacket-secretsdump -> the NTLM hash
4  use the hash          -> pass-the-hash, or crack it once
```

Step 4 is where the shared password becomes expensive for the client:

- **pass the hash** — `psexec -hashes :HASH Administrator@target`. No cracking. Works where the
  built-in Administrator (RID 500) is enabled, because RID 500 is exempt from UAC remote
  restrictions.
- **crack once** — because the hash is identical everywhere, one successful crack gives the real
  password for **every machine in the building**.

**One hash out of one machine is the whole network**, and the reason is not a bug — it is that
nobody changed the password after imaging.

### What to put in the report

> A single workstation yielded the NTLM hash of the shared local administrator account. Because
> that password is identical across all imaged hosts, the hash authenticates to every one of them.
> No password was cracked and no exploit was used.

The fix is one sentence too: **LAPS**. Every machine gets its own random local admin password,
stored in AD, so one hash is worth exactly one machine.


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
