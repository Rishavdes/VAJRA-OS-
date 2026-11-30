/*
 * =====================================================================================
 *  VAJRA  -  ISO-DEP / DESFire / ISO 15693  audit support
 * =====================================================================================
 *
 *  WHY THIS EXISTS
 *  ---------------
 *  A security tool that cannot look at the cards an organisation actually deploys is
 *  not a security tool - it is a toy that only tests the easy targets. If VAJRA stops
 *  at MIFARE Classic, then every deployment using DESFire or iCLASS looks "safe" simply
 *  because nobody on the defensive side can see it.
 *
 *  Meanwhile the tooling to look at those cards exists elsewhere and is not going away.
 *  The only thing that changes when the defensive side looks away is who is doing the
 *  looking.
 *
 *  WHAT THIS MODULE DOES
 *  ---------------------
 *  It speaks ISO-DEP (ISO 14443-4) through the PN532, which is plain APDU transport.
 *  On top of that it implements DESFire EV1/EV2 authentication and ISO 15693 for the
 *  iCLASS / vicinity family. That is enough to:
 *
 *    - enumerate an application and its file structure
 *    - ask the card what it supports  (GetVersion / GetKeySettings / GetFileSettings)
 *    - run a KEY-STRENGTH AUDIT: does this card still accept a default or weak key?
 *    - report, in plain words, whether the deployment is actually secure
 *
 *  WHAT IT DELIBERATELY DOES NOT DO
 *  --------------------------------
 *  It does not extract keys you do not already hold, and it does not clone a card into
 *  a working credential. Those need lab equipment (power/EM side-channel) and they are
 *  outside what this project will implement - see docs/ETHICS.md.
 *
 *  THE OUTPUT IS THE POINT
 *  -----------------------
 *  "Your cards use DESFire EV2 with non-default keys" is a useful sentence to be able
 *  to say to a building manager. "I could not check" is not.
 *
 * =====================================================================================
 */

#ifndef VAJRA_NFC_CRYPTO_H
#define VAJRA_NFC_CRYPTO_H

#include <Arduino.h>
#include <Adafruit_PN532.h>
#include <stdint.h>

// -------------------------------------------------------------------------------------
//  Card flavours this module can talk to
// -------------------------------------------------------------------------------------
enum class VjCardType : uint8_t {
    UNKNOWN = 0,
    DESFIRE,   // ISO 14443-4, DESFire EV1 / EV2 / EV3
    ISO_DEP,   // any other ISO-DEP card - we can still enumerate it
    ISO15693,  // vicinity family: iCLASS, ICODE, many access badges
    ISO14443A, // no ISO-DEP layer at all (MIFARE Classic, Ultralight, ...)
};

// Result of asking a card "do you accept this key?"
enum class VjAuthResult : uint8_t {
    OK = 0,        // card authenticated - the key is valid (possibly a default!)
    DENIED,        // card rejected the key
    LOCKED,        // too many failures, card has temporarily blocked
    UNSUPPORTED,   // card does not implement this authentication
    ERROR,         // transport / framing problem
};

// -------------------------------------------------------------------------------------
//  DESFire
// -------------------------------------------------------------------------------------
namespace VjDesFire {

// DESFire status / additional-frame codes worth naming
static constexpr uint8_t SW_OK = 0x00;
static constexpr uint8_t SW_ADDITIONAL_FRAME = 0xAF;
static constexpr uint8_t SW_AUTH_ERROR = 0xAE;
static constexpr uint8_t SW_AUTH_ERR_AND_LOCK = 0x40;
static constexpr uint8_t SW_NO_SUCH_KEY = 0xA0;
static constexpr uint8_t SW_BOUNDARY_ERROR = 0xBE;

// Standard DESFire command set (ISO 7816 wrapped or native, both handled here)
static constexpr uint8_t CMD_AUTHENTICATE = 0x0A;    // legacy (DES/3DES)
static constexpr uint8_t CMD_AUTHENTICATE_EV2 = 0x1A; // AES / EV2
static constexpr uint8_t CMD_GET_VERSION = 0x60;
static constexpr uint8_t CMD_GET_APPLICATION_IDS = 0x6A;
static constexpr uint8_t CMD_GET_FILE_IDS = 0x6F;
static constexpr uint8_t CMD_GET_FILE_SETTINGS = 0xF5;
static constexpr uint8_t CMD_GET_KEY_SETTINGS = 0x45;
static constexpr uint8_t CMD_GET_KEY_VERSIONS = 0x64;
static constexpr uint8_t CMD_GET_CARD_UID = 0x51;

// Everything we learned about one card, without touching its contents
struct CardInfo {
    VjCardType type = VjCardType::UNKNOWN;
    uint8_t uid[10] = {0};
    uint8_t uidLen = 0;

