# K3 Smart Helmet — Product Spec Sheet

Nov 29, 2026 · @tam

## Ringkasan produk

**HelpMet** adalah helm proyek pintar yang **bergetar dalam waktu kurang dari 1 detik** begitu CCTV ber-AI melihat pekerja masuk zona bahaya. Getarannya cuma dikirim ke helm pekerja yang bersangkutan, yang dikenali lewat marker ArUco di helmnya. Helmnya sendiri tidak memutuskan apa-apa: otaknya ada di CCTV + AI, helm cuma jadi "kurir alert" ke orang yang tepat.

|  |  |
| --- | --- |
| Kompetisi | Hackvidia, Arkavidia 11.0 (HMIF ITB) |
| Subtema | AI for Health & Wellbeing: melindungi pekerja, bukan mengawasi |
| User utama | Pekerja konstruksi/gudang (pakai helm), petugas K3/mandor (dashboard) |
| Identifikasi pekerja | ArUco marker di helm + tracking antar-frame, tanpa wajah |

**Tiga fitur inti (wajib jalan saat demo):**

| # | Fitur | Hardware | Output |
| --- | --- | --- | --- |
| 1 | Getar saat masuk zona bahaya | Coin vibration motor di headband dahi | Satu pola getar, < 1 detik setelah CV mendeteksi |
| 2 | Deteksi benturan/jatuh | MPU6050 | Event `fall`, lalu SOS otomatis kalau tidak dibatalkan |
| 3 | Deteksi helm dipakai atau tidak | VCNL4040 IR proximity di dahi + cek IMU | Event `helmet_on` / `helmet_off` |

Fitur 3 penting untuk fitur 1: helm yang tidak dipakai tidak bisa menyampaikan getaran, jadi dashboard harus tahu pekerja mana yang sedang tidak bisa di-alert.

## Arsitektur sistem

&#91;embedded content: arsitektur sistem HelpMet · 6 komponen\]

CCTV mendeteksi pekerja di zona bahaya, CV server mengenali nomor helmnya, lalu broker lokal mengirim alert cuma ke helm itu. Helm mengirim balik ACK, benturan, status dipakai, dan baterai ke dashboard. Broker ada di site, jadi alert tetap jalan walaupun internet mati.

## Spek elektronik helm

Semua elektronik ada di pod belakang, kecuali motor getar dan VCNL4040 yang ada di forehead clip. Sensor pakai satu bus I2C.

| Bagian | Spesifikasi |
| --- | --- |
| MCU | ESP32-C3 SuperMini: WiFi 2.4 GHz + BLE, LDO 3.3 V onboard |
| Sensor benturan | MPU6050 (GY-521), I2C 0x68, accel-only 100 Hz, interrupt ke GPIO1 |
| Sensor helm dipakai | VCNL4040 IR proximity, I2C 0x60, dibaca tiap 1 detik, interrupt opsional ke GPIO20 |
| Aktuator | Coin vibration motor 10 mm 3 V, lewat AO3400 MOSFET (PWM GPIO10) + diode flyback 1N4148 |
| Input | 1 tombol tactile 12 mm di belakang pod: tekan singkat = ACK, tahan 3 detik = SOS |
| Indikator | 1 LED status (GPIO4): terhubung, alert, baterai lemah |
| Baterai | Pack LiPo 1S **±500 mAh** + PCM, bisa dilepas, kontak 3 pogo pin, keyed (tidak bisa terpasang terbalik), nomor pack di housing |
| Monitor baterai | Divider 100k/100k ke ADC GPIO3; < 3.5 V = `battery_low`, < 2.5 V = pack dilepas |
| Power lain | Elco 470 µF di VSYS buat lonjakan arus TX WiFi, slide switch on/off |
| Charging | **Tidak di helm.** Pack di-charge di dock 4-bay di pos (4× TP4056) |
| Konektivitas | WiFi + MQTT ke broker Mosquitto lokal di site, jalan tanpa internet |
| Ganti baterai | Pack dicabut, lalu helm mati dan reboot beberapa detik setelah pack baru masuk (supercap sengaja dihapus supaya pod kecil) |

