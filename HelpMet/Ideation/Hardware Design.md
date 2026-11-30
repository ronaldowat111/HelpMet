# Hardware Design — Helm HelpMet

> Status: draft. Tam bakal elaborate.

## Yang sudah locked
- Fitur inti: **getar** (satu pola), **deteksi benturan**, **deteksi helm sedang dipakai atau tidak**.
- Power: baterai **hot-swappable ~500 mAh**. Supercap di-drop (ganti pack bisa bikin helm reboot).
- Form factor: pod sekecil mungkin, pack jadi lapisan luar pod, tombol ditekan dari belakang.
- Identitas helm: **ArUco marker** (nomor helm) yang dibaca CCTV.

## Requirements (sesi 30 Nov 2026)
- **Target:** prototype dev-board buat demo final; proposal deskripsikan spec "produk beneran".
- **Lingkungan:** proyek konstruksi (outdoor, hujan, debu, panas, banyak beton/besi).
- **Skala demo:** 1 helm.
- **Budget:** < Rp150rb per helm (parts aja, belum termasuk helm).
- **Komunikasi:** WiFi langsung ke server (ESP32 → broker di laptop).
- **Latency alert:** < 500 ms end-to-end (CCTV deteksi → helm getar).
- **Uplink:** impact event, worn/not worn, battery level, ACK alert.
- **Offline:** belum dipikirin buat demo.
- **Impact:** deteksi benda jatuh kena helm + pekerja jatuh.
- **Worn:** IR proximity sensor ngadep kepala.
- **Habis impact:** petugas K3 dapat notif; pekerja bisa tekan tombol belakang buat "I'm OK".
- **Tombol belakang:** power on/off + I'm OK / SOS.
- **Runtime:** 1 shift (8–10 jam) per pack 500 mAh.
- **Hot-swap:** reboot pas ganti pack boleh, asal fast boot (reconnect cepat, state di-restore).
- **Charging:** belum dipikirin, fokus hot-swap dulu.
- **Posisi pod:** belakang shell helm.
- **Getar:** nyala terus selama pekerja masih di zona bahaya.
- **Indikator:** gak ada LED, output cuma getar.
- **ArUco:** atas + samping (ID sama).
- **Parts:** udah punya ESP32, IMU, motor getar, LiPo + charger; sisanya beli.

## Draft arsitektur (usulan, belum locked)

### Komponen
Estimasi demo ±Rp120–140rb (harga perkiraan).

| Bagian | Demo | Spec proposal (produk) |
|---|---|---|
| MCU | ESP32-C3 Super Mini (kecil, WiFi) | sama / modul C3 di custom PCB |
| Impact + fall | IMU yang udah ada (MPU6050 / LSM6DS3), ±16g, sampling ≥400 Hz | high-g accel ±200g (ADXL375 / H3LIS331) + IMU |
| Worn | IR proximity (VCNL4040 I2C, atau TCRT5000 lebih murah) | sama |
| Getar | coin motor ERM + MOSFET AO3400 + flyback diode | haptic driver (DRV2605) |
| Power | LiPo 1S 500 mAh + protection di pack, LDO 3.3V | sama + konektor pogo pin sealed |
| Tombol | 1 tactile switch, bisa wake dari deep sleep | sama, sealed |

### Komunikasi (MQTT)
Broker Mosquitto jalan di laptop yang sama dengan CV.
- `helmet/01/alert` (server → helm): server kirim `in_zone` tiap ~200 ms selama pekerja masih di zona. Helm stop getar sendiri kalau >1 detik gak ada pesan, jadi gak bakal getar terus kalau pesan "stop" hilang.
- `helmet/01/event` (helm → server, QoS 1): `impact` (peak g, jenis hit/fall), `worn`, `ack`, `ok`, `sos`, `boot`.
- `helmet/01/status` (retained, tiap 30 detik): baterai, RSSI. Last Will buat tandain helm offline.

### Deteksi impact
- **Benda jatuh:** lonjakan |a| > threshold (~8–10g). Di ±16g sensor bisa mentok, buat demo tetap kebaca "pukulan keras".
- **Pekerja jatuh:** free-fall (|a| < 0.4g selama >250 ms) → impact → diam / orientasi berubah ~5 detik.
- **Helm jatuh vs orang jatuh:** kalau habis "jatuh" IR langsung baca not worn, kemungkinan helmnya yang jatuh. Dashboard tandai beda biar gak false alarm.

### Hot-swap (fast boot)
Static IP, simpan BSSID + channel di NVS, MQTT persistent session. Target reconnect <1 detik. Tiap boot kirim event `boot` biar dashboard tahu ada ganti pack.

### Latency budget (< 500 ms)
| Tahap | Estimasi |
|---|---|
| Inferensi CV | 100–250 ms |
| LAN / MQTT | 20–50 ms |
| WiFi power-save wake | 0–100 ms |
| Motor ERM mulai terasa | ~40 ms |

Syarat: broker & CV lokal (bukan cloud), bawa router/hotspot sendiri ke ITB.

Trade-off power-save:
- **Off:** paling responsif, tapi ~80–100 mA → pack ±5 jam.
- **On (DTIM 1):** ~25–35 mA → cukup 1 shift.
- Usulan: demo pakai off, angka proposal pakai on.

### Catatan fisik
- **Motor jangan di pod.** Getaran dari shell teredam suspensi, apalagi di proyek yang bising/banyak getaran mesin. Taruh di headband bagian tengkuk, kabel dari pod. IR sensor juga di headband.
- **Jangan bolongin shell.** Helm SNI gak boleh dibor. Kabel lewat bawah bibir helm, pod ditempel VHB / strap clip. Bisa jadi poin di proposal.
- **Rules:** pod yang disolder sebelum final = prototype buat proposal, gak boleh dibawa ke final sebagai barang jadi.

## Belum diputuskan
- [ ] Mapping tombol. Usulan: tahan 3 detik = power on/off, tekan 1x = I'm OK, tekan 3x cepat = SOS.
- [ ] Feedback setelah tekan "I'm OK": getar pendek konfirmasi (berarti ada pola kedua) atau gak ada feedback?
- [ ] IMU persisnya yang mana (MPU6050 / lainnya)? Nentuin fall detection pakai interrupt sensor atau hitung di firmware.
- [ ] Mikrokontroler
- [ ] Sensor benturan (IMU / accelerometer?)
- [ ] Sensor deteksi dipakai
- [ ] Motor getar + driver
- [ ] Komunikasi ke server (WiFi / BLE / LoRa?)
- [ ] Skema wiring & desain pod → draft di [[Electrical Design]] + CAD `hardware/fusion/HelpMetPod` v0.2
- [ ] Mekanisme hot-swap tanpa reboot

## Catatan
- 30 Nov: draft skematik + pin map + BOM ada di [[Electrical Design]] (pin map ngikutin spec sheet, minus LED & slide switch).
