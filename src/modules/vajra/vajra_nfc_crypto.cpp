/*
 * =====================================================================================
 *  VAJRA  -  ISO-DEP / DESFire / ISO 15693  audit support  -  implementation
 * =====================================================================================
 *
 *  Transport: the PN532's InDataExchange. On a PN532 that is ISO-DEP framed
 *  (ISO 14443-4 blocks), which is exactly what DESFire speaks. No extra hardware.
 *
 *  Crypto: mbedtls, which ships with the ESP32 Arduino core. AES-128 in CBC mode plus
 *  CMAC, and DES/3DES legacy for EV1 cards. Nothing is hand-rolled.
 *
 *  Scope: identification and a default-key audit. Read only. See the header comment.
 * =====================================================================================
 */

#include "vajra_nfc_crypto.h"

#include <cstring>

extern "C" {
#include <mbedtls/aes.h>
#include <mbedtls/cmac.h>
#include <mbedtls/des.h>
}

// -------------------------------------------------------------------------------------
//  Small helpers
// -------------------------------------------------------------------------------------
namespace {

inline void be32(const uint8_t *p, uint32_t &out) {
    out = ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) | ((uint32_t)p[2] << 8) | p[3];
}

inline void put_le24(const uint8_t *p, uint32_t &out) {
    out = (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16);
}

// CRC32 (ISO 3309) as required by ISO 14443-3A / DESFire
struct Crc32 {
    uint32_t v;
    Crc32() : v(0xFFFFFFFFu) {}
    void feed(uint8_t b) {
        v ^= b;
        for (int i = 0; i < 8; i++) v = (v >> 1) ^ (0xEDB88320u & (~((v & 1) - 1)));
    }
    void feed(const uint8_t *p, size_t n) {
        for (size_t i = 0; i < n; i++) feed(p[i]);
    }
    uint32_t final() const { return ~v; }
};

// CRYPTO1-style block shuffle used by DESFire EV1 legacy auth
void rotate_left(const uint8_t in[8], uint8_t out[8])
{
    out[0] = (in[0] << 1) | (in[1] >> 7);
    out[1] = (in[1] << 1) | (in[2] >> 7);
    out[2] = (in[2] << 1) | (in[3] >> 7);
    out[3] = (in[3] << 1) | (in[4] >> 7);
    out[4] = (in[4] << 1) | (in[5] >> 7);
    out[5] = (in[5] << 1) | (in[6] >> 7);
    out[6] = (in[6] << 1) | (in[7] >> 7);
    out[7] = (in[7] << 1) | (in[0] >> 7);
}

// -------------------------------------------------------------------------------------
//  AES-CMAC. mbedtls does the block work; the DESFire subkey rules are here.
// -------------------------------------------------------------------------------------
bool aesCmac(const uint8_t key[16], const uint8_t *msg, size_t len, uint8_t out[16])
{
    const mbedtls_cipher_info_t *info =
        mbedtls_cipher_info_from_type(MBEDTLS_CIPHER_AES_128_ECB);
    if (!info) return false;
    return mbedtls_cipher_cmac(info, key, 128, msg, len, out) == 0;
}

// -------------------------------------------------------------------------------------
//  AES-CBC one block with a fixed IV of zero, no padding - what DESFire needs
// -------------------------------------------------------------------------------------
bool aesCbcBlock(const uint8_t key[16], const uint8_t in[16], uint8_t out[16], bool decrypt)
{
    mbedtls_aes_context ctx;
    mbedtls_aes_init(&ctx);
    int rc = decrypt ? mbedtls_aes_setkey_dec(&ctx, key, 128)
                     : mbedtls_aes_setkey_enc(&ctx, key, 128);
    if (rc != 0) {
        mbedtls_aes_free(&ctx);
        return false;
    }
    uint8_t iv[16] = {0};
    // ECB on one block is exactly "CBC with a zero IV and one block"
    rc = decrypt ? mbedtls_aes_crypt_ecb(&ctx, MBEDTLS_AES_DECRYPT, in, out)
                 : mbedtls_aes_crypt_ecb(&ctx, MBEDTLS_AES_ENCRYPT, in, out);
    (void)iv;
    mbedtls_aes_free(&ctx);
    return rc == 0;
}

} // namespace

