# Electrical Design — Helm HelpMet

> Status: draft rev 0.2 (1 Des 2026), belum dites di breadboard. Buat prototype demo (modul + perfboard). Versi produk ada di bagian paling bawah.
> CAD pod: acuan sekarang **CAD v5** (pack slide dari kiri, lihat [[K3 Smart Helmet — Product Spec Sheet]]). Script `hardware/fusion/HelpMetPod/HelpMetPod.py` (v0.2) udah gak jadi acuan. Schematic Fusion/EAGLE: `hardware/electronics/HelpMet.sch` (generate ulang: `python make_schematic.py`). Requirement: [[Hardware Design]].
> **rev 0.2 (1 Des):** D1 B5819W diganti **LM66100** (Audit C5) · soft-off lewat tombol dihapus (tahan 3 detik = SOS) · pack ngikutin CAD v5. `make_schematic.py` + `HelpMet.sch` udah rev 0.2 (2 Des). **`Electrical Schematic.svg` di bawah dan `HelpMet-Schematics.png` masih rev 0.1 (B5819W)**, export ulang dari Fusion sebelum dipakai di lampiran.

![[Electrical Schematic.svg]]

## Blok
```
[Battery Pack]            [Pod]                                   [Headband clip]
 LiPo 1S 500mAh           J1 pogo ─ VBAT ─┬─ D1 ─ 5V ─ ESP32-C3 SM
 + PCM (DW01A/8205A) ──── 3 pin           ├─ R1/R2 → GPIO3 (ADC)      3V3 ─┬─ GY-521 (I2C)
                                          └─ M1+ ───── kabel 6-core ────── M1 motor
                                Q1 AO3400 ← GPIO10 ─── M1− ─────────────── │
                                I2C GPIO6/7 ──────────────────────────────  VCNL4040
                                SW1 → GPIO5
```

## Power path
- **VBAT 3.0–4.2 V** dari pack lewat **J1 pogo 3P** (1 = GND, 2 = VBAT, 3 = spare buat ID/NTC pack nanti).
- **C1 220 µF** (low-profile polymer/tantalum) + **C2 10 µF** di VBAT, nahan lonjakan TX WiFi (±350 mA) dan kontak pogo yang sempat goyang. Spec sheet dulu minta elco 470 µF, tapi gak muat di pod v0.2 (tinggi rongga ±5.5 mm). **Cek ulang di CAD v5**: kalau muat, naikin ke 470 µF.
- **D1 = LM66100 ideal diode** (SC-70, ±28 mV drop di 350 mA), VBAT → pin **5V** Super Mini → LDO onboard (ME6211) → **3V3**. Fungsinya: pin 5V nyambung langsung ke VBUS USB, jadi tanpa D1 LiPo bakal di-charge mentah-mentah sama USB pas flashing dengan pack kepasang. ~~B5819W~~ diganti karena drop-nya ±0.35–0.4 V di peak TX, rail 3V3 bisa turun ke ±2.95 V di VBAT 3.6 V (Audit C5).
- Dengan LM66100, drop cuma dari dropout LDO di peak (±0.2–0.3 V) → 3V3 aman sampai VBAT ±3.3–3.4 V. Firmware kirim `battery_low` di **< 3.5 V** (masih ada waktu buat tukar pack) dan **cutoff < 3.4 V** (deep sleep). Tetap diukur pakai scope pas WiFi TX.
- **Gak ada power off di tombol (1 Des).** Tahan tombol 3 detik = **SOS** (Audit M1). Mati total = cabut pack. Gak ada slide switch.

## Pin map (ESP32-C3 Super Mini)
Ngikutin spec sheet biar konsisten. LED status (GPIO4) di-drop karena requirement 30 Nov bilang output cuma getar.

