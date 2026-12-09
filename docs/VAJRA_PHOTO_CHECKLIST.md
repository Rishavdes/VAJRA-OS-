# VAJRA — Photo Checklist (parcel aane ke baad)

**Rule #1:** Kuch bhi power mat do. Pehle photo. Phir main batata hoon kaunsa wire.

---

## 🔴 TIER 1 — sirf ye 5 (inke bina main aage nahi badh sakta)

| # | Photo | Kaise | Kya clear karega |
|---|---|---|---|
| **1** | **TFT ka 14-pin header** — labels padhne layak | Table par flat rakho, phone ko **10–15 cm** door, **flash OFF**, ceiling light on. Ek **macro/close-up** shot | **Pin order** — VCC pehla hai ya GND, BL ka naam, SDO/SDI ka order |
| **2** | **TFT ka back side** (poora PCB) | Same, seedha upar se | **J1 jumper** closed/open · controller chip ka number (U1 par kya likha hai) |
| **3** | **PN532 ke 2 DIP switch** ka close-up | 5 cm, seedha upar se | Abhi **SW1/SW2** kis position par hain (0/0 = UART) |
| **4** | **S3-PRO board ka TOP** (silkscreen) | Poora board, **"S3-PRO"** aur **EdgeHax** logo dikhe | Pin labels + kaunsa USB-C UART hai |
| **5** | **S3-PRO board ka BOTTOM** | Palat ke, seedha upar se | **BATT pads** kahan hain · SD slot ka position |

---

## 🟡 TIER 2 — inke bina bhi kaam chalega, par risk rahega

| # | Photo | Kyun |
|---|---|---|
| 6 | **LoRa module** (ANT side) | ANT pad hai ya SMA socket — **pigtail solder karna hai ya nahi** |
| 7 | **CC1101 module** ke 8 pins | Pin 1 kaun sa hai (square pad) |
| 8 | **NRF24L01+PA+LNA** | 2×4 header ka orientation |
| 9 | **RDM6300** | P1 / P2 / P3 ka print |
| 10 | **AMS1117 + MT3608** (dono ek saath) | MT3608 ka **IN/OUT** pad order · AMS1117 soldered hai ya nahi |
| 11 | **Resistor packets** | 1k / 10k / 220R / 4.7k — confirm 20k nahi hai |

---

## 📸 Photo kaise lena (3 rule)

1. **Flash OFF** — flash se silkscreen par white glare aata hai, labels mit jaate hain
2. **Seedha upar se (90°)** — tirchha angle = labels distort
3. **Ek photo mein ek cheez** — poora desk nahi, sirf wo module

**Zoom test:** photo khol ke **zoom karo**. Agar aap khud label padh sakte ho → main bhi padh lunga.

---

## ⚡ Parcel khulte hi — 3 safety checks

| Check | Kaise | Kyun |
|---|---|---|
| **1. TFT ka J1 jumper** | Photo 2 dekho — 2 pads ke beech **solder blob** hai ya nahi | Blob = closed = **sirf 3.3V** chalega. Open = 5V chalega. **Galat = jal jayega** |
| **2. MT3608 ki pot** | Power dene se **pehle** multimeter se output naapo, **koi load nahi** | Factory se **28V tak** aa sakta hai |
| **3. Battery polarity** | 18650 ka **+ aur −** holder par sahi | Ulta = TP4056 jal jayega |

---

## 📤 Photo bhejte waqt

- Naam/number likh do: **"1", "2", "3"...** — main checklist se match kar lunga
- Ek hi message mein sab bhej do, alag-alag nahi
- Blurry lage to dubara — **ek saaf photo > 5 blurry**

---

## 🎯 Photo aane ke baad main kya karunga

1. Har pin ka **asli naam** netlist mein lock
2. **TFT driver** (ILI9341 / ST7789) final
3. **RESET + BL** ka faisla — aur batata hoon kaunsa GPIO kaatna padega
4. Naya **4K map** — ab **zero `?`**
5. `validate_netlist.py` → 0 errors
6. GitHub + Drive par push

**Tab tak: kuch bhi connect mat karo, kuch bhi power mat do.**
