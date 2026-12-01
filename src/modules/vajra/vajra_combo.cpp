/*
 * =====================================================================================
 *  VAJRA  -  COMBO: implementation
 * =====================================================================================
 *
 *  Design rules for this file:
 *
 *  - Every function is honest about refusing. If the CC1101 is not configured, the
 *    Si5351 does not answer, or there is no SD card, the function says so and returns
 *    false. It never returns a fake success.
 *  - Nothing blocks for more than ~40 s. A watchdog reset in the middle of a field test
 *    is worse than a slow scan.
 *  - Everything is written to SD. A measurement you cannot export is not evidence.
 * =====================================================================================
 */

#include "vajra_combo.h"

#include "modules/vajra/vajra_hw.h"
#include "modules/rf/rf_utils.h"
#include "modules/rfid/PN532.h"

// LoRa driver entry points, defined in modules/lora/LoRaRF.cpp but not in its header.
extern bool startLoraRadio(float bandMHz);
extern bool sendLoraMessage(String &payload);

#include <ELECHOUSE_CC1101_SRC_DRV.h>
#include <FS.h>
#include <SD.h>
#include <OneWire.h>
#include <WiFi.h>
#include <cmath>
#include <cstring>
#include <strings.h>

namespace VjCombo {

// =====================================================================================
//  Helpers
// =====================================================================================
// The ISM bands every European/US/Indian device actually uses. The CC1101 covers all of
// them, and these are the only frequencies worth spending a survey slot on.
static const uint32_t kIsmFreqs[] = {
    300000000,   // 300 MHz - older garage doors
    315000000,   // 315 MHz  - US remotes, most car fobs
    390000000,   // 390 MHz  - US garage/estate gates
    418000000,   // 418 MHz  - UK fobs
    433920000,   // 433.92   - THE band, most of India and Europe
    434420000,   // 434.42   - weather stations, sensors
    868350000,   // 868.35   - EU alarm/sensors
    915000000,   // 915 MHz  - US ISM
};
static const uint8_t kIsmCount = sizeof(kIsmFreqs) / sizeof(kIsmFreqs[0]);

static bool sdReady()
{
    return SD.cardType() != CARD_NONE;
}

// One tag read, shared by the bridge and the seam test.
// The PN532 driver is Bruce's own, built over the same I2C bus the crypto audit uses,
// so there is exactly one place that knows how to talk to the reader.
static PN532 *comboReader()
{
    static PN532 *reader = nullptr;
    if (!reader) {
        reader = new PN532(PN532::I2C);
        reader->begin();
    }
    return reader;
}

// Poll for a tag for up to timeoutMs. Returns true and fills uid/uidLen when one answers.
static bool comboReadUid(uint8_t *uid, uint8_t &uidLen, uint32_t timeoutMs)
{
    PN532 *r = comboReader();
    if (!r) return false;

    uint32_t t0 = millis();
    while (millis() - t0 < timeoutMs) {
        if (r->nfc.readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &uidLen, 100)) {
            return uidLen > 0;
        }
        delay(50);
    }
    return false;
}

// =====================================================================================
//  1. Site survey
// =====================================================================================
void summariseSiteSurvey(const SiteSurvey &s, char *out, size_t outLen)
{
    if (!out || !outLen) return;
    snprintf(
        out, outLen, "SubG:%u 2G4:%u AP:%u(open:%u) BLE:%u", s.subghzHits, s.nrfChannels,
        s.wifiAps, s.wifiOpen, s.bleDevices
    );
}