| GPIO | Net | Ke | Catatan |
|---|---|---|---|
| 1 | IMU_INT | GY-521 INT | FIFO watermark / motion interrupt, bisa wake dari deep sleep. Free-fall dihitung di firmware, bukan interrupt FF (Audit 01 M4) |
| 3 | VBAT_SENSE | Divider R1/R2 100k/100k + C3 100n | ADC1_CH3, atten 12 dB, VBAT = 2 × Vadc |
| 5 | BTN | SW1 ke GND, R3 100k pull-up | Aktif LOW, debounce 30 ms di firmware. Tekan 1× = ACK, tahan 3 detik = SOS |
| 6 / 7 | SDA / SCL | GY-521 + VCNL4040 | **100 kHz** + bus recovery di firmware (kabel ke clip bisa lepas, Audit 01 M3) |
| 10 | MOT_PWM | Gate Q1 lewat R4 100 Ω, R5 100k pull-down | LEDC ~20 kHz (di atas pendengaran) |
| 20 | IR_INT | — | Opsional, butuh kabel ke-7. Default: VCNL4040 di-poll |
| 0, 4 | — | — | Spare. GPIO0 = ADC cadangan kalau ganti ke TCRT5000 |
| 2, 8, 9 | — | — | Strapping, jangan dipakai (8 = LED onboard, 9 = BOOT) |
| 21 | — | — | UART TX buat debug |

Deep sleep wake di C3 cuma bisa dari GPIO0–5. BTN (5) dan IMU_INT (1) dua-duanya masuk (deep sleep sekarang cuma kepake kalau `battery_low` kritis, bukan buat power off).

## Driver motor
- **M1** coin ERM 10 mm 3 V (±80 mA), di forehead clip (dahi). Ditenagai **VBAT**, bukan 3V3 (biar gak bebanin LDO).
- **Q1 AO3400** low-side. Vgs(th) maks 1.45 V, jadi full on di 3.3 V gate.
- **D2 1N4148W** flyback di pod (katoda ke VBAT), dekat Q1.
- Motor rating 3 V, VBAT sampai 4.2 V. Firmware set **duty ≈ 3.0 / VBAT** (contoh: VBAT 4.2 V → 71%) biar getaran konsisten dari pack penuh sampai mau habis.

## Kabel pod ↔ forehead clip (J2 → J3)
6-core, JST-PH 6P di sisi clip (biar clip bisa dilepas). Lewat bawah bibir helm, shell gak dibor.

| Pin | Net | Catatan |
|---|---|---|
| 1 | MOT+ (VBAT) | Arus motor |
| 2 | MOT− (drain Q1) | Arus motor |
| 3 | GND | |
| 4 | 3V3 | VCNL4040 VIN |
| 5 | SDA | |
| 6 | SCL | |

Pull-up I2C: 4.7k di GY-521 paralel 10k di breakout VCNL4040 ≈ 3.2k. Cukup buat kabel ±35–50 cm.

## Wiring checklist (perfboard)
1. Pogo J1: pin2 → VBAT rail, pin1 → GND rail, pin3 gak dipakai.
2. VBAT rail: C1 (+), C2, R1, VIN D1 (LM66100), katoda D2, J2-1.
3. VOUT D1 → pin **5V** Super Mini. CE LM66100 → GND (selalu on).
4. Node R1/R2/C3 → GPIO3.
5. 3V3 Super Mini → VCC GY-521, R3, J2-4.
6. GPIO5 → node R3/SW1, kaki SW1 lain → GND.
7. GPIO10 → R4 → gate Q1; R5 gate → GND; source Q1 → GND; drain Q1 → anoda D2 + J2-2.
8. GPIO6/7 → SDA/SCL GY-521 + J2-5/6. AD0 GY-521 → GND. INT GY-521 → GPIO1.
9. Cabut LED power di Super Mini dan GY-521 (hemat ±2–4 mA).

## BOM demo
Target < Rp150rb parts. Harga perkiraan marketplace.

| Ref | Part | Status | Est. (Rp) |
|---|---|---|---|
| U1 | ESP32-C3 Super Mini | Cek: ESP32 yang udah ada itu C3 Super Mini? Kalau bukan, beli | 0 / 35.000 |
| U2 | GY-521 (MPU6050) | Udah punya (cek modelnya) | 0 |
| U3 | VCNL4040 breakout (CJMCU) | Beli. Fallback TCRT5000 Rp5rb (analog ke GPIO0, kena sinar matahari) | 45.000 |
| M1 | Coin motor 10 mm 3 V | Udah punya | 0 |
| BT1 | LiPo 1S 500 mAh + PCM | Udah punya (cek ukuran: CAD v5 asumsi 502540) | 0 |
| Q1 | AO3400 SOT-23 | Beli (+ adaptor SOT-23, atau solder dead-bug) | 3.000 |
| D1 | LM66100 SC-70 (+ adaptor) | Beli | 10.000 |
| D2 | 1N4148W / 1N4148 | Beli | 500 |
| R1–R5 | 100k ×4, 100 Ω ×1 | Beli | 2.000 |
| C1–C3 | 220 µF low-profile, 10 µF, 100 nF | Beli | 5.000 |
| SW1 | Tactile 6×6, tinggi 7 mm | Beli | 1.000 |
| J1 | Konektor pogo 2.54 mm 3P (male + target flat) | Beli | 10.000 |
| J2/J3 | Kabel 6-core + JST-PH 6P | Beli | 8.000 |
| — | Perfboard kecil, filament PETG | Beli / ada | 10.000 |
| | **Total yang dibeli** | | **±Rp95–130rb** |

