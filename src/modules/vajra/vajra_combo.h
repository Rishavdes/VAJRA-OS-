/*
 * =====================================================================================
 *  VAJRA  -  COMBO: features that need two or more parts to work together
 * =====================================================================================
 *
 *  Every other screen in VAJRA drives one part. These drive the cart.
 *
 *  A single radio can only ever tell you what that radio hears. Two radios on the same
 *  clock can tell you what happened. That difference is where the interesting findings
 *  live, and none of it is available on a handheld that has one radio.
 *
 *    1. SITE SURVEY        CC1101 + NRF24 + Wi-Fi + BLE, one page.
 *                          "3 transmitters on 433, 12 APs, 4 BLE beacons" - the first
 *                          thing every physical assessment needs and nobody can
 *                          assemble without four tools.
 *
 *    2. POOR MAN'S VNA     Si5351 sweeps a tone, CC1101 measures RSSI at every step.
 *                          You get the actual response curve of a filter, antenna or
 *                          matching network - on a 240x320 screen, for Rs 200 of parts.
 *
 *    3. SELF-VERIFY        CC1101 transmits, the 315 MHz receiver listens, results are
 *                          compared. Answers "did my frame actually go out at the
 *                          frequency I asked for", which no transmit-only tool can.
 *
 *    4. LoRa FIELD LOGGER  SX1278 + SD. Temperature over radio across 2 km.
 *
 *    5. CROSS-PROTOCOL     NFC tap triggers a Sub-GHz frame. Also the honest demo of
 *       BRIDGE             what a badge-plus-gate system looks like when one credential
 *                          can drive two unrelated protocols.
 *
 *    6. BADGE+PIN CORRELATOR
 *                          NFC badge read, then IR keypad capture, then compare arrival
 *                          times. Physical access control fails at the seam between the
 *                          two, and the seam is exactly what nobody tests.
 *
 *  All output goes to the SD card as CSV, because a finding that cannot leave the device
 *  is not a finding.
 * =====================================================================================
 */

#ifndef __VAJRA_COMBO_H__
#define __VAJRA_COMBO_H__

#include <Arduino.h>

