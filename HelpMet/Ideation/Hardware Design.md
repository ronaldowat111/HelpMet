# Hardware Design — Helm HelpMet

> Status: draft, disinkronin ke [[PRD Produk]] v3 + [[PRD Proposal]] v3 (2 Des 2026, dicek 3 Des di [[Audit 03 - Sinkronisasi PRD]]). Tam bakal elaborate.

## Yang sudah locked
- Fitur inti: **getar** (satu pola), **deteksi benturan**, **deteksi helm sedang dipakai atau tidak**.
- Power: baterai **hot-swappable ~500 mAh**. Supercap di-drop (ganti pack bisa bikin helm reboot).
- Form factor: pod sekecil mungkin, pack jadi lapisan luar pod, tombol ditekan dari belakang. Mekanik ngikutin **CAD v5** (pack geser masuk dari kiri).
- Identitas helm: **ArUco marker** (nomor helm) yang dibaca CCTV. Marker atas kotak hitam ≥ 10 cm.
- **Tombol (1 Des):** tekan 1× = "saya OK" / ACK · tahan 3 detik = SOS. **Gak ada power off di tombol**, mati = cabut pack. Gak ada slide switch.
- **Output cuma getar:** gak ada LED status.
- **Motor getar + VCNL4040 di forehead clip (dahi)**, bukan tengkuk.
- **Model alert:** heartbeat 200 ms + `aid` di `helm/{id}/alert`, **QoS 0 + clean session**. Helm yang jalanin pola getar: **3 detik pas heartbeat pertama, lalu 1 detik tiap 10 detik** selama heartbeat masih datang. Anggap udah keluar zona kalau **> 3 detik** gak ada pesan (Audit 02 M1, N8). ACK cuma dicatat.
- **Commissioning pas helm masuk site / habis servis:** helm subscribe `helm/{id}/cmd`, `test_buzz` → getar sekali, tombol ditekan → `ack` dengan `cid`. **Harian: self-test** pas boot pertama hari itu (getar sekali → tombol), tanpa kamera (Audit 02 M5).
- **Yang disewain = helm lengkap milik HelpMet** (helm SNI + pod + marker, dirakit di pabrik). Pod ditempel ke helm milik sendiri, bukan helm customer (Audit 02 C3).
- **Demo:** 1 helm elektronik + 1 helm biasa bermarker.

## Requirements (sesi 30 Nov 2026)
- **Target:** prototype dev-board buat demo final; proposal deskripsikan spec "produk beneran".
- **Lingkungan:** proyek konstruksi (outdoor, hujan, debu, panas, banyak beton/besi).
- **Skala demo:** 1 helm elektronik (+ 1 helm biasa bermarker buat adegan "cuma yang benar yang getar").
- **Budget:** < Rp150rb per helm buat parts demo yang dibeli. Angka proposal (versi produk) **±Rp240rb**, lihat [[K3 Smart Helmet — Product Spec Sheet]].
- **Komunikasi:** WiFi langsung ke server (ESP32 → broker di laptop).
- **Latency alert:** < 500 ms end-to-end (CCTV deteksi → helm getar).
- **Uplink:** impact event, worn/not worn, battery level, ACK alert.
- **Offline:** ~~belum dipikirin buat demo~~ → state `OFFLINE`: event disimpan di buffer, reconnect, lalu dikirim ulang (QoS 1). Alert gak di-buffer (QoS 0, clean session). Lihat [[PRD Produk]] §6.1.
- **Impact:** deteksi benda jatuh kena helm + pekerja jatuh.
- **Worn:** IR proximity sensor ngadep kepala.
- **Habis impact:** petugas K3 dapat notif; pekerja bisa tekan tombol belakang buat "I'm OK".
- **Tombol belakang:** I'm OK / ACK (tekan 1×) + SOS (tahan 3 detik). ~~Power on/off~~ di-drop 1 Des (Audit M1: pekerja panik nahan tombol malah bikin helm mati).
- **Runtime:** 1 shift (8–10 jam) per pack 500 mAh.
- **Hot-swap:** reboot pas ganti pack boleh, asal fast boot (reconnect cepat, state di-restore).
- **Charging:** gak di helm. Pack di-charge di dock 4-bay di pos K3 (lihat Spec Sheet).
- **Posisi pod:** belakang shell helm.
- **Getar:** ~~nyala terus selama pekerja masih di zona bahaya~~ → 3 detik pas masuk, 1 detik tiap 10 detik selama masih di zona (2 Des, Audit 02 M1: pekerja yang kerjanya di zona gak digetarin seharian).
- **Indikator:** gak ada LED, output cuma getar.
- **ArUco:** atas (kotak hitam ≥ 10 cm) + samping (ID sama).
- **Parts:** udah punya ESP32, IMU, motor getar, LiPo + charger; sisanya beli.

## Draft arsitektur (usulan, belum locked)

### Komponen
Yang perlu dibeli buat demo ±Rp95–130rb (sebagian part udah punya, rincian di [[Electrical Design]]). Versi produk ±Rp240rb.

| Bagian | Demo | Spec proposal (produk) |
|---|---|---|
| MCU | ESP32-C3 Super Mini (kecil, WiFi) | sama / modul C3 di custom PCB |
| Impact + fall | IMU yang udah ada (MPU6050 / LSM6DS3), ±16g, sampling ≥ 1 kHz + DLPF ±260 Hz, baca dari FIFO (Audit 01 M4) | high-g accel ±200g (ADXL375 / H3LIS331) + IMU |
| Worn | IR proximity (VCNL4040 I2C, atau TCRT5000 lebih murah) | sama |
| Getar | coin motor ERM + MOSFET AO3400 + flyback diode | haptic driver (DRV2605) |
| Power | LiPo 1S 500 mAh + protection di pack, LM66100 ideal diode, LDO 3.3V | sama + konektor pogo pin sealed |
| Tombol | 1 tactile switch, bisa wake dari deep sleep | sama, sealed |

