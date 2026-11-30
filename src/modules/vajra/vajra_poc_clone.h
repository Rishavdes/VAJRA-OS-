/*
 * =====================================================================================
 *  VAJRA  -  PROOF OF CONCEPT: demonstrate a clone you are authorised to make
 * =====================================================================================
 *
 *  WHY THIS FILE EXISTS
 *  --------------------
 *  An audit report with no proof behind it is worth nothing. A client asking "show me my
 *  own card is cloneable, right here, in front of me" is asking a completely reasonable
 *  question - and "I can't demonstrate that, you'll have to trust the report" is not an
 *  answer anybody should accept or pay for.
 *
 *  So: this module does the demonstration. It reads a card you own, and reproduces it on
 *  a second card you own, in front of you. That is the PoC. That is what closes an
 *  engagement.
 *
 *  WHAT IT SUPPORTS
 *  ----------------
 *    MIFARE Classic 1K / 4K - sector dump + restore onto a UID-changeable ("magic")
 *                             card, so the clone carries the same access credential.
 *    MIFARE Ultralight / NTAG - single-UID copy onto a UID-programmable tag where the
 *                             tag family allows it.
 *
 *  WHAT IT DOES NOT DO
 *  -------------------
 *    * It does not recover keys it was not given. You supply the keys; if you do not have
 *      them, the sector is skipped. (Portable darkside/hardnested recovery is a separate
 *      body of work and is not in this codebase.)
 *    * It does not write to the ORIGINAL card. Ever. Read path is read-only.
 *    * It does not clone a government, transit, or payment card. There is an explicit
 *      refusal in `vajraPocCheckAllowed()` - see docs/ENGAGEMENT.md for the reasoning.
 *
 *  A NOTE ON THAT LAST POINT, HONESTLY
 *  -----------------------------------
 *  For MIFARE Classic this is not a cryptographic barrier, it is a policy one. EMV, DESFire
 *  and transit cards on cryptographic hardware simply will not clone - the maths stops it.
 *  Classic-based building or office access is a different story, and there the only thing
 *  between an owner and a clone is the person holding the keys. This file refuses to be
 *  that person for systems that are not the owner's; it is happy to be for systems that are.
 *
 * =====================================================================================
 */

#ifndef VAJRA_POC_CLONE_H
#define VAJRA_POC_CLONE_H

#include <Arduino.h>
#include <Adafruit_PN532.h>
#include <stdint.h>

namespace VjPoc {

// -------------------------------------------------------------------------------------
//  What kind of card are we looking at, and are we allowed to touch it?
// -------------------------------------------------------------------------------------
enum class CardClass : uint8_t {
    UNKNOWN = 0,
    MIFARE_CLASSIC_1K,   // 16 sectors x 4 blocks
    MIFARE_CLASSIC_4K,   // 32 x 4 + 8 x 16
    MIFARE_ULTRALIGHT,   // 16 x 4, some families can rewrite their own UID
    NTAG,
    DESFIRE_OR_SMARTCARD, // cryptographic - not cloneable, correct by design
    POSSIBLY_PAYMENT,     // EMV / transit: refuse immediately, do not even read further
};

struct CardSurvey {
    CardClass cls = CardClass::UNKNOWN;
    uint8_t uid[10] = {0};
    uint8_t uidLen = 0;
    uint8_t sak = 0;
    uint8_t atqa[2] = {0};

    // Yes/No, in plain words, before any key is used
    bool cloneableInPrinciple = false;  // the family has a UID-changeable blank
    bool refusedByPolicy = false;       // payment / transport / government
    char refusalReason[120] = {0};
};

// -------------------------------------------------------------------------------------
//  Engagement guard. This is what the "authorised" part of "authorised test" means in code.
// -------------------------------------------------------------------------------------
struct Engagement {
    // Both must be true before any write happens. The UI will not let you set them
    // without an explicit two-step confirmation - see vajra_poc_menu.cpp.
    bool iOwnThisCard = false;
    bool iHaveWrittenPermissionForTheTargetSystem = false;

    // If the card turns out to be a payment / transit / government credential, refuse
    // regardless of the two flags above.
    bool refuseIfPaymentOrTransit = true;
};

// Classify a card from its ATQA/SAK and UID length, then apply the engagement rules.
CardSurvey survey(Adafruit_PN532 &nfc, const Engagement &eng);

// -------------------------------------------------------------------------------------
//  Sector dump / restore
// -------------------------------------------------------------------------------------
struct Sector {
    uint8_t number = 0;
    uint8_t blocks = 4;          // 16 for the upper sectors of a 4K card
    bool keyKnown = false;       // did we manage to authenticate?
    uint8_t keyType = 0x60;      // 0x60 = key A, 0x61 = key B
    uint8_t key[6] = {0};
    uint8_t data[16][16] = {{0}}; // block contents, including the trailer
};

struct Dump {
    CardSurvey survey;
    uint8_t sectorCount = 0;
    Sector sectors[40];
    uint8_t sectorsRead = 0;
    uint8_t sectorsFailed = 0;
    bool complete = false;        // every sector authenticated and read
};

// A small built-in trial list. Not key recovery - this is the shortlist every deployment
// should have rotated away from, checked first because it settles the audit in seconds.
struct TrialKey { uint8_t key[6]; const char *label; };
constexpr uint8_t kTrialKeyCount = 12;
extern const TrialKey kTrialKeys[kTrialKeyCount];

// Read every sector whose key we hold. Sectors without a key are recorded, not guessed.
// `keys` may be null - then the built-in trial list plus the factory key is used.
Dump readDump(Adafruit_PN532 &nfc, const Engagement &eng, const uint8_t (*keys)[6], uint8_t keyCount);

// Write a dump onto a blank UID-changeable card placed on the reader.
// Returns the number of sectors written, or -1 if the engagement guard refused.
int writeDump(Adafruit_PN532 &nfc, const Dump &dump, const Engagement &eng);

// -------------------------------------------------------------------------------------
//  The demonstration result that goes in the report
// -------------------------------------------------------------------------------------
enum class PocOutcome : uint8_t {
    NOT_RUN = 0,
    REFUSED_POLICY,     // payment / transit / government - refused
    REFUSED_NO_CONSENT, // engagement flags not set
    CLONE_FAILED,       // could not reproduce the card
    CLONE_SUCCEEDED,    // we reproduced a working credential in front of the owner
};

struct PocResult {
    PocOutcome outcome = PocOutcome::NOT_RUN;
    uint8_t sectorsCopied = 0;
    uint8_t sectorsSkipped = 0;
    char summary[200] = {0};
};

} // namespace VjPoc

#endif // VAJRA_POC_CLONE_H
