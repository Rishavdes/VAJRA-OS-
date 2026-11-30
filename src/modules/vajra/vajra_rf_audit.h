/*
 * =====================================================================================
 *  VAJRA  -  RF AUDIT: rolling-code detection and cross-radio timeline
 * =====================================================================================
 *
 *  This module is where the parts start working together instead of in isolation.
 *
 *  TWO FEATURES THAT NO SINGLE RADIO CAN DO
 *  ----------------------------------------
 *
 *  1. ROLLING-CODE DETECTION
 *     The CC1101 can capture a remote. On its own that tells you nothing about whether
 *     the remote is safe. This module takes several captures of the same button and
 *     answers the question an owner actually asks: "is my gate fixed-code?"
 *
 *     A fixed-code remote sends the same payload every press, forever. A rolling-code
 *     remote sends a counter and a signature derived from a key. You do not need to break
 *     anything to tell them apart - the payload itself gives it away.
 *
 *     Output:  FIXED     -> anyone with 300 rupees of hardware can open this
 *              ROLLING   -> capturing is useless; this is correctly designed
 *              UNKNOWN   -> not enough presses captured
 *
 *  2. CROSS-RADIO TIMELINE
 *     Badge readers, gate remotes, IR sensors and Wi-Fi handshakes all happen in the same
 *     building in the same minute. Individually they are four unrelated logs. Correlated
 *     by time they become an evidence trail:
 *
 *         10:04:22  NFC    badge read, UID 04A2B1...
 *         10:04:25  RF     433.92 MHz gate frame, FIXED code
 *         10:04:26  RF     same frame replayed from outside
 *
 *     That is the difference between "we think someone tailgated" and "here is when".
 *
 *  Neither of these needs a new part. They need the CC1101, the PN532 and the SD card to
 *  agree on a clock - which is what this file is.
 *
 * =====================================================================================
 */

#ifndef VAJRA_RF_AUDIT_H
#define VAJRA_RF_AUDIT_H

#include <Arduino.h>
#include <stdint.h>

namespace VjAudit {

// -------------------------------------------------------------------------------------
//  1. Rolling-code detection
// -------------------------------------------------------------------------------------
enum class CodeClass : uint8_t {
    UNKNOWN = 0,   // fewer than 3 presses captured
    FIXED,         // every payload identical
    ROLLING,       // every payload different, high entropy between them
    WEAK_ROLLING,  // payloads change but a counter is plainly visible
};

struct Capture {
    uint32_t codes[16];   // one entry per press, same button
    uint8_t count = 0;
    uint32_t frequency = 0;   // Hz, for the report
};

struct RollingReport {
    CodeClass cls = CodeClass::UNKNOWN;
    uint8_t presses = 0;
    uint8_t identical = 0;
    uint8_t distinct = 0;
    uint32_t hammingAvg = 0;    // average bit distance between consecutive payloads
    const char *verdict = "";
};

// Add one captured payload. Returns false when the buffer is full.
bool addCapture(Capture &cap, uint32_t code);

// Classify the captures.
RollingReport analyse(const Capture &cap);

// Bit distance between two 32-bit payloads - drives the ROLLING/FIXED call.
uint8_t hamming(uint32_t a, uint32_t b);

// -------------------------------------------------------------------------------------
//  2. Cross-radio timeline
// -------------------------------------------------------------------------------------
enum class EventSource : uint8_t {
    RF_SUBGHZ = 0,
    RF_2G4,
    NFC,
    RFID_125K,
    IR,
    WIFI,
    BLE,
    IBUTTON,
    SYSTEM,
};

struct Event {
    uint32_t millisAtEvent = 0;
    EventSource source = EventSource::SYSTEM;
    uint32_t frequency = 0;      // Hz, 0 when not applicable
    uint8_t payload[16] = {0};
    uint8_t payloadLen = 0;
    char note[40] = {0};
};

constexpr uint8_t kTimelineMax = 64;

struct Timeline {
    Event events[kTimelineMax];
    uint8_t count = 0;
    uint32_t windowMs = 60000;   // correlation window
};

// Record an event. O(1). Drops the oldest when full.
void push(Timeline &tl, EventSource src, uint32_t freq, const uint8_t *payload, uint8_t len, const char *note);

// Count how many events from `other` land inside `windowMs` after an RF_SUBGHZ event.
// This is the number that turns a pile of logs into a finding.
uint8_t correlatedPairs(const Timeline &tl, EventSource other);

// One-line summary for the report, e.g.
//   "3 gate frames each followed by a badge read within 2 s"
void summarise(const Timeline &tl, char *out, size_t outLen);

// Render the timeline to the SD card as CSV so it can go straight into the report.
bool dumpCsv(const Timeline &tl, const char *path);

// -------------------------------------------------------------------------------------
//  Human-readable names, used by both the screen and the CSV
// -------------------------------------------------------------------------------------
const char *sourceName(EventSource s);
const char *classLabel(CodeClass c);

} // namespace VjAudit

#endif // VAJRA_RF_AUDIT_H
