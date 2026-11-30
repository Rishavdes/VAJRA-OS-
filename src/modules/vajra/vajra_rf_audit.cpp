/*
 * =====================================================================================
 *  VAJRA  -  RF AUDIT: implementation
 * =====================================================================================
 */

#include "vajra_rf_audit.h"

#include <FS.h>
#include <SD.h>
#include <cstdio>
#include <cstring>

namespace VjAudit {

// =====================================================================================
//  Rolling-code detection
// =====================================================================================
bool addCapture(Capture &cap, uint32_t code)
{
    if (cap.count >= 16) return false;
    cap.codes[cap.count++] = code;
    return true;
}

uint8_t hamming(uint32_t a, uint32_t b)
{
    uint32_t x = a ^ b;
    uint8_t n = 0;
    while (x) {
        n += (uint8_t)(x & 1);
        x >>= 1;
    }
    return n;
}

RollingReport analyse(const Capture &cap)
{
    RollingReport r;
    r.presses = cap.count;

    if (cap.count < 3) {
        r.cls = CodeClass::UNKNOWN;
        r.verdict = "Capture at least 3 presses of the same button.";
        return r;
    }

    // How many are byte-for-byte equal to the first?
    for (uint8_t i = 0; i < cap.count; i++) {
        bool dup = false;
        for (uint8_t j = 0; j < i; j++) {
            if (cap.codes[i] == cap.codes[j]) {
                dup = true;
                break;
            }
        }
        if (dup) r.identical++;
        else r.distinct++;
    }

    // Average bit distance between consecutive presses. A fixed-code remote sits at 0.
    uint32_t total = 0;
    for (uint8_t i = 1; i < cap.count; i++) total += hamming(cap.codes[i], cap.codes[i - 1]);
    r.hammingAvg = total / (cap.count - 1);

    if (r.distinct == 1) {
        r.cls = CodeClass::FIXED;
        r.verdict = "FIXED CODE. The same payload every press. Anyone with a Rs 300 writer can clone this.";
        return r;
    }

    // Truly rolling payloads look like noise between presses; a counter in the low bits
    // shows up as a small, consistent hamming distance.
    if (r.hammingAvg <= 3 && r.distinct > 1) {
        r.cls = CodeClass::WEAK_ROLLING;
        r.verdict = "Payload changes but the change is tiny - a counter, not a signature. Treat as weak.";
        return r;
    }

    if (r.hammingAvg >= 10) {
        r.cls = CodeClass::ROLLING;
        r.verdict = "ROLLING CODE. Capturing these frames is useless. This remote is correctly designed.";
        return r;
    }

    r.cls = CodeClass::WEAK_ROLLING;
    r.verdict = "Payloads change but the pattern is not a clean rolling code. Capture more presses.";
    return r;
}

const char *classLabel(CodeClass c)
{
    switch (c) {
        case CodeClass::FIXED: return "FIXED";
        case CodeClass::ROLLING: return "ROLLING";
        case CodeClass::WEAK_ROLLING: return "WEAK";
        default: return "UNKNOWN";
    }
}

// =====================================================================================
//  Cross-radio timeline
// =====================================================================================
const char *sourceName(EventSource s)
{
    switch (s) {
        case EventSource::RF_SUBGHZ: return "Sub-GHz";
        case EventSource::RF_2G4: return "2.4GHz";
        case EventSource::NFC: return "NFC";
        case EventSource::RFID_125K: return "125kHz";
        case EventSource::IR: return "IR";
        case EventSource::WIFI: return "Wi-Fi";
        case EventSource::BLE: return "BLE";
        case EventSource::IBUTTON: return "iButton";
        default: return "System";
    }
}

void push(
    Timeline &tl, EventSource src, uint32_t freq, const uint8_t *payload, uint8_t len,
    const char *note
)
{
    if (tl.count == kTimelineMax) {
        // drop the oldest, shift the rest down
        memmove(&tl.events[0], &tl.events[1], sizeof(Event) * (kTimelineMax - 1));
        tl.count--;
    }

    Event &e = tl.events[tl.count++];
    e.millisAtEvent = millis();
    e.source = src;
    e.frequency = freq;
    e.payloadLen = len > 16 ? 16 : len;
    if (payload && e.payloadLen) memcpy(e.payload, payload, e.payloadLen);
    if (note) {
        strncpy(e.note, note, sizeof(e.note) - 1);
        e.note[sizeof(e.note) - 1] = 0;
    }
}

uint8_t correlatedPairs(const Timeline &tl, EventSource other)
{
    uint8_t n = 0;
    for (uint8_t i = 0; i < tl.count; i++) {
        if (tl.events[i].source != EventSource::RF_SUBGHZ) continue;
        for (uint8_t j = i + 1; j < tl.count; j++) {
            if (tl.events[j].source != other) continue;
            uint32_t dt = tl.events[j].millisAtEvent - tl.events[i].millisAtEvent;
            if (dt <= tl.windowMs) n++;
            break;
        }
    }
    return n;
}

void summarise(const Timeline &tl, char *out, size_t outLen)
{
    if (!out || outLen == 0) return;

    uint8_t rf = 0, nfc = 0, wifi = 0;
    for (uint8_t i = 0; i < tl.count; i++) {
        switch (tl.events[i].source) {
            case EventSource::RF_SUBGHZ: rf++; break;
            case EventSource::NFC: nfc++; break;
            case EventSource::WIFI: wifi++; break;
            default: break;
        }
    }

    uint8_t pairs = correlatedPairs(tl, EventSource::NFC);

    if (pairs > 0) {
        snprintf(
            out, outLen, "%u gate frame(s) each followed by a badge read within %lus",
            pairs, (unsigned long)(tl.windowMs / 1000)
        );
        return;
    }
    snprintf(
        out, outLen, "%u Sub-GHz event(s), %u NFC, %u Wi-Fi in this session", rf, nfc, wifi
    );
}

bool dumpCsv(const Timeline &tl, const char *path)
{
    if (!path) return false;

    File f = SD.open(path, FILE_WRITE);
    if (!f) return false;

    f.println("ms,source,frequency_hz,payload,note");
    for (uint8_t i = 0; i < tl.count; i++) {
        const Event &e = tl.events[i];
        f.printf("%lu,%s,%lu,", (unsigned long)e.millisAtEvent, sourceName(e.source),
                 (unsigned long)e.frequency);
        for (uint8_t b = 0; b < e.payloadLen; b++) f.printf("%02X", e.payload[b]);
        f.printf(",%s\n", e.note);
    }
    f.close();
    return true;
}

} // namespace VjAudit