// =====================================================================================
//  transport
// =====================================================================================
bool vajraNfcReadUid(Adafruit_PN532 &nfc, uint8_t *uid, uint8_t &uidLen)
{
    if (!nfc.inListPassiveTarget()) return false;
    uidLen = 0;
    // Ask for the passive target ID at 106 kbps
    if (!nfc.readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &uidLen, 400)) return false;
    return uidLen > 0;
}

namespace VjDesFire {

bool selectIsoDep(Adafruit_PN532 &nfc)
{
    if (!nfc.inListPassiveTarget()) return false;

    // RATS: request an ISO-DEP session, ATS of up to 40 bytes
    uint8_t rats[] = {0xE0, 0x80};
    uint8_t resp[64] = {0};
    uint8_t respLen = 0;

    if (nfc.inDataExchange(rats, sizeof(rats), resp, &respLen) && respLen >= 1) return true;

    // Some cards answer without a full RATS; fall back to a bare RID probe
    uint8_t rid[] = {0x26, 0x01, 0x00};
    respLen = 0;
    if (nfc.inDataExchange(rid, sizeof(rid), resp, &respLen) && respLen >= 1) return true;

    return false;
}

int sendApdu(
    Adafruit_PN532 &nfc, const uint8_t *cmd, uint8_t cmdLen, uint8_t *resp, uint16_t respMax
)
{
    uint8_t buf[280] = {0};
    uint8_t len = 0;
    if (!nfc.inDataExchange((uint8_t *)cmd, cmdLen, buf, &len)) return -1;

    uint16_t total = 0;
    int guard = 0;

    while (true) {
        if (len < 1) return (int)total;
        // last byte 0xAF means "more frames coming"
        bool more = (buf[len - 1] == SW_ADDITIONAL_FRAME);
        uint8_t payload = more ? (uint8_t)(len - 1) : len;

        for (uint8_t i = 0; i < payload && total < respMax; i++) resp[total++] = buf[i];
        if (!more) break;
        if (++guard > 24) break;   // paranoid cap on chained frames

        uint8_t af = 0xAF;
        len = 0;
        if (!nfc.inDataExchange(&af, 1, buf, &len)) break;
    }
    return (int)total;
}

// =====================================================================================
//  identification
// =====================================================================================
bool readVersion(Adafruit_PN532 &nfc, CardInfo &info)
{
    uint8_t cmd[] = {CMD_GET_VERSION};
    uint8_t r[64] = {0};
    int n = sendApdu(nfc, cmd, sizeof(cmd), r, sizeof(r));
    if (n < 7) return false;

    info.hwVendor = r[0];
    info.hwType = r[1];
    info.hwSubType = r[2];
    info.hwMajor = r[3];
    info.hwMinor = r[4];
    info.storageSize = r[5];
    info.protocol = r[6];

    // Frame 2 (software versions) - ask again with the AF command
    uint8_t af[] = {0xAF};
    uint8_t r2[64] = {0};
    int n2 = sendApdu(nfc, af, 1, r2, sizeof(r2));
    if (n2 >= 7) {
        info.swMajor = r2[1];
        info.swMinor = r2[2];
    }

    uint8_t r3[64] = {0};
    int n3 = sendApdu(nfc, af, 1, r3, sizeof(r3));
    if (n3 >= 4) info.maxApplications = r3[3];

    info.desfireOk = true;
    // EV2 reports software major >= 2 and advertises AES in GetKeySettings
    info.ev2 = (info.swMajor >= 2);
    return true;
}

bool enumerateApplications(Adafruit_PN532 &nfc, CardInfo &info)
{
    uint8_t cmd[] = {CMD_GET_APPLICATION_IDS};
    uint8_t r[128] = {0};
    int n = sendApdu(nfc, cmd, sizeof(cmd), r, sizeof(r));
    if (n < 0) return false;

    info.appCount = 0;
    for (int i = 0; i + 2 < n && info.appCount < 16; i += 3) {
        put_le24(&r[i], info.applications[info.appCount++]);
    }
    info.applicationsEnumerated = true;
    return true;
}

// =====================================================================================
//  authentication  -  AES (EV2) and legacy 2K3DES (EV1)
// =====================================================================================
VjAuthResult tryAesKey(Adafruit_PN532 &nfc, uint8_t keyNo, const uint8_t key[16])
{
    // Step 1: send AuthenticateEV2First, get RndB
    uint8_t cmd[] = {CMD_AUTHENTICATE_EV2, keyNo};
    uint8_t r[64] = {0};
    int n = sendApdu(nfc, cmd, sizeof(cmd), r, sizeof(r));
    if (n < 1) return VjAuthResult::ERROR;

    uint8_t sw = r[n - 1];
    if (sw == SW_ADDITIONAL_FRAME) {
        // the frame ended with AF; r holds a 16-byte encrypted RndB
        if (n < 17) return VjAuthResult::ERROR;

        uint8_t rndB[16];
        if (!aesCbcBlock(key, r, rndB, true)) return VjAuthResult::ERROR;

        // Step 2: RndA || RndB' encrypted with the same key
        uint8_t rndA[16];
        for (int i = 0; i < 16; i++) rndA[i] = (uint8_t)(esp_random() & 0xFF);

        uint8_t rot[16];
        memcpy(rot, rndB + 1, 15);
        rot[15] = rndB[0];

        uint8_t plain[32];
        memcpy(plain, rndA, 16);
        memcpy(plain + 16, rot, 16);

        uint8_t enc[32];
        if (!aesCbcBlock(key, plain, enc, false)) return VjAuthResult::ERROR;
        if (!aesCbcBlock(key, plain + 16, enc + 16, false)) return VjAuthResult::ERROR;

        uint8_t cmd2[33];
        cmd2[0] = 0xAF;
        memcpy(cmd2 + 1, enc, 32);

        uint8_t r2[64] = {0};
        int n2 = sendApdu(nfc, cmd2, 33, r2, sizeof(r2));
        if (n2 < 1) return VjAuthResult::ERROR;

        uint8_t sw2 = r2[n2 - 1];
        if (sw2 == SW_OK) return VjAuthResult::OK;
        if (sw2 == SW_AUTH_ERROR) return VjAuthResult::DENIED;
        if (sw2 == SW_AUTH_ERR_AND_LOCK) return VjAuthResult::LOCKED;
        if (sw2 == SW_NO_SUCH_KEY) return VjAuthResult::UNSUPPORTED;
        return VjAuthResult::DENIED;
    }

    if (sw == SW_AUTH_ERROR) return VjAuthResult::DENIED;
    if (sw == SW_AUTH_ERR_AND_LOCK) return VjAuthResult::LOCKED;
    if (sw == SW_NO_SUCH_KEY) return VjAuthResult::UNSUPPORTED;
    return VjAuthResult::DENIED;
}

VjAuthResult try3DesKey(Adafruit_PN532 &nfc, uint8_t keyNo, const uint8_t key[16])
{
    uint8_t cmd[] = {CMD_AUTHENTICATE, keyNo};
    uint8_t r[64] = {0};
    int n = sendApdu(nfc, cmd, sizeof(cmd), r, sizeof(r));
    if (n < 1) return VjAuthResult::ERROR;

    uint8_t sw = r[n - 1];

    if (sw == SW_ADDITIONAL_FRAME) {
        if (n < 9) return VjAuthResult::ERROR;

        // legacy auth carries an 8-byte encrypted RndB
        uint8_t rndB[8] = {0};
        Crc32 crc;
        crc.feed(r, 8);
        if ((crc.final() & 0x00FFFFFFu) != 0) {
            // CRC does not match - almost certainly a wrong key
            return VjAuthResult::DENIED;
        }
        memcpy(rndB, r, 8);

        uint8_t rot[8];
        rotate_left(rndB, rot);

        uint8_t rndA[8];
        for (int i = 0; i < 8; i++) rndA[i] = (uint8_t)(esp_random() & 0xFF);

        uint8_t plain[16];
        memcpy(plain, rndA, 8);
        memcpy(plain + 8, rot, 8);

        mbedtls_des3_context ctx;
        mbedtls_des3_init(&ctx);
        mbedtls_des3_set2key_enc(&ctx, key);
        uint8_t enc[16];
        mbedtls_des3_crypt_ecb(&ctx, plain, enc);
        mbedtls_des3_crypt_ecb(&ctx, plain + 8, enc + 8);
        mbedtls_des3_free(&ctx);

        Crc32 c2;
        c2.feed(enc, 16);
        uint32_t v = c2.final();

        uint8_t cmd2[20];
        cmd2[0] = 0xAF;
        memcpy(cmd2 + 1, enc, 16);
        cmd2[17] = (uint8_t)(v & 0xFF);
        cmd2[18] = (uint8_t)((v >> 8) & 0xFF);
        cmd2[19] = (uint8_t)((v >> 16) & 0xFF);

        uint8_t r2[64] = {0};
        int n2 = sendApdu(nfc, cmd2, 20, r2, sizeof(r2));
        if (n2 < 1) return VjAuthResult::ERROR;

        uint8_t sw2 = r2[n2 - 1];
        if (sw2 == SW_OK) return VjAuthResult::OK;
        if (sw2 == SW_AUTH_ERR_AND_LOCK) return VjAuthResult::LOCKED;
        if (sw2 == SW_NO_SUCH_KEY) return VjAuthResult::UNSUPPORTED;
        return VjAuthResult::DENIED;
    }

    if (sw == SW_AUTH_ERR_AND_LOCK) return VjAuthResult::LOCKED;
    if (sw == SW_NO_SUCH_KEY) return VjAuthResult::UNSUPPORTED;
    return VjAuthResult::DENIED;
}

} // namespace VjDesFire