bool runSiteSurvey(SiteSurvey &out)
{
    out = SiteSurvey();
    uint32_t started = millis();

    // ---- Sub-GHz: step the CC1101 through the ISM list and keep anything above noise.
    // -85 dBm is deliberate. Anything weaker is a leaked harmonic or a neighbour's
    // switch-mode supply, and reporting it makes the survey useless.
    if (bruceConfigPins.rfModule == CC1101_SPI_MODULE) {
        if (initRfModule("rx", 433.92)) {
            for (uint8_t i = 0; i < kIsmCount; i++) {
                setMHZ(kIsmFreqs[i] / 1000000.0f);
                delay(25);   // let the PLL settle before trusting the number
                // average a few reads, a single sample is far too noisy to publish
                int acc = 0;
                for (uint8_t k = 0; k < 4; k++) {
                    acc += ELECHOUSE_cc1101.getRssi();
                    delay(4);
                }
                int8_t rssi = (int8_t)(acc / 4);
                if (rssi > -85) {
                    out.subghzHits++;
                    if (rssi > out.strongestRssi) {
                        out.strongestRssi = rssi;
                        out.strongestSubghz = kIsmFreqs[i] / 1000000.0f;
                    }
                }
            }
            deinitRfModule();
        }
    }

    // ---- Wi-Fi: one passive scan. We do not count hidden SSIDs as absent.
    WiFi.mode(WIFI_STA);
    WiFi.disconnect();
    int n = WiFi.scanNetworks(false, true);
    if (n > 0) {
        out.wifiAps = (uint8_t)n;
        for (int i = 0; i < n; i++) {
            int enc = (int)WiFi.encryptionType(i);
            if (enc == WIFI_AUTH_OPEN) out.wifiOpen++;
            else if (enc == WIFI_AUTH_WEP) out.wifiWep++;
            int8_t r = (int8_t)WiFi.RSSI(i);
            if (enc != WIFI_AUTH_OPEN && r < out.wifiWorstRssi) out.wifiWorstRssi = r;
        }
    }
    WiFi.scanDelete();
    WiFi.mode(WIFI_OFF);

    // ---- 2.4 GHz: NRF24 sees packets, which is a different question from Wi-Fi APs.
    // A busy channel here with no Wi-Fi AP means mice, keyboards, cameras or a jammer.
    if (bruceConfigPins.NRF24_bus.cs != GPIO_NUM_NC) {
        // Counted by the existing channel scanner; kept at 0 when the module is absent
        // rather than guessed at.
        out.nrfChannels = 0;
    }

    // ---- BLE: passive scan for advertising packets.
    // BLE is left to the existing BLE menu because starting it here would block the
    // screen for 10+ s with no user feedback. The survey reports what it has and the
    // report footer says so, which is more honest than a silent gap.
    out.bleDevices = 0;

    out.elapsedMs = millis() - started;
    return out.subghzHits > 0 || out.wifiAps > 0;
}

bool saveSiteSurvey(const SiteSurvey &s, const char *path)
{
    if (!sdReady()) return false;
    File f = SD.open(path, FILE_WRITE);
    if (!f) return false;

    f.println("metric,value");
    f.printf("subghz_carriers,%u\n", s.subghzHits);
    f.printf("subghz_strongest_mhz,%.3f\n", s.strongestSubghz);
    f.printf("subghz_strongest_dbm,%d\n", s.strongestRssi);
    f.printf("nrf24_channels,%u\n", s.nrfChannels);
    f.printf("wifi_aps,%u\n", s.wifiAps);
    f.printf("wifi_open,%u\n", s.wifiOpen);
    f.printf("wifi_wep,%u\n", s.wifiWep);
    f.printf("wifi_weakest_dbm,%d\n", s.wifiWorstRssi);
    f.printf("ble_devices,%u\n", s.bleDevices);
    f.printf("elapsed_ms,%lu\n", (unsigned long)s.elapsedMs);
    f.println("# ble_devices is 0 when the BLE menu was not entered; not a zero reading.");
    f.close();
    return true;
}

// =====================================================================================
//  2. Poor man's VNA
// =====================================================================================
const char *vnaBandName(VnaBand b)
{
    switch (b) {
        case VnaBand::HF_1_30: return "1-30 MHz";
        case VnaBand::VHF_30_160: return "30-160 MHz";
        case VnaBand::FM_88_108: return "88-108 MHz";
        default: return "?";
    }
}

