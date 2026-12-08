# ⛔ READ THIS FIRST — before touching any VAJRA pin, wire or case

**Source of truth file → [`VAJRA_PIN_BUDGET_LOCKED.md`](VAJRA_PIN_BUDGET_LOCKED.md)**

Ise har baar padho (human ya AI). Isme hai:
- final GPIO map (code se verify kiya hua)
- 3 pin conflicts jo fix hue
- power tree (18650 → MT3608 5 V → AMS1117 3.3 V)
- level-shifting list (5 V signals)
- RF antenna placement rules
- stack-height / backplane faisla
- locked cart total

Agar is file aur kisi purane note mein farq ho — **ye file jeetegi**, kyunki ye
`boards/vajra-s3/interface.cpp` aur `boards/vajra-s3/vajra-s3.ini` se derived hai.

> Baaki purane docs (`VAJRA_BODY_AND_WIRING.md`, `VAJRA_CART_FINAL_CHECK.md`, etc.)
> reference ke liye hain, authoritative nahi.