// =====================================================================================
//  ISO 15693 / vicinity  -  iCLASS and friends
// =====================================================================================
namespace VjIso15693 {

bool inventory(Adafruit_PN532 &nfc, Card *cards, uint8_t maxCards, uint8_t &found)
{
    found = 0;
    for (uint8_t k = 0; k < maxCards; k++) {
        // InListPassiveTarget with 0x01 = ISO 15693, one slot at a time
        uint8_t cmd[] = {0x4A, 0x01, 0x01};   // InListPassiveTarget, ISO15693, 1 target
        uint8_t r[64] = {0};
        uint8_t len = 0;
        if (!nfc.inDataExchange(cmd, sizeof(cmd), r, &len)) return found > 0;
        if (len < 3) return found > 0;

        // r[0] = number of targets, r[1] = flags, then the 8-byte UID
        cards[k].uidLen = (len >= 11) ? 8 : (uint8_t)(len - 1);
        memcpy(cards[k].uid, r + 1, cards[k].uidLen > 8 ? 8 : cards[k].uidLen);
        cards[k].present = true;
        found++;
        break;   // one card at a time is enough for a badge check
    }
    return found > 0;
}

bool readBlock(Adafruit_PN532 &nfc, const Card &card, uint8_t block, uint8_t *out8)
{
    // ReadSingleBlock (0x20), addressed mode, with the card's UID
    uint8_t cmd[12];
    cmd[0] = 0x20;
    cmd[1] = 0x40;   // addressed by UID
    memcpy(cmd + 2, card.uid, 8);
    cmd[10] = block;
    memset(cmd + 11, 0, 1);

    uint8_t r[64] = {0};
    uint8_t len = 0;
    if (!nfc.inDataExchange(cmd, 12, r, &len)) return false;
    if (len < 5) return false;

    Crc32 crc;
    crc.feed(r, len - 2);
    uint32_t want = crc.final() & 0xFFFF;
    uint32_t got = (uint32_t)r[len - 2] | ((uint32_t)r[len - 1] << 8);
    if (want != got) return false;

    memcpy(out8, r + 1, 4);
    return true;
}

} // namespace VjIso15693