    // DESFire
    bool desfireOk = false;
    uint8_t hwVendor = 0, hwType = 0, hwSubType = 0, hwMajor = 0, hwMinor = 0;
    uint8_t swMajor = 0, swMinor = 0;
    uint8_t storageSize = 0;
    uint8_t protocol = 0;       // 0x01 = plain, 0x02 = MACed, 0x03 = enciphered
    bool ev2 = false;           // supports AES (EV2) authentication
    uint8_t aesKeyCount = 0;    // number of AES keys reported by GetKeySettings
    uint8_t maxApplications = 0;

    // Structured results
    bool applicationsEnumerated = false;
    uint8_t appCount = 0;
    uint32_t applications[16] = {0};
};

// Bring a card from "detected" to "we can send APDUs to it".
// Returns false if the card has no ISO-DEP layer.
bool selectIsoDep(Adafruit_PN532 &nfc);

// Fire one raw APDU and collect the response, including chained frames.
// Returns the number of payload bytes, or -1 on transport failure.
int sendApdu(
    Adafruit_PN532 &nfc, const uint8_t *cmd, uint8_t cmdLen, uint8_t *resp, uint16_t respMax
);

// Read GetVersion (3 chained frames) and fill the hardware/software fields.
bool readVersion(Adafruit_PN532 &nfc, CardInfo &info);

// Enumerate applications on the card. Requires no authentication - this is
// public metadata, the same thing any terminal can see.
bool enumerateApplications(Adafruit_PN532 &nfc, CardInfo &info);

// Try one AES key against one key number.
VjAuthResult tryAesKey(
    Adafruit_PN532 &nfc, uint8_t keyNo, const uint8_t key[16]
);

// Try one legacy 2K3DES (16 byte) key against one key number.
VjAuthResult try3DesKey(
    Adafruit_PN532 &nfc, uint8_t keyNo, const uint8_t key[16]
);

} // namespace VjDesFire

// -------------------------------------------------------------------------------------
//  ISO 15693 / vicinity  (iCLASS, ICODE, many access badges)
// -------------------------------------------------------------------------------------
namespace VjIso15693 {

struct Card {
    uint8_t uid[8] = {0};
    uint8_t uidLen = 0;
    uint8_t dsfid = 0;
    bool present = false;
};

// Inventory: find every vicinity card in the field. No authentication needed -
// this is the equivalent of looking at the badge.
bool inventory(Adafruit_PN532 &nfc, Card *cards, uint8_t maxCards, uint8_t &found);

// Read one block of a vicinity card. Many access badges leave the UID and
// manufacturing block readable, which is enough to identify the system in use.
bool readBlock(Adafruit_PN532 &nfc, const Card &card, uint8_t block, uint8_t *out8);

} // namespace VjIso15693

// -------------------------------------------------------------------------------------
//  The audit that produces a sentence a building manager can act on
// -------------------------------------------------------------------------------------
struct VjAuditReport {
    bool ran = false;
    VjCardType type = VjCardType::UNKNOWN;

    // What we could establish
    bool identified = false;         // we know what kind of card this is
    bool defaultsRejected = false;   // tried the well-known default keys, all refused
    bool weakKeyAccepted = false;    // a default key WORKED - the card is cloneable
    bool isEv2 = false;
    uint8_t keysTried = 0;
    uint8_t keysAccepted = 0;

    // Plain-language verdict, filled in by vajra_nfc_crypto.cpp
    char verdict[160] = {0};
};

// Read the UID of whatever ISO 14443-A card is in the field.
bool vajraNfcReadUid(Adafruit_PN532 &nfc, uint8_t *uid, uint8_t &uidLen);

// Run the full non-destructive audit: identify, enumerate, and check whether any
// published default key is still in use. Nothing on the card is modified.
VjAuditReport runAudit(Adafruit_PN532 &nfc);

#endif // VAJRA_NFC_CRYPTO_H