**Pin mapping ESP32-C3:**

| GPIO | Ke | Catatan |
| --- | --- | --- |
| 6 / 7 | SDA / SCL (MPU6050, VCNL4040) | I2C 400 kHz, pull-up 4.7k kalau modul belum punya |
| 1 | MPU6050 INT | Free-fall/motion interrupt, juga wake dari light sleep |
| 20 | VCNL4040 INT | Opsional |
| 10 | Gate AO3400 → motor | Gate 100 Ω, pull-down 100k |
| 5 | Tombol ACK/SOS | Pull-up internal, aktif LOW, debounce 30 ms |
| 4 | LED status | Resistor 330 Ω |
| 3 | Pack sense | ADC1, divider 1:2 |
| 8 | LED onboard | Strapping pin, cuma buat LED bawaan |

GPIO2, 8, dan 9 adalah strapping pin, jadi tidak dipakai untuk perangkat eksternal. GPIO0 sekarang kosong karena supercap dihapus.

## Spek mekanik (CAD v5)

Pod + pack berukuran **61 × 33,8 × 21 mm** dan nonjol sekitar **22,5 mm** dari cangkang. Totalnya diperkirakan ±55–65 g, jauh di bawah batas 120 g.

| Bagian | Ukuran (mm) | Material | Catatan |
| --- | --- | --- | --- |
| Pod (base + lid) | 61 × 33,8 × 13 (tanpa pack) | PETG | Lid juga jadi rail pack, blok pogo pin, area tombol + LED, nomor helm timbul |
| Pack baterai | 45,6 × 27,6 × 7,2 | PETG | Lapisan paling luar pod. Geser masuk dari kiri, dikunci snap arm, nomor pack di cover |
| Saddle | Footprint pod, tebal tengah 1,5 | PETG | Bawahnya ngikutin lengkung cangkang. Ditempel permanen ke pod (2 pin) dan ke helm (VHB) |
| Forehead clip | 38 × 27,5 × 8 | TPU 95A | Motor getar + VCNL4040 dengan jendela IR, dijepit ke sweatband dahi |
| Cap tombol | ø 10 | PETG | Ditahan flange di bawah lid, dilindungi ring biar tidak kepencet sendiri |
| Gasket | Ring 0,8 | TPU | Antara base dan lid |

**Pemasangan:**

- **Pod ada di belakang luar helm, ±18° di atas rim.** Pod dipasang cukup rendah supaya marker belakang dan marker atas tetap muat
- **Cangkang helm tidak dibor.** Saddle ditempel pakai tape VHB
- **Kabel 6 jalur dari pod ke forehead clip**: 2 buat motor, 4 buat I2C + power VCNL4040. Kabelnya lewat bawah brim lalu ngikutin strap suspensi
- **Pack dicabut ke samping kiri**, karena kalau dicabut ke bawah, pack nabrak brim. Jalur tariknya sudah dicek di CAD, tidak kena cangkang

**Marker ArUco:** dictionary `DICT_4X4_50`, ID = nomor helm, ukuran ≥ 8 × 8 cm termasuk border putih, stiker vinyl matte. Posisinya di atas (utama buat CCTV dari tinggi), kiri, kanan, depan, dan belakang di atas pod.

**Print:** PETG 0,2 mm, 4 perimeter, infill 30% gyroid. TPU 95A buat clip dan gasket. Pod base dicetak dengan bukaan menghadap ke atas.

## Spek software

**AI / computer vision (CV server)**

| Komponen | Spesifikasi |
| --- | --- |
| Deteksi orang | YOLOv8 (model pretrained, tidak dilatih dari awal) |
| Zona bahaya | Poligon yang digambar petugas K3 di atas tampilan CCTV, bisa diaktif/nonaktifkan sesuai jadwal kerja. Contohnya di bawah crane/lifting, di bawah perancah, atau di tepi lantai terbuka |
| Cek masuk zona | Point-in-polygon pada posisi pekerja |
| Identifikasi | Decode ArUco (OpenCV, `DICT_4X4_50`) + tracking antar-frame supaya ID tetap nempel waktu marker sempat ketutup |
| Aturan alert | Helm getar selama pekerja masih di zona, berhenti setelah keluar. Satu pola getar untuk semua alert |
| Fallback | Marker tidak kebaca: pakai ID terakhir dari tracking. Kalau tidak ada juga, alarm area / notifikasi ke petugas K3 |
| Tanpa helm | Ada orang di zona tapi tidak ada marker di kepalanya: alert ke petugas K3 |