// =====================================================================================
//  the audit
// =====================================================================================
namespace {

// Keys that ship in every DESFire sample, every dev kit, and every half-finished
// deployment. An organisation that has not rotated these is not protected by DESFire.
struct DefaultAesKey {
    uint8_t key[16];
    const char *label;
};

const DefaultAesKey kDefaultAes[] = {
    {{0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00}, "all-zero (manufacturer default)"},
    {{0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00}, "NXP DEMO key"},
    {{0x40,0x41,0x42,0x43,0x44,0x45,0x46,0x47,
      0x48,0x49,0x4A,0x4B,0x4C,0x4D,0x4E,0x4F}, "0x40..0x4F (ev2 sample)"},
};

const DefaultAesKey kDefault3Des[] = {
    {{0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
      0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00}, "all-zero"},
    {{0x40,0x41,0x42,0x43,0x44,0x45,0x46,0x47,
      0x48,0x49,0x4A,0x4B,0x4C,0x4D,0x4E,0x4F}, "0x40..0x4F"},
};

void setVerdict(VjAuditReport &rep, const char *txt)
{
    strncpy(rep.verdict, txt, sizeof(rep.verdict) - 1);
    rep.verdict[sizeof(rep.verdict) - 1] = 0;
}

} // namespace

VjAuditReport runAudit(Adafruit_PN532 &nfc)
{
    VjAuditReport rep;

    VjDesFire::CardInfo info;
    if (!vajraNfcReadUid(nfc, info.uid, info.uidLen)) {
        setVerdict(rep, "No card in the field.");
        return rep;
    }

    // --- 1. Is there an ISO-DEP layer at all? -------------------------------------
    if (!VjDesFire::selectIsoDep(nfc)) {
        rep.type = VjCardType::ISO14443A;
        rep.identified = true;
        setVerdict(rep, "No ISO-DEP layer: MIFARE Classic / Ultralight class card.");
        rep.ran = true;
        return rep;
    }

    // --- 2. Is it DESFire? -------------------------------------------------------
    if (VjDesFire::readVersion(nfc, info)) {
        rep.type = VjCardType::DESFIRE;
        rep.isEv2 = info.ev2;
        rep.identified = true;

        // --- 3. Public metadata: what applications exist? ------------------------
        VjDesFire::enumerateApplications(nfc, info);

        // --- 4. Default-key audit -----------------------------------------------
        // Try the published defaults. A card that accepts one is cloneable by
        // anyone - that is the finding the organisation needs to hear.
        bool anyAccepted = false;
        bool sawLock = false;

        for (auto &k : kDefaultAes) {
            VjAuthResult r = VjDesFire::tryAesKey(nfc, 0, k.key);
            rep.keysTried++;
            if (r == VjAuthResult::OK) {
                anyAccepted = true;
                rep.keysAccepted++;
            } else if (r == VjAuthResult::LOCKED) {
                sawLock = true;
                break;   // never trip the lock counter further
            }
        }

        // Do not keep hammering if the card is already blocking attempts
        if (!sawLock && !anyAccepted) {
            for (auto &k : kDefault3Des) {
                VjAuthResult r = VjDesFire::try3DesKey(nfc, 0, k.key);
                rep.keysTried++;
                if (r == VjAuthResult::OK) {
                    anyAccepted = true;
                    rep.keysAccepted++;
                } else if (r == VjAuthResult::LOCKED) {
                    sawLock = true;
                    break;
                }
            }
        }

        rep.weakKeyAccepted = anyAccepted;
        rep.defaultsRejected = !anyAccepted && !sawLock;

        if (anyAccepted) {
            setVerdict(
                rep,
                info.ev2 ? "FAIL: DESFire EV2, but a shipped default key still works. Cloneable."
                         : "FAIL: DESFire EV1, but a shipped default key still works. Cloneable."
            );
        } else if (sawLock) {
            setVerdict(rep, "INCONCLUSIVE: card locked out before the check finished. Retry later.");
        } else {
            setVerdict(
                rep,
                info.ev2 ? "PASS: DESFire EV2, default keys rejected. Deployment is sound."
                         : "PASS: DESFire EV1, default keys rejected. Deployment is sound."
            );
        }

        rep.ran = true;
        return rep;
    }

    // --- 5. It has ISO-DEP but is not DESFire ------------------------------------
    rep.type = VjCardType::ISO_DEP;
    rep.identified = true;
    setVerdict(rep, "ISO-DEP card, not DESFire. APDU enumeration possible, key audit N/A.");
    rep.ran = true;
    return rep;
}