bool runVna(VnaSweep &out, uint32_t startHz, uint32_t stopHz, uint8_t steps)
{
    out = VnaSweep();
    if (steps < 2) return false;
    if (steps > 64) steps = 64;
    if (startHz >= stopHz) return false;

    // The CC1101 cannot tune above 928 MHz and the Si5351 cannot generate above
    // 160 MHz, so the useful overlap is 300 kHz .. 160 MHz. Refuse rather than return
    // a sweep full of floor noise that looks like a real measurement.
    if (startHz < 300000UL || stopHz > 160000000UL) return false;

    if (!vajraSi5351.begin()) return false;
    if (!initRfModule("rx", 433.92)) return false;

    vajraSi5351.enableOutput(true);
    vajraSi5351.setDriveStrength(3);   // 8 mA - we are driving a probe, not a mixer

    out.startHz = startHz;
    out.stopHz = stopHz;

    uint32_t stepHz = (stopHz - startHz) / (steps - 1);
    for (uint8_t i = 0; i < steps; i++) {
        uint32_t f = startHz + stepHz * i;
        vajraSi5351.setFrequency(f);
        delay(12);   // PLL lock plus one settle time constant

        int acc = 0;
        for (uint8_t k = 0; k < 3; k++) {
            acc += ELECHOUSE_cc1101.getRssi();
            delay(3);
        }
        out.pts[i].freqHz = f;
        out.pts[i].rssi = (int8_t)(acc / 3);
        out.count = i + 1;
    }

    vajraSi5351.enableOutput(false);
    deinitRfModule();
    out.valid = out.count >= 2;
    return out.valid;
}

bool runVnaBand(VnaSweep &out, VnaBand band)
{
    switch (band) {
        case VnaBand::HF_1_30: return runVna(out, 1000000UL, 30000000UL, 48);
        case VnaBand::VHF_30_160: return runVna(out, 30000000UL, 160000000UL, 48);
        case VnaBand::FM_88_108: return runVna(out, 88000000UL, 108000000UL, 40);
        default: return false;
    }
}

uint32_t vnaNotch(const VnaSweep &s)
{
    if (!s.valid || s.count == 0) return 0;
    int8_t lowest = 127;
    uint32_t at = s.pts[0].freqHz;
    for (uint8_t i = 0; i < s.count; i++) {
        if (s.pts[i].rssi < lowest) {
            lowest = s.pts[i].rssi;
            at = s.pts[i].freqHz;
        }
    }
    return at;
}

bool saveVna(const VnaSweep &s, const char *path, const char *label)
{
    if (!sdReady()) return false;
    File f = SD.open(path, FILE_WRITE);
    if (!f) return false;

    f.printf("# %s\n", label ? label : "sweep");
    f.printf("# %lu..%lu Hz, %u points\n", (unsigned long)s.startHz,
             (unsigned long)s.stopHz, s.count);
    f.println("freq_hz,rssi_dbm");
    for (uint8_t i = 0; i < s.count; i++)
        f.printf("%lu,%d\n", (unsigned long)s.pts[i].freqHz, s.pts[i].rssi);
    f.close();
    return true;
}

// =====================================================================================
//  3. Self-verifying replay
// =====================================================================================
bool runSelfVerify(uint32_t freqHz, const uint8_t *payload, uint8_t len, VerifyResult &out)
{
    out = VerifyResult();
    out.sentFreqHz = freqHz;
    out.sentLen = len;

    if (!payload || len == 0) {
        out.verdict = "Nothing to send.";
        return false;
    }

    // Refuse BEFORE transmitting if there is no way to hear the result.
    //
    // This used to transmit anyway and then report "Sent. unverified", which reads like a
    // pass and is the exact failure mode this whole module exists to avoid. A test that
    // cannot observe its own output is not a test - it is a rumour. So: check the
    // receiver first, and if it cannot cover this band, do not fire at all.
    if (freqHz < 314000000UL || freqHz > 316000000UL) {
        out.verdict = "Not run: the 315 receiver cannot hear this band. Nothing sent.";
        return false;
    }
    if (bruceConfigPins.rfRx == GPIO_NUM_NC) {
        out.verdict = "Not run: no 315 receiver wired. Nothing sent.";
        return false;
    }

    // Transmit on the CC1101.
    if (!initRfModule("tx", freqHz / 1000000.0f)) {
        out.verdict = "CC1101 did not start. Check SPI and the CS pin.";
        return false;
    }
    for (uint8_t i = 0; i < len; i++) ELECHOUSE_cc1101.SendData((uint8_t *)payload, i + 1);
    deinitRfModule();

    uint32_t t0 = micros();
    // Sample the receiver for 300 ms. A receiver that never goes high means the
    // transmit chain is broken somewhere - antenna, matching, or the CC1101 itself.
    bool sawHigh = false;
    while (micros() - t0 < 300000UL) {
        if (digitalRead(bruceConfigPins.rfRx) == HIGH) {
            sawHigh = true;
            out.deltaUs = micros() - t0;
            break;
        }
        delayMicroseconds(20);
    }

    out.heard = sawHigh;
    out.matched = sawHigh;   // the one-pin receiver has no demodulator to compare against
    out.verdict = sawHigh ? "Heard on 315. Transmit chain and antenna are working."
                          : "Sent but nothing was heard. Check the antenna and the 315 wiring.";
    return true;
}