**Firmware helm (ESP32-C3)**

- State utama IDLE: kirim telemetry tiap 5 detik. State lain: ALERT (getar, tunggu ACK, ulang maksimal 3×, lalu kirim `no_ack`), FALL CHECK, SOS PENDING (10 detik buat batal), SOS SENT, OFFLINE (simpan event di buffer, reconnect)
- Fall detection 3 tahap: free-fall, lalu impact > 3 g, lalu diam 2 detik
- Wear detection: tidak ada kepala > 10 detik = `helmet_off`. Proximity membaca ada kepala tapi IMU diam total > 5 menit juga dianggap `helmet_off` (helm kemungkinan ditaruh)
- WiFi modem-sleep (DTIM 1) wajib supaya baterai tahan 1 shift

**Komunikasi (MQTT, broker lokal)** dengan client ID `helm-{id}`, di mana `{id}` = nomor ArUco.

| Topic | Arah | QoS | Isi |
| --- | --- | --- | --- |
| `helm/{id}/alert` | Server → helm | 1 | `aid`, zona, timestamp |
| `helm/{id}/event` | Helm → server | 1 | `ack` (dengan `aid`), `fall`, `sos`, `battery_low`, `battery_swap`, `helmet_on`, `helmet_off`, `no_ack` |
| `helm/{id}/telemetry` | Helm → server | 0 | Tegangan baterai, RSSI, tiap 5 detik |
| `helm/{id}/status` | Helm/broker → server | 1, retain | `online`, atau `offline` lewat LWT |

Alert dengan `aid` yang sama tidak menggetarkan ulang (dedup). Keepalive 10 detik.

**Dashboard petugas K3** (backend Node/Laravel subscriber, frontend React via WebSocket):

- Live view CCTV + peta zona aktif, siapa saja yang sedang ada di zona
- Feed alert: nomor helm, zona, jam, time-to-ACK
- Status tiap helm: online/offline, baterai, dipakai/tidak, nomor pack
- Log event (bukan rekaman video terus-menerus) buat laporan K3 dan toolbox meeting
- Pairing nomor helm ke pekerja di awal shift

Helm tidak merekam audio, video, atau lokasi presisi.

## Target performa

Semua angka di bawah masih estimasi dari datasheet atau target desain, dan harus diukur di prototype.

| Parameter | Target / estimasi | Cara ukur |
| --- | --- | --- |
| Latency CCTV → helm getar | ±135–450 ms, target p95 < 1 detik | 50 alert, log timestamp publish → motor ON |
| Konsumsi daya rata-rata | ±37 mA (WiFi modem-sleep) | USB meter / multimeter |
| Daya tahan per pack | ±10,8 jam (500 mAh × 80% ÷ 37 mA) | Jalan 8 jam, catat tegangan tiap jam |
| Helm mati terdeteksi `offline` | < 15 detik (keepalive 10 detik + LWT) | Cabut pack, lihat dashboard |
| Ganti pack | Helm reboot dan online lagi dalam beberapa detik | Ukur waktu dari pack baru masuk sampai `online` |
| Fall detection | 0 miss dari 20 jatuh (1,5 m ke matras), ≤ 2 false positive dari 50 gerakan normal | Tes jatuh + jongkok/angguk/jalan |
| Wear detection | 0 salah status setelah debounce | 5 orang beda rambut/warna kulit pakai-lepas 10×, helm ditaruh di meja dan mepet tembok |
| Getaran terasa | 5/5 orang sadar dalam < 2 detik | Tes sambil ada noise dan aktivitas |
| ArUco terbaca | Dari tinggi 3–5 m, sudut 45° | Dengan resolusi CCTV/webcam yang dipakai saat demo |
| Berat tambahan di helm | ≤ 120 g (estimasi CAD ±55–65 g) | Timbangan |