Angka di atas = parts demo yang perlu dibeli. Angka proposal (versi produk lengkap, semua part dihitung) = **±Rp240rb**, lihat Spec Sheet.

## Power budget
| Komponen | Demo (WiFi PS off) | Shift (modem-sleep DTIM 1) |
|---|---|---|
| ESP32-C3 + WiFi | 80–100 mA | 20–30 mA |
| MPU6050 accel-only | ±0.5 mA | ±0.5 mA |
| VCNL4040 (poll 1 Hz) | < 0.2 mA | < 0.2 mA |
| LDO Iq + divider (21 µA) | ±0.06 mA | ±0.06 mA |
| Motor (rata-rata, ±1% waktu) | ±1 mA | ±1 mA |
| **Total** | **±85–105 mA** | **±25–35 mA** |
| Runtime 500 mAh × 85% | **±4–5 jam** | **±12–17 jam** |

Angka yang dipakai proposal: **±10 jam** (konservatif, 37 mA × derating 80%, sama dengan Spec Sheet). Range di atas dari datasheet; ukur pakai USB meter di prototype.

## Cara pack dipasang (CAD v5, acuan sejak 1 Des)
- Pack **digeser masuk dari kiri** lewat rail di lid pod, dikunci snap arm. Ditarik ke samping kiri, karena kalau ke bawah pack nabrak brim (jalur tarik udah dicek di CAD).
- Keyed: pack gak bisa kepasang terbalik, jadi pogo VBAT/GND gak mungkin kebalik. Nomor pack di cover.
- Pogo 3 pin di blok pogo lid, kena pad flat di pack. **Preload dinaikin ke ±⅔ travel** biar kontak gak lepas pas benturan (Audit M2).
- ~~CAD v0.2 (tekan lurus + 2 snap arm)~~ udah gak dipakai.

## Versi produk (buat proposal)
| Bagian | Demo | Produk |
|---|---|---|
| MCU | Super Mini (modul) | ESP32-C3-MINI-1 di PCB custom |
| Impact | MPU6050 ±16 g | ADXL375 (±200 g) buat benturan + IMU 6-axis buat fall |
| Haptic | ERM + AO3400 | DRV2605L + LRA (pola lebih tegas, hemat) |
| Power | LM66100 + LDO onboard | Ideal-diode / power-mux, LDO 3V3 low-Iq, fuel gauge (MAX17048) |
| Proteksi | — | TVS di kontak pogo, ESD di tombol & kabel |
| Konektor | Pogo + pad lem | Pogo sealed + gasket, IP54 |

## Belum diputuskan / perlu dicek
- [ ] ESP32 dan IMU yang udah ada itu model apa? (pin map ini asumsi C3 Super Mini + GY-521)
- [ ] Ukuran sel LiPo asli (CAD v5 asumsi 502540)
- [x] Posisi motor + VCNL4040: **forehead clip (dahi)**, keputusan 1 Des
- [x] Generate ulang schematic (`make_schematic.py`) buat LM66100 (2 Des, `HelpMet.sch` rev 0.2)
- [ ] Export ulang `Electrical Schematic.svg` + `HelpMet-Schematics.png` dari Fusion (masih rev 0.1)
- [ ] C1 470 µF muat di CAD v5?
- [ ] Panjang pogo pin yang dibeli → update CAD v5
- [ ] Tes I2C 100 kHz lewat kabel + bus recovery (cabut JST pas transaksi, bus harus pulih)