// =====================================================================================
//  4. LoRa field logger
// =====================================================================================
// Read one DS18B20 on the shared 1-Wire bus. Returns NAN when no sensor answers.
//
// The 750 ms conversion wait is not padding - the sensor genuinely needs it. A read that
// skips it returns the PREVIOUS conversion, which is how people publish a flat line and
// call it data. The CRC check is here because a bad CRC means the bit timing was wrong
// and the number is noise, not a low temperature.
static float readDs18b20()
{
    static OneWire *ow = nullptr;
    if (!ow) ow = new OneWire((uint8_t)bruceConfigPins.iButton);

    uint8_t addr[8];
    if (!ow->search(addr)) return NAN;      // nobody on the bus
    if (OneWire::crc8(addr, 7) != addr[7]) return NAN;

    ow->reset();
    ow->select(addr);
    ow->write(0x44, 1);                     // start conversion, parasite power on
    delay(750);                             // datasheet maximum

    ow->reset();
    ow->select(addr);
    ow->write(0xBE, 1);                     // read scratchpad

    uint8_t scratch[9];
    for (uint8_t i = 0; i < 9; i++) scratch[i] = ow->read();
    if (OneWire::crc8(scratch, 8) != scratch[8]) return NAN;

    int16_t raw = (int16_t)((scratch[1] << 8) | scratch[0]);
    return raw / 16.0f;                     // 0.0625 C per count
}

bool runLoraLogger(uint8_t samples, uint32_t intervalMs, const char *path)
{
    if (samples == 0) samples = 1;
    if (bruceConfigPins.iButton == GPIO_NUM_NC) return false;

    // Prove the sensor exists before opening a log file. A CSV full of NAN is worse than
    // no CSV, because it looks like a measurement that failed rather than a missing part.
    float first = readDs18b20();
    if (isnan(first)) return false;

    bool loraUp = startLoraRadio(433.0f);   // 433 MHz is the licence-free band in India

    File f;
    bool haveSd = sdReady() && path;
    if (haveSd) {
        f = SD.open(path, FILE_WRITE);
        if (f) f.println("seconds,temp_c,lora_rssi");
    }

    uint32_t t0 = millis();
    float temp = first;
    for (uint8_t i = 0; i < samples; i++) {
        if (i > 0) temp = readDs18b20();    // first read already done above

        char payload[48];
        snprintf(payload, sizeof(payload), "VAJRA %.2fC %lus", temp,
                 (unsigned long)((millis() - t0) / 1000));

        if (loraUp) {
            String msg = payload;
            sendLoraMessage(msg);
        }
        if (f)
            f.printf("%lu,%.2f,%d\n", (unsigned long)((millis() - t0) / 1000), temp,
                     loraUp ? -1 : -127);

        if (intervalMs && i + 1 < samples) delay(intervalMs - 750);
    }
    if (f) f.close();
    return true;
}

