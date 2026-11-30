# Electrical Design — Helm HelpMet

> Status: draft rev 0.1 (30 Nov 2026), belum dites di breadboard. Buat prototype demo (modul + perfboard). Versi produk ada di bagian paling bawah.
> CAD pod: `hardware/fusion/HelpMetPod/HelpMetPod.py` (v0.2). Schematic Fusion/EAGLE: `hardware/electronics/HelpMet.sch` (generate ulang: `python make_schematic.py`). Requirement: [[Hardware Design]]. Spec lama: [[K3 Smart Helmet — Product Spec Sheet]].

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
- **C1 220 µF** (low-profile polymer/tantalum) + **C2 10 µF** di VBAT, nahan lonjakan TX WiFi (±350 mA) dan kontak pogo yang sempat goyang. Spec sheet minta elco 470 µF, tapi gak muat di pod v0.2 (tinggi rongga ±5.5 mm).
- **D1 Schottky B5819W**, VBAT → pin **5V** Super Mini → LDO onboard (ME6211) → **3V3**. Fungsinya: pin 5V nyambung langsung ke VBUS USB, jadi tanpa D1 LiPo bakal di-charge mentah-mentah sama USB pas flashing dengan pack kepasang.
- Drop D1 ±0.25 V + dropout LDO ±0.1 V → 3V3 masih aman sampai VBAT ±3.4 V. Di bawah itu firmware kirim `battery_low` terus soft-off.
- **Off = soft-off.** Tahan tombol 3 detik → deep sleep (±60 µA). Mati total = cabut pack. Slide switch di spec sheet di-drop karena requirement 30 Nov: tombol = power.

## Pin map (ESP32-C3 Super Mini)
Ngikutin spec sheet biar konsisten. LED status (GPIO4) di-drop karena requirement 30 Nov bilang output cuma getar.

| GPIO | Net | Ke | Catatan |
|---|---|---|---|
| 1 | IMU_INT | GY-521 INT | Motion / free-fall interrupt, bisa wake dari deep sleep |
| 3 | VBAT_SENSE | Divider R1/R2 100k/100k + C3 100n | ADC1_CH3, atten 12 dB, VBAT = 2 × Vadc |
| 5 | BTN | SW1 ke GND, R3 100k pull-up | Aktif LOW, debounce 30 ms di firmware, wake deep sleep |
| 6 / 7 | SDA / SCL | GY-521 + VCNL4040 | 100–400 kHz. Kalau error di kabel panjang, turunin ke 100 kHz |
| 10 | MOT_PWM | Gate Q1 lewat R4 100 Ω, R5 100k pull-down | LEDC ~20 kHz (di atas pendengaran) |
| 20 | IR_INT | — | Opsional, butuh kabel ke-7. Default: VCNL4040 di-poll |
| 0, 4 | — | — | Spare. GPIO0 = ADC cadangan kalau ganti ke TCRT5000 |
| 2, 8, 9 | — | — | Strapping, jangan dipakai (8 = LED onboard, 9 = BOOT) |
| 21 | — | — | UART TX buat debug |

Deep sleep wake di C3 cuma bisa dari GPIO0–5. BTN (5) dan IMU_INT (1) dua-duanya masuk.

## Driver motor
- **M1** coin ERM 10 mm 3 V (±80 mA), di headband clip. Ditenagai **VBAT**, bukan 3V3 (biar gak bebanin LDO).
- **Q1 AO3400** low-side. Vgs(th) maks 1.45 V, jadi full on di 3.3 V gate.
- **D2 1N4148W** flyback di pod (katoda ke VBAT), dekat Q1.
- Motor rating 3 V, VBAT sampai 4.2 V. Firmware set **duty ≈ 3.0 / VBAT** (contoh: VBAT 4.2 V → 71%) biar getaran konsisten dari pack penuh sampai mau habis.

## Kabel pod ↔ headband (J2 → J3)
6-core, JST-PH 6P di sisi headband (biar headband bisa dilepas). Lewat bawah bibir helm, shell gak dibor.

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
2. VBAT rail: C1 (+), C2, R1, anoda D1, katoda D2, J2-1.
3. Katoda D1 → pin **5V** Super Mini.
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
| BT1 | LiPo 1S 500 mAh + PCM | Udah punya (cek ukuran: CAD asumsi 503035) | 0 |
| Q1 | AO3400 SOT-23 | Beli (+ adaptor SOT-23, atau solder dead-bug) | 3.000 |
| D1 | B5819W / SS14 | Beli | 1.000 |
| D2 | 1N4148W / 1N4148 | Beli | 500 |
| R1–R5 | 100k ×4, 100 Ω ×1 | Beli | 2.000 |
| C1–C3 | 220 µF low-profile, 10 µF, 100 nF | Beli | 5.000 |
| SW1 | Tactile 6×6, tinggi 7 mm | Beli | 1.000 |
| J1 | Konektor pogo 2.54 mm 3P (male + target flat) | Beli | 10.000 |
| J2/J3 | Kabel 6-core + JST-PH 6P | Beli | 8.000 |
| — | Perfboard kecil, filament PETG | Beli / ada | 10.000 |
| | **Total yang dibeli** | | **±Rp85–120rb** |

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

Spec sheet nulis ±37 mA / 10.8 jam, masih masuk range ini. Angka ini dari datasheet; ukur pakai USB meter di prototype.

## Cara pack dipasang (CAD v0.2)
- Pack ditekan lurus ke pod (arah keluar dari shell, jadi gak nabrak bibir helm). 2 snap arm di sisi kiri/kanan nyangkut ke jendela di base. Lidah rim 2 mm nahan geser ke samping.
- Arm sengaja gak di tengah (ARM_Y = 8 mm). Pack yang diputer 180° gak bisa masuk, jadi pogo VBAT/GND gak mungkin kebalik.
- Lepas: congkel ujung kedua arm ke luar (ada celah 1.5 mm di bawah ujungnya), angkat pack. Kalau ternyata ribet pakai sarung tangan, opsi berikutnya: slide-in rail kayak CAD v5.
- Pogo di pod, kena pad flat di jendela kontak Pack Floor, preload 0.6 mm.

## Versi produk (buat proposal)
| Bagian | Demo | Produk |
|---|---|---|
| MCU | Super Mini (modul) | ESP32-C3-MINI-1 di PCB custom |
| Impact | MPU6050 ±16 g | ADXL375 (±200 g) buat benturan + IMU 6-axis buat fall |
| Haptic | ERM + AO3400 | DRV2605L + LRA (pola lebih tegas, hemat) |
| Power | D1 + LDO onboard | Ideal-diode / power-mux, LDO 3V3 low-Iq, fuel gauge (MAX17048) |
| Proteksi | — | TVS di kontak pogo, ESD di tombol & kabel |
| Konektor | Pogo + pad lem | Pogo sealed + gasket, IP54 |

## Belum diputuskan / perlu dicek
- [ ] ESP32 dan IMU yang udah ada itu model apa? (pin map ini asumsi C3 Super Mini + GY-521)
- [ ] Ukuran sel LiPo asli (CAD v0.2 asumsi 503035; CAD v5 asumsi 502540)
- [ ] Posisi motor + VCNL4040: requirement 30 Nov bilang headband tengkuk, spec sheet + CAD v5 bilang forehead clip. Buat IR, dahi lebih aman (rambut di tengkuk bisa bikin proximity gak stabil).
- [ ] Panjang pogo pin yang dibeli → update `POGO_LEN` di script
- [ ] Tes I2C 400 kHz lewat kabel; turunin ke 100 kHz kalau ada NACK
