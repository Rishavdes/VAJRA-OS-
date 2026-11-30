# How a VAJRA card assessment runs

A client hiring an assessment asks a fair question: *"why should I pay for a report I
cannot verify, and why should I trust you?"* This document is the answer, in the order the
work actually happens.

---

## The problem with a report-only result

"Your cards are cloneable" is a sentence. Sentences are cheap. A client who is being asked
to spend money — and in the case of a building, to reissue every access card — needs more
than a sentence. They need to see it.

The honest position is this: **an assessment that refuses to demonstrate the finding is
worth less than one that does.** Not because the client is suspicious, but because
"trust me" is not a security deliverable.

---

## The three stages

### Stage 1 — Audit (read-only, no consent needed)

Runs first, always, on any card the client hands over.

| What we do | What it produces |
|---|---|
| Identify the card (UID, ATQA, SAK, family) | "This is MIFARE Classic 1K" / "This is DESFire EV2" |
| Enumerate applications and files where the card exposes them | What exists, unauthenticated |
| Test whether published factory keys still work | **The finding** |

Typical findings:

```
FAIL  MIFARE Classic 1K, sector 0 still accepts FFFFFFFFFFFF
      Anyone with a Rs 300 writer can carry this building.

PASS  DESFire EV2, factory keys rejected, AES session required
      This card cannot be cloned with handheld equipment. Leave it alone.
```

Stage 1 never writes to the card, never alters state, and is the same thing any terminal
that talks to the card can see. It is safe to run on every card in the building.

**But a FAIL line is still just a line.**

---

### Stage 2 — Proof of concept (write, with consent)

This is what closes an engagement, and it is why
[`src/modules/vajra/vajra_poc_clone.cpp`](../src/modules/vajra/vajra_poc_clone.cpp) exists.

**Before anything is written, the operating code requires two things to be true:**

1. `iOwnThisCard` — the card in the reader is the client's property.
2. `iHaveWrittenPermissionForTheTargetSystem` — the client has said, on the record, that
   reproducing a credential for their own system is what they are asking for.

Both are set by a two-step confirmation in the UI, not by a config file. There is no
"remember this" option.

**Then, with the client watching:**

```
1.  Original card on the reader      -> dump the sectors we hold keys for
2.  "Take it off. Put the blank on." -> the operator physically swaps cards
3.  Write the dump                   -> onto the blank only
4.  Original card back on the reader -> not written, ever (code refuses: guard 5)
5.  Walk to the door with the blank  -> it opens, or it does not
```

Step 5 is the deliverable. Either the door opens — and the client has seen their own card
fail in front of them — or it does not, and we have learned something the report could not
tell them.

**The code refuses to write in four situations:**

| Guard | Refuses when |
|---|---|
| 5 | The card in the reader is the same UID as the source — never write onto the original |
| 4 | Nothing was read — never invent data |
| 3 | The source is not a MIFARE Classic family card |
| 2 | The card is ISO-DEP (payment, transit, smart credential) |

---

### Stage 3 — Report, handed to the owner

Written for the person who has to fix it, not for the person who did the test.

```
SCOPE         12 access cards, main entrance + 3 internal doors
FINDING       MIFARE Classic 1K, factory keys in use, 12 of 12 cards
PROOF         Cloned card 4 in the client's presence, 14 Nov, door 2 opened
RISK          Any person with Rs 300 of hardware can carry this building
FIX           1. Migrate to DESFire EV2 or iCLASS SE
              2. Until then: door contact + camera on door 2, guard on nights
              3. Reissue all 12 cards after migration
VERIFY         Re-run this assessment after migration. Expected result: PASS.
```

The report goes to the owner. It does not go anywhere else. The dump file is deleted from
the device at the end of the engagement, in front of the client, and that is recorded.

---

## What is refused, and why the line sits where it does

**Refused:**

- Any payment card. EMV cannot be cloned on this hardware — the maths holds — and reading
  one for any purpose other than the cardholder's own is not a service this project offers.
- Transit and government passes (NCMC, metro, bus). Same reason. These are cryptographic and
  centrally authorised; a clone is not the threat model, and pretending otherwise would be
  selling a client a solution to a problem they do not have.
- Any card or system the client does not own, or has not put in writing.
- Extracting a key the assessor was not given. Keys come from the client or they do not
  exist. (Portable side-channel key recovery is a different discipline with different
  equipment; it is not implemented here.)

**Not refused:**

- An office, hostel, gym, apartment or campus access card on MIFARE Classic.
- Proving, in front of the owner, that such a card is cloneable.

### Why that split is real, and not just convenient

Because it tracks the actual threat model.

A DESFire transit card **cannot** be cloned by anyone with a handheld. There is nothing to
demonstrate, and offering to demonstrate it would be selling reassurance about a door that is
already locked.

A MIFARE Classic building card **can** be cloned by anyone with ₹300 of parts and no skill.
The owner's only protection is not knowing. Taking that unknown away from them — by showing
them, with their permission — is the entire service.

---

## The sentence that goes in the contract

> The assessor will demonstrate the finding on the client's own hardware, in the client's
> presence, using a blank credential supplied for the purpose. The original credential is
> read-only throughout. No credential, key or dump will be retained after the engagement
> ends. Nothing outside the written scope will be touched.

That is why the client can trust the result: **they watched it happen.**