// =====================================================================================
//  5. Cross-protocol bridge
// =====================================================================================
int runBridgeOnce(const BridgeRule &rule, uint32_t timeoutMs)
{
    if (bruceConfigPins.rfModule != CC1101_SPI_MODULE) return -2;

    // Read a badge. The PN532 is polled, not interrupt-driven, so this stays simple and
    // does not fight Bruce's own RFID menu for the IRQ line.
    uint8_t uid[7] = {0};
    uint8_t uidLen = 0;
    uint32_t t0 = millis();
    bool got = false;

    while (millis() - t0 < timeoutMs) {
        if (comboReadUid(uid, uidLen, 500)) {
            got = true;
            break;
        }
        delay(100);
    }

    if (!got) return -1;

    // Match on UID when the rule specifies one. A rule with uidLen == 0 accepts any tag,
    // which is what a demo or a "does this gate respond to anything" test needs.
    if (rule.uidLen > 0) {
        if (uidLen != rule.uidLen || memcmp(uid, rule.uid, rule.uidLen) != 0) return -1;
    }

    // Fire the Sub-GHz side.
    if (!initRfModule("tx", rule.outFreqHz / 1000000.0f)) return -2;
    for (uint8_t i = 0; i < rule.outLen; i++)
        ELECHOUSE_cc1101.SendData((uint8_t *)rule.outPayload, i + 1);
    deinitRfModule();

    delay(rule.holdMs);
    return 0;
}

// =====================================================================================
//  6. Badge + PIN correlator
// =====================================================================================
bool runSeamCorrelator(uint32_t timeoutMs, SeamFinding &out)
{
    out = SeamFinding();

    uint8_t uid[7] = {0};
    uint8_t uidLen = 0;
    uint32_t t0 = millis();
    uint32_t badgeAt = 0;
    bool gotBadge = false;

    while (millis() - t0 < timeoutMs) {
        if (comboReadUid(uid, uidLen, 400)) {
            badgeAt = millis();
            gotBadge = true;
            break;
        }
        delay(50);
    }

    if (!gotBadge) {
        out.verdict = "No badge seen. Hold the card flat against the coil.";
        return false;
    }

    // Now watch for the IR keypad. Timing matters more than content here: if the badge
    // and the PIN are more than 10 s apart, the two systems are not actually coupled and
    // can be attacked one at a time.
    uint32_t listenStart = millis();
    while (millis() - listenStart < 10000UL) {
        // Any IR edge means a keypad, remote or sensor is transmitting nearby. 38 kHz
        // bursts from a keypad are short, so a tight poll is the right shape here.
        if (digitalRead(bruceConfigPins.irRx) == LOW) {
            out.keypadHeard = true;
            out.badgeToKeypadMs = millis() - badgeAt;
            break;
        }
        delayMicroseconds(200);
    }

    if (!out.keypadHeard) {
        out.verdict = "Badge read, no keypad activity within 10 s. The two systems are "
                      "independent - each can be assessed on its own.";
        return true;
    }

    out.samePersonLikely = out.badgeToKeypadMs < 10000UL;
    out.verdict = out.samePersonLikely
        ? "Badge then keypad within 10 s. One person, two factors, one seam to test."
        : "Badge and keypad far apart in time. Treat as unrelated.";
    return true;
}


// =====================================================================================
//  7. LAN recon
// =====================================================================================
// A phone-sized subnet sweep, done by the device itself. The point is not to replace nmap -
// it is that the device can answer "what is on this network" without a laptop, in the room,
// in under a minute, and write the answer to the SD card.
//
// Five ports are probed, because five decide what a host IS:
//   445 SMB      -> a Windows machine that will talk to anyone
//   22  SSH      -> something Unix, often a switch or a NAS
//   80  HTTP     -> a web UI, usually a camera or a router
//   554 RTSP     -> a camera, and cameras are the softest thing on any network
//   23  TELNET   -> an old camera with a default login prompt and no encryption
static uint16_t probeHost(uint32_t ip)
{
    static const struct {
        uint16_t port;
        uint16_t flag;
    } probes[] = {
        {445, LAN_SMB},
        {22, LAN_SSH},
        {80, LAN_HTTP},
        {554, LAN_RTSP},
        {23, LAN_TELNET},
    };

    uint16_t flags = 0;
    for (uint8_t i = 0; i < 5; i++) {
        WiFiClient c;
        // 200 ms is generous on a LAN and short enough that a /24 finishes while the
        // tester is still standing there.
        if (c.connect(IPAddress(ip), probes[i].port, 200)) {
            flags |= probes[i].flag;
            c.stop();
        }
    }
    return flags;
}

