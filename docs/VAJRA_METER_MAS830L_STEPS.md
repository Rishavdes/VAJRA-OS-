# VAJRA — aapke meter (UNITY MAS830L) ke exact steps

Aapka meter: **MAS830L** (UNITY brand — Mastech MAS830L ka clone, same dial,
same 2000-count display). Ye guide sirf **isi meter** ke liye hai.

Chart: `docs/VAJRA_MAS830L.png` — usme aapki hi photo par 1–8 number lage hain.

---

## 0. Meter ka anatomy — 3 line mein

1. **Upar** = screen (display) + `H` button (hold = reading freeze) + 💡 (light).
2. **Beech mein** = dial. Isko ghumate hain — **kya naapna hai** wo chunte hain.
3. **Neeche** = 3 sockets + ek fuse wala gol dabba.

> ⚠️ Neeche sabse **baayein** wala gol dabba **fuse** hai — usko kholna/ghumaana
> nahi. Sirf socket mein probe lagti hai.

---

## 1. Probe lagana

| Probe | Socket | Chart pe |
|---|---|---|
| **KAALI** (black) | **COM** — beech wala socket | **2** |
| **LAAL** (red) | **V Ω mA** — daayein wala socket | **3** |
| — | **10 A** — baayein wala | **1 — KABHI NAHI** |

**Kyun 10 A nahi:** wo socket **current** naapne ke liye hai, aur usme koi fuse
nahi hota. Galti se usme 5V naapa to meter ke andar **short** ho jata hai.
Aapko current kabhi naapna hi nahi hai. **Us socket ko chhoona hi nahi.**

---

## 2. Dial ke 4 hisse (aapke meter par)

Ghumate hue dekho — dial ke chaaron taraf 4 alag group hain:

| Group | Kahan | Kya | VAJRA mein |
|---|---|---|---|
| `OFF` | upar beech | band | **kaam khatam = yahan** |
| `V~` 200 / 600 | upar baayein (neela) | AC volt | **nahi** |
| `A⎓` 200µ / 2m / 20m / 200m | baayein | current | **nahi** |
| **`V⎓` 600 / 200 / 20 / 2 / 200m** | **daayein** | **DC volt** | **✅ yahi** |
| `2M` / `200k` / Ω | **neeche daayein** | resistance + beep | **✅ beep ke liye** |
| `hFE` | neeche daayein | transistor | nahi |

**Do position yaad rakho, bas:**
- **Volt naapna** → `V⎓` wale hisse mein **20**
- **Beep** → neeche-daayein wale hisse mein Ω / 🔊

---

## 3. STEP 1 — Beep test (sabse pehle, 60 second)

1. **Dial** ko neeche-daayein wale block par ghumao (jahan `2M` / `200k` likha hai).
2. **Dono probe ke dhaatu wale sire aapas mein touch karo** (tip-to-tip).
3. **Suno.**

| Kya hua | Matlab | Aage |
|---|---|---|
| **Beep aayi** ✅ | meter theek, probes theek | aage badho |
| **Beep nahi aayi**, screen par `00.0` | karib hai — dial ek notch aage karo | dobara try |
| **Beep nahi**, screen par `1` ya `OL` | dial galat position par hai | dial ghumao, dobara |
| Beep nahi, screen blank | **battery khatam** — meter ke peeche ka screw kholke 9V battery badlo | phir dobara |

> **Ye test har baar pehle karo.** Agar ye fail ho raha hai to aage kuch bhi
> naapo — reading galat aayegi.

**Screen padhna:** `00.0` = juda hua, `1` / `OL` = kata hua.

---

## 4. STEP 2 — Volt naapna (DC)

1. **Dial** ko `V⎓` wale hisse mein **20** par ghumao.
   - *20 ka matlab:* 20 volt tak naap sakta hai. Hamare 3.3V / 5V usme aa jaate hain.
2. **Kaali probe** ko **GND** par **tika do** — halka dabao, pakad ke rakho.
3. **Laal probe** se **ek-ek pad** chhuo. Probe ki **nok** se touch karo — **dabao
   mat**, warna paas wale pad se bhi mil jayega.
4. **Screen padho.**

> Probe haath mein kaamp sakta hai — `3.2` aur `3.3` ke beech jhoolna normal hai.
> Ek jaisi reading nahi aa rahi to probe ko thoda sa aaram se tikao.

**Screen ka matlab:**

| Screen | Matlab |
|---|---|
| `3.30` | 3.3 V ✅ |
| `5.00` | 5.0 V ✅ |
| `3.70` | 18650 cell ✅ |
| `0.00` | board band hai, ya galat pad |
| `-5.00` | probe ulti lagi — **kuch nahi bigda**, dono swap karo |
| `1` ya `OL` | 20 se zyada — dial `200` par ghumao |

---

## 5. STEP 3 — Short check (board **band** karke)

Ye wo test hai jo "sab jal jaye" ko rokta hai.

**Pehle board ka power hatao** (USB nikalo, switch OFF).

Dial beep wale block par. Phir:

| Kahan-kahan | Beep aani chahiye? | Kyun |
|---|---|---|
| `GND` ↔ `GND` (2 alag GND pin) | ✅ **haan** | dono ek hi |
| `3V3` ↔ `GND` | ❌ **nahi** | beep = **short** |
| `5V` ↔ `GND` | ❌ **nahi** | beep = **short** |
| AMS1117 ka `IN-` ↔ `OUT-` | ✅ **haan** | dono GND |
| AMS1117 ka `IN+` ↔ `OUT+` | ❌ **nahi** | beep = IC bypass = sab jal |

**Beep aa gayi jahan nahi aani chahiye → power DENA BAND karo, mujhe batao.**

---

## 6. Aaj ke 5 readings — ye bharke bhejo

| # | Kya naapna | Dial | Chahiye | Aapka |
|---|---|---|---|---|
| 1 | 18650 cell: laal probe `+` par, kaali `-` par | V⎓ **20** | **3.7 V** | `_____ V` |
| 2 | MT3608 output: laal `VOUT+`, kaali `VOUT-` | V⎓ **20** | **5.0 V** | `_____ V` |
| 3 | AMS1117 output: laal `OUT+`, kaali `OUT-` | V⎓ **20** | **3.3 V** | `_____ V` |
| 4 | Board ka `VCC` pad (USB laga ke): laal `VCC`, kaali `GND` | V⎓ **20** | **3.3 V** | `_____ V` |
| 5 | `+5V` ↔ `GND` (board OFF) | beep | **beep nahi** | `beep / no beep` |

---

## 7. Do galtiyan jo sab karte hain

1. **Dial bhool jana.** Volt naapne se pehle dial `V⎓` par hai — ek baar dekho,
   phir probe lagao. (Current wale range mein volt naapa = meter ka fuse uda.)
2. **Probe dabana.** Pad chhota hota hai; probe dabane se paas wala pad bhi touch
   ho jata hai aur reading galat aati hai. **Touch karo, dabao mat.**

---

## 8. Meter ki safe baat

Multimeter **sirf padhta hai**, kuch bhejta nahi. 3.3V / 5V / 3.7V — teeno par
aapko **jhatka nahi lagega** aur board ko **kuch nahi hoga**.
Sirf ek cheez garam hoti hai: 18650 ka **plus aur minus seedha milna** (short).
Isliye cell ko haath mein pakad ke probe mat lagao — holder mein lagao, phir naapo.