### Komunikasi (MQTT)
Broker Mosquitto jalan di laptop yang sama dengan CV. Kontrak lengkap di [[AI Design]] §5.8, client ID `helm-{id}`.
- `helm/{id}/alert` (CV → helm, **QoS 0**, clean session): heartbeat tiap ~200 ms selama pekerja masih di zona. Helm reset pola getar kalau > 3 detik gak ada pesan, jadi gak bakal getar terus kalau pesan "stop" hilang, dan beberapa heartbeat hilang di WiFi ramai gak bikin helm ngira udah aman. QoS 0 supaya gak ada heartbeat basi yang numpuk pas reconnect (Audit C6).
- `helm/{id}/cmd` (backend → helm, QoS 1): `test_buzz` + `cid` buat commissioning.
- `helm/{id}/event` (helm → server, QoS 1): `impact` (peak g, benda kena helm), `fall` (pekerja jatuh), `ok` (batal countdown), `ack` (dengan `aid` atau `cid`), `sos`, `helmet_on` / `helmet_off`, `battery_low`, `boot`. Daftar lengkap + mana yang dieskalasi di [[PRD Produk]] §9.
- `helm/{id}/telemetry` (QoS 0, tiap 5 detik): baterai, RSSI.
- `helm/{id}/status` (retained): `online`, Last Will `offline`.

### Deteksi impact
- **Benda jatuh:** lonjakan |a| > threshold (titik awal 3–10 g, divalidasi di breadboard) → event `impact`. Di ±16g sensor bisa mentok, buat demo tetap kebaca "pukulan keras".
- **Pekerja jatuh:** free-fall (|a| < 0.4g selama >250 ms) → impact → diam / orientasi berubah (2–5 detik, divalidasi) → event `fall` → countdown SOS 10 detik.
- **Helm jatuh vs orang jatuh:** kalau habis "jatuh" IR langsung baca not worn, kemungkinan helmnya yang jatuh. Dashboard tandai beda biar gak false alarm.

### Hot-swap (fast boot)
Static IP, simpan BSSID + channel di NVS. MQTT **clean session** (bukan persistent, Audit C6), subscribe ulang tiap connect. Target reconnect < 1 detik. Tiap boot kirim event `boot` biar dashboard tahu ada ganti pack.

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
- **Motor jangan di pod.** Getaran dari shell teredam suspensi, apalagi di proyek yang bising/banyak getaran mesin. Taruh di **forehead clip (sweatband dahi)**, kabel dari pod. IR sensor juga di clip itu (dahi lebih stabil buat IR, gak kehalang rambut). Keputusan 1 Des, ngikutin CAD v5.
- **Jangan bolongin shell.** Helm SNI gak boleh dibor. Kabel lewat bawah bibir helm, pod ditempel VHB / strap clip. Bisa jadi poin di proposal. Karena helmnya milik HelpMet, tempel permanen di pabrik gak masalah.
- **Marker di kubah:** puncak helm melengkung (kadang ada rusuk), stiker 10 cm bisa kerut. Ukuran/bentuk final dari tes di helm asli. Opsi: pelat datar kecil di atas helm (Audit 02 C2).
- **Rules:** pod yang disolder sebelum final = prototype buat proposal, gak boleh dibawa ke final sebagai barang jadi.

## Keputusan
- [x] Mapping tombol: tekan 1× = I'm OK / ACK, tahan 3 detik = SOS. Power off = cabut pack (1 Des)
- [x] Mikrokontroler: ESP32-C3 Super Mini
- [x] Sensor benturan: MPU6050 (demo), ADXL375 (produk)
- [x] Sensor deteksi dipakai: VCNL4040 di dahi
- [x] Motor getar + driver: coin ERM + AO3400, di dahi
- [x] Komunikasi ke server: WiFi + MQTT lokal
- [x] Mekanik pod: CAD v5 (slide dari kiri)
- [x] Mekanisme hot-swap tanpa reboot: gak dikejar, reboot + fast boot

## Belum diputuskan
- [ ] Feedback setelah tekan "I'm OK": getar pendek konfirmasi (berarti ada pola kedua) atau gak ada feedback? Catatan: pola getar alert tetap satu (PRD), ini cuma konfirmasi tombol
- [ ] Fall detection: ikut Audit M4 (hitung di firmware dari FIFO, ≥ 1 kHz, DLPF ±260 Hz). Threshold impact (3 g vs 8–10 g) dan diam setelah jatuh (2 vs 5 detik) divalidasi di breadboard
- [x] Skema wiring & desain pod → [[Electrical Design]] rev 0.2 udah ngikutin CAD v5 (SVG/PNG schematic masih rev 0.1, Audit 02 N6)
- [ ] Self-test harian "boot pertama hari itu": helm gak punya jam, pemicunya masuk keputusan terbuka [[PRD Produk]] §15

## Catatan
- 30 Nov: draft skematik + pin map + BOM ada di [[Electrical Design]] (pin map ngikutin spec sheet, minus LED & slide switch).
- 1 Des: sinkronisasi ke [[PRD Proposal]] v2. Topic `helmet/01/*` → `helm/{id}/*`, tombol, posisi motor, QoS 0, commissioning.