## BOM & biaya

Perkiraan biaya **±Rp236 ribu per helm**, belum termasuk helmnya. Harga approximate dari marketplace lokal. Supercap dan LM66100 sudah dihapus dari daftar.

| Part | Fungsi | Est. harga (Rp) |
| --- | --- | --- |
| ESP32-C3 SuperMini | MCU + WiFi | 35.000 |
| MPU6050 (GY-521) | Deteksi benturan | 25.000 |
| VCNL4040 | Deteksi helm dipakai | 45.000 |
| Coin vibration motor 10 mm | Alert getar | 5.000 |
| AO3400 + 1N4148 | Driver motor | 3.000 |
| Tactile button 12 mm | ACK / SOS | 5.000 |
| LED + resistor | Status | 3.000 |
| Pack LiPo 1S ±500 mAh + PCM | Baterai swappable | 60.000 (pakai harga pack 1000 mAh; kemungkinan lebih murah) |
| Elco 470 µF | Bulk cap TX WiFi | 2.000 |
| Divider 100k/100k | Baca tegangan pack | 1.000 |
| Slide switch | On/off | 2.000 |
| Kabel 6 core + konektor + 3 pogo pin | Pod ↔ forehead clip, kontak pack | ±10.000 (estimasi) |
| Stiker ArUco vinyl matte | Identitas helm | 10.000 |
| Part 3D print (PETG + TPU) | Pod, pack, saddle, clip | 30.000 |
| **Total per helm** |  | **±236.000** |

**Infrastruktur per site (di luar helm):**

- Pack cadangan: ±Rp60 ribu per pack
- Dock charger 4-bay (4× TP4056 + housing): ±Rp80 ribu per pos
- Broker MQTT + CV server: laptop/mini PC lokal
- CCTV: pakai yang sudah ada di site (demo pakai webcam)
- 1 access point WiFi (demo). Untuk site besar: WiFi mesh / ESP-NOW relay

## Scope MVP demo vs roadmap

MVP difokuskan supaya 3 fitur inti dan alur CCTV → helm yang tepat jalan mulus di depan juri. Demo pakai **2 helm**: dua orang jalan, tapi cuma helm yang masuk zona yang getar.

| Area | MVP demo (Hacking Day) | Roadmap produksi |
| --- | --- | --- |
| Baterai | Pack dicolok pakai konektor JST | Pack slide-in dengan rail + pogo pin + snap latch (sudah ada di CAD v5); dock 4-bay |
| Enclosure | Pod v5 + forehead clip, ditempel VHB | Gasket + sealing setara IP54, PETG → ASA atau injection molding |
| Elektronik | Modul + perfboard | PCB custom (target pod ±45 × 30 × 16 mm) |
| Marker | Atas + kiri + kanan | 5 sisi, ukuran disesuaikan jarak CCTV, atau digabung dengan IMU matching |
| CV | YOLO + ArUco + zona poligon, 1 webcam | Multi-CCTV, kalibrasi per kamera |
| Konektivitas | 1 access point + Mosquitto di laptop | WiFi mesh / ESP-NOW relay, atau private LTE buat site besar (LoRaWAN Class A tidak cocok karena downlink-nya telat) |
| Dashboard | Live view, feed alert, status helm, time-to-ACK | Heatmap near-miss, laporan K3 mingguan, pairing helm otomatis |

**Open questions:**

- [ ] Boleh nggak bawa helm/pod yang sudah dirakit ke Hacking Day? Guidebook melarang membawa progres produk fungsional yang dibuat sebelum sesi, jadi perlu ditanyakan ke panitia di Technical Meeting
- [ ] Ukuran asli sel ±500 mAh, breakout VCNL4040, pogo pin, dan tinggi aktuator tombol, buat finalisasi CAD
- [ ] Model helm yang dipakai buat demo, supaya saddle bisa di-fit ke cangkang yang asli
- [ ] Threshold VCNL4040 dan fall detection, divalidasi di prototype