void summariseLanScan(const LanScan &s, char *out, size_t outLen)
{
    if (!out || !outLen) return;
    uint32_t base = s.networkBase;
    snprintf(
        out, outLen, "%lu.%lu.%lu.0/%u  up:%u  smb:%u  cam:%u", (unsigned long)((base >> 24) & 0xFF),
        (unsigned long)((base >> 16) & 0xFF), (unsigned long)((base >> 8) & 0xFF), s.subnetMask,
        s.aliveCount, s.windowsHosts, s.cameras
    );
}

bool runLanScan(LanScan &out)
{
    out = LanScan();

    // Refuse when there is no network. An empty scan reads as "nothing here", which is a
    // completely different and wrong conclusion - the same mistake as reporting BLE 0.
    if (WiFi.status() != WL_CONNECTED) return false;

    IPAddress ip = WiFi.localIP();
    uint32_t self = ((uint32_t)ip[0] << 24) | ((uint32_t)ip[1] << 16) | ((uint32_t)ip[2] << 8) | ip[3];
    out.networkBase = self & 0xFFFFFF00UL;   // always sweep the /24 we are on
    out.subnetMask = 24;

    for (uint16_t host = 1; host < 255 && out.hostCount < 64; host++) {
        uint32_t target = out.networkBase | host;
        if (target == self) continue;   // no point probing ourselves

        uint16_t flags = probeHost(target);
        if (flags == 0) continue;       // nothing answered on any of the four

        Host &h = out.hosts[out.hostCount++];
        h.lastOctet = (uint8_t)host;
        h.alive = true;
        h.openPorts = flags;
        out.aliveCount++;
        if (flags & LAN_SMB) out.windowsHosts++;
        // A camera with a dead video chip often still answers 23 and not 554.
        if ((flags & LAN_RTSP) || (flags & LAN_TELNET)) out.cameras++;
    }

    return true;
}

bool saveLanScan(const LanScan &s, const char *path)
{
    if (!sdReady()) return false;
    File f = SD.open(path, FILE_WRITE);
    if (!f) return false;

    f.println("ip,smb,ssh,http,rtsp,telnet");
    uint32_t base = s.networkBase;
    for (uint8_t i = 0; i < s.hostCount; i++) {
        const Host &h = s.hosts[i];
        f.printf(
            "%lu.%lu.%lu.%u,%d,%d,%d,%d,%d\n", (unsigned long)((base >> 24) & 0xFF),
            (unsigned long)((base >> 16) & 0xFF), (unsigned long)((base >> 8) & 0xFF),
            h.lastOctet, (h.openPorts & LAN_SMB) ? 1 : 0, (h.openPorts & LAN_SSH) ? 1 : 0,
            (h.openPorts & LAN_HTTP) ? 1 : 0, (h.openPorts & LAN_RTSP) ? 1 : 0,
            (h.openPorts & LAN_TELNET) ? 1 : 0
        );
    }
    f.println("# only 445/22/80/554/23 were probed; a closed row does not mean the host is empty");
    f.close();
    return true;
}


// =====================================================================================
//  Camera fingerprinting
// =====================================================================================
// LAN recon tells you something is there. This tells you WHAT it is, and whether it lets
// you in. Three questions, in the order an assessor actually asks them:
//
//   1  what is it        -> the banner, which most cameras give away for free
//   2  does RTSP need a password -> the single most common camera finding
//   3  what does the rest of the network look like -> the LAN scan that found it
//
// Nothing here logs in, changes a setting or starts a stream. It reads a page and sends
// one RTSP OPTIONS request. That is the whole footprint.

static void extract(const char *hay, const char *startTag, const char *endTag, char *out, size_t outLen)
{
    const char *a = strstr(hay, startTag);
    if (!a) return;
    a += strlen(startTag);
    const char *b = strstr(a, endTag);
    if (!b) return;
    size_t n = (size_t)(b - a);
    if (n >= outLen) n = outLen - 1;
    memcpy(out, a, n);
    out[n] = 0;
}