namespace VjCombo {

// -------------------------------------------------------------------------------------
//  1. Site survey
// -------------------------------------------------------------------------------------
struct SiteSurvey {
    uint8_t subghzHits = 0;      // distinct carriers seen by the CC1101
    uint8_t nrfChannels = 0;     // 2.4 GHz channels with activity
    uint8_t wifiAps = 0;
    uint8_t wifiOpen = 0;        // no encryption
    uint8_t wifiWep = 0;
    uint8_t bleDevices = 0;
    float strongestSubghz = 0;   // MHz
    int8_t strongestRssi = -120;
    int8_t wifiWorstRssi = -120; // weakest-secured network in range
    uint32_t elapsedMs = 0;
};

// Run every radio once and fill one struct. Blocking, ~20-40 s.
bool runSiteSurvey(SiteSurvey &out);

// Write the survey to SD as CSV. Returns false when no card.
bool saveSiteSurvey(const SiteSurvey &s, const char *path = "/vajra_survey.csv");

// One-line summary for the screen, e.g.
// "433:3 2.4G:6 AP:12(2 open) BLE:4"
void summariseSiteSurvey(const SiteSurvey &s, char *out, size_t outLen);

// -------------------------------------------------------------------------------------
//  2. Poor man's VNA
// -------------------------------------------------------------------------------------
struct VnaPoint {
    uint32_t freqHz;
    int8_t rssi;   // dBm measured by the CC1101
};

struct VnaSweep {
    VnaPoint pts[64];
    uint8_t count = 0;
    uint32_t startHz = 0;
    uint32_t stopHz = 0;
    bool valid = false;
};

// Sweep the Si5351 from startHz to stopHz in `steps`, sampling CC1101 RSSI at each.
// Si5351 tops out at 160 MHz, so this covers the HF/VHF region and the 27-160 MHz
// front ends; for the 315/433/868 ISM bands use runVnaBand() instead.
bool runVna(VnaSweep &out, uint32_t startHz, uint32_t stopHz, uint8_t steps);

// Ready-made band presets the Si5351 can actually reach.
enum class VnaBand : uint8_t { HF_1_30, VHF_30_160, FM_88_108 };

bool runVnaBand(VnaSweep &out, VnaBand band);

// Frequency of the lowest RSSI reading - the notch / best-rejection point.
uint32_t vnaNotch(const VnaSweep &s);

// Save the curve so it can be plotted and compared between two antennas.
bool saveVna(const VnaSweep &s, const char *path, const char *label);

// -------------------------------------------------------------------------------------
//  3. Self-verifying replay
// -------------------------------------------------------------------------------------
struct VerifyResult {
    uint32_t sentFreqHz = 0;
    uint8_t sentLen = 0;
    bool heard = false;          // the 315 receiver saw something
    bool matched = false;        // ...and it looked like what we sent
    uint32_t deltaUs = 0;        // arrival offset, useful for timing checks
    const char *verdict = "";
};

// Transmit a short burst on the CC1101 and listen on the 315 MHz receiver.
// Proves the transmit chain end to end, including the antenna.
bool runSelfVerify(uint32_t freqHz, const uint8_t *payload, uint8_t len, VerifyResult &out);

// -------------------------------------------------------------------------------------
//  4. LoRa field logger
// -------------------------------------------------------------------------------------
struct LogPoint {
    uint32_t seconds = 0;
    int16_t tempCx100 = 0;
    int8_t rssi = -120;
};

// Read the DS18B20 on the 1-Wire bus, send it over LoRa, log locally too.
// `samples` points are taken `intervalMs` apart (0 = one shot).
bool runLoraLogger(uint8_t samples, uint32_t intervalMs, const char *path = "/vajra_lora.csv");

// -------------------------------------------------------------------------------------
//  5. Cross-protocol bridge
// -------------------------------------------------------------------------------------
struct BridgeRule {
    uint8_t uid[7] = {0};
    uint8_t uidLen = 0;          // 4 or 7; 0 = any tag
    uint32_t outFreqHz = 433920000;
    uint8_t outPayload[8] = {0};
    uint8_t outLen = 0;
    uint16_t holdMs = 500;       // how long the output stays "on"
};

// Wait for an NFC tag and fire the Sub-GHz output when it matches.
// Returns 0 on success, -1 on timeout, -2 on no hardware.
int runBridgeOnce(const BridgeRule &rule, uint32_t timeoutMs);

// -------------------------------------------------------------------------------------
//  6. Badge + PIN correlator
// -------------------------------------------------------------------------------------
struct SeamFinding {
    uint32_t badgeToKeypadMs = 0;   // gap between badge read and first keypress
    bool keypadHeard = false;
    bool samePersonLikely = false;  // gap under 10 s
    const char *verdict = "";
};

// Watch NFC and IR at once and time the gap. If the badge and the keypad are far apart
// in time, the two systems can be attacked separately - that is the finding.
bool runSeamCorrelator(uint32_t timeoutMs, SeamFinding &out);

// -------------------------------------------------------------------------------------
//  7. LAN recon  -  the device does its own subnet sweep, no Windows needed
// -------------------------------------------------------------------------------------
struct Host {
    uint8_t lastOctet = 0;
    bool alive = false;
    uint16_t openPorts = 0;   // bitmask over the five probes below
};

// The five ports that decide what a host is. 445 = Windows/SMB, 22 = SSH,
// 80/8080 = something with a web UI, 554 = camera, 23 = camera or switch that will
// hand you a login prompt instead of a web form.
enum LanPort : uint16_t {
    LAN_SMB = 1 << 0,
    LAN_SSH = 1 << 1,
    LAN_HTTP = 1 << 2,
    LAN_RTSP = 1 << 3,
    LAN_TELNET = 1 << 4,   // 23 - an IP camera with telnet open is an unlocked door
};

// A LAN hit says a port is open. It does not say WHAT the device is.
// Banners do: most cheap IP cameras name themselves in the Server header, the page
// title, or the WWW-Authenticate realm. A camera you can name is a camera you can
// look up a default password for.
struct Banner {
    char server[40] = {0};   // Server: header
    char title[48] = {0};    // <title> on the login page
    char realm[32] = {0};    // WWW-Authenticate realm, often the vendor name
    bool isCamera = false;
};

struct LanScan {
    uint32_t networkBase = 0;     // e.g. 192.168.1.0
    uint8_t subnetMask = 24;
    Host hosts[64];
    uint8_t hostCount = 0;
    uint8_t aliveCount = 0;
    uint8_t windowsHosts = 0;
    uint8_t cameras = 0;
};

// Sweep the /24 the device is associated to. Blocks ~40-60 s at 200 ms per probe.
// Refuses when the device is not on a network, rather than returning an empty scan that
// looks like "nothing is here".
bool runLanScan(LanScan &out);

bool saveLanScan(const LanScan &s, const char *path = "/vajra_lan.csv");

// Fetch / from a host and pull the three strings that identify it. Refuses on timeout
// rather than returning a struct full of zeroes that looks like a scan result.
bool grabBanner(uint32_t ip, uint16_t port, Banner &out);

// Match the banner against the vendors that dominate the Indian market.
// Returns the vendor name, or nullptr when nothing matches.
const char *matchCameraVendor(const Banner &b);

// Does the camera's own RTSP server answer without credentials? This is the single
// most common finding on cheap cameras and it takes one request to establish.
//   returns 1 = stream offered with no auth, 0 = auth demanded, -1 = no RTSP
int probeRtspOpen(uint32_t ip, char *urlOut, size_t urlLen);

void summariseLanScan(const LanScan &s, char *out, size_t outLen);

// -------------------------------------------------------------------------------------
//  Shared
// -------------------------------------------------------------------------------------
const char *vnaBandName(VnaBand b);

} // namespace VjCombo

#endif // __VAJRA_COMBO_H__