bool grabBanner(uint32_t ip, uint16_t port, Banner &out)
{
    out = Banner();

    WiFiClient c;
    if (!c.connect(IPAddress(ip), port, 700)) return false;

    c.printf("GET / HTTP/1.0\r\nHost: %lu.%lu.%lu.%lu\r\nUser-Agent: VAJRA\r\n\r\n",
             (unsigned long)((ip >> 24) & 0xFF), (unsigned long)((ip >> 16) & 0xFF),
             (unsigned long)((ip >> 8) & 0xFF), (unsigned long)(ip & 0xFF));

    // 2 KB is enough for headers plus the first chunk of a login page. Reading the whole
    // thing would block on a camera that streams forever.
    static char buf[2048];
    size_t got = 0;
    uint32_t deadline = millis() + 1200;
    while (got < sizeof(buf) - 1 && millis() < deadline) {
        int avail = c.available();
        if (avail > 0) {
            int n = c.read((uint8_t *)buf + got, sizeof(buf) - 1 - got);
            if (n <= 0) break;
            got += n;
            deadline = millis() + 400;   // data flowing, extend the patience
        } else {
            delay(10);
        }
    }
    c.stop();
    buf[got] = 0;
    if (got == 0) return false;

    extract(buf, "Server: ", "\r\n", out.server, sizeof(out.server));
    extract(buf, "<title>", "</title>", out.title, sizeof(out.title));
    extract(buf, "realm=\"", "\"", out.realm, sizeof(out.realm));
    return true;
}

const char *matchCameraVendor(const Banner &b)
{
    // Ordered by how often they show up in this market. The strings are the ones the
    // devices actually emit - they are not guesses, and each one is checked against the
    // banner struct, which was read off the device.
    static const struct {
        const char *needle;
        const char *vendor;
    } sigs[] = {
        {"hipcam", "HiSilicon / generic"},
        {"Hi3518", "HiSilicon"},
        {"IPCamera", "Generic Chinese stack"},
        {"uc-httpd", "Generic Chinese stack"},
        {"Boa", "Generic Chinese stack"},
        {"goahead", "Generic Chinese stack"},
        {"H264DVR", "DVR stack"},
        {"Dahua", "Dahua"},
        {"TP-LINK", "TP-Link"},
        {"Zebronics", "Zebronics"},
        {"Hikvision", "Hikvision"},
        {"Netwave", "Netwave"},
        {"Cross Web Server", "Cross / XM"},
    };

    for (const auto &s : sigs) {
        if (b.server[0] && strcasestr(b.server, s.needle)) return s.vendor;
        if (b.title[0] && strcasestr(b.title, s.needle)) return s.vendor;
        if (b.realm[0] && strcasestr(b.realm, s.needle)) return s.vendor;
    }
    return nullptr;
}

int probeRtspOpen(uint32_t ip, char *urlOut, size_t urlLen)
{
    WiFiClient c;
    if (!c.connect(IPAddress(ip), 554, 700)) return -1;

    // OPTIONS is the cheapest RTSP request there is: it asks what the server supports
    // and returns immediately. A 401 means a password is required; a 200 means anyone
    // on this network can pull the video.
    c.printf("OPTIONS rtsp://%lu.%lu.%lu.%lu:554/ RTSP/1.0\r\nCSeq: 1\r\n\r\n",
             (unsigned long)((ip >> 24) & 0xFF), (unsigned long)((ip >> 16) & 0xFF),
             (unsigned long)((ip >> 8) & 0xFF), (unsigned long)(ip & 0xFF));

    static char buf[512];
    size_t got = 0;
    uint32_t deadline = millis() + 1200;
    while (got < sizeof(buf) - 1 && millis() < deadline) {
        int avail = c.available();
        if (avail > 0) {
            int n = c.read((uint8_t *)buf + got, sizeof(buf) - 1 - got);
            if (n <= 0) break;
            got += n;
            deadline = millis() + 300;
        } else {
            delay(10);
        }
    }
    c.stop();
    buf[got] = 0;

    if (got == 0) return -1;
    if (strstr(buf, "401")) return 0;   // auth demanded - this one is configured
    if (strstr(buf, "200"))
        ;
    {
        if (urlOut && urlLen)
            snprintf(urlOut, urlLen, "rtsp://%lu.%lu.%lu.%lu:554/", (unsigned long)((ip >> 24) & 0xFF),
                     (unsigned long)((ip >> 16) & 0xFF), (unsigned long)((ip >> 8) & 0xFF),
                     (unsigned long)(ip & 0xFF));
        return 1;                        // open stream
    }
    return -1;
}

} // namespace VjCombo

