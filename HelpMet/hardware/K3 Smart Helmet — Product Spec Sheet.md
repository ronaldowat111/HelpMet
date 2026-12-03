# K3 Smart Helmet — Product Spec Sheet

Nov 29, 2026 · @tam · disinkronin ke [[PRD Produk]] v3 + [[PRD Proposal]] v3 (2 Des 2026, dicek 3 Des di [[Audit 03 - Sinkronisasi PRD]])

## Ringkasan produk

**HelpMet** adalah helm proyek pintar yang **bergetar dalam waktu kurang dari 1 detik** begitu CCTV ber-AI melihat pekerja masuk zona bahaya: zona yang digambar petugas K3, area yang dibatasi cone, atau radius di sekitar alat berat / kendaraan. Getarannya cuma dikirim ke helm pekerja yang bersangkutan, yang dikenali lewat marker ArUco di helmnya. Helmnya sendiri tidak memutuskan apa-apa: otaknya ada di CCTV + AI, helm cuma jadi "kurir alert" ke orang yang tepat.

|  |  |
| --- | --- |
| Kompetisi | Hackvidia, Arkavidia 11.0 (HMIF ITB) |
| Subtema | AI for Health & Wellbeing: melindungi pekerja, bukan mengawasi |
| User utama | Pekerja konstruksi (pakai helm), petugas K3/mandor (dashboard). Gudang = ekspansi roadmap |
| Identifikasi pekerja | ArUco marker di helm + tracking antar-frame, tanpa wajah |

**Tiga fitur inti (wajib jalan saat demo):**

| # | Fitur | Hardware | Output |
| --- | --- | --- | --- |
| 1 | Getar saat masuk zona bahaya | Coin vibration motor di forehead clip (dahi) | Satu pola getar, < 1 detik setelah CV mendeteksi |
| 2 | Deteksi benturan/jatuh | MPU6050 | Event `impact` (langsung eskalasi) atau `fall` (countdown 10 detik, lalu SOS otomatis kalau tidak dibatalkan) |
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
| Sensor benturan | MPU6050 (GY-521), I2C 0x68, accel-only **≥ 1 kHz + DLPF ±260 Hz**, dibaca dari FIFO (free-fall dihitung di firmware, bukan interrupt FF, Audit 01 M4). INT ke GPIO1 (FIFO watermark / motion, wake) |
| Sensor helm dipakai | VCNL4040 IR proximity, I2C 0x60, dibaca tiap 1 detik, interrupt opsional ke GPIO20 |
| Aktuator | Coin vibration motor 10 mm 3 V, lewat AO3400 MOSFET (PWM GPIO10) + diode flyback 1N4148 |
| Input | 1 tombol tactile 12 mm di belakang pod: tekan singkat = ACK / "saya OK", tahan 3 detik = SOS. **Tombol gak bisa matiin helm** |
| Indikator | **Tidak ada LED.** Output cuma getar (1 Des) |
| Baterai | Pack LiPo 1S **±500 mAh** + PCM, bisa dilepas, kontak 3 pogo pin, keyed (tidak bisa terpasang terbalik), nomor pack di housing |
| Monitor baterai | Divider 100k/100k ke ADC GPIO3; < 3.5 V = `battery_low` (masih ada waktu buat tukar pack), < 3.4 V = cutoff (deep sleep). Pack dilepas = helm mati, kedeteksi lewat LWT `offline` |
| Power lain | **LM66100 ideal diode** (VBAT → 5V, lindungi pack dari USB) + bulk cap 220 µF (470 µF kalau muat di CAD v5) buat lonjakan TX WiFi. **Gak ada saklar**: mati = cabut pack. Detail di [[Electrical Design]] |
| Charging | **Tidak di helm.** Pack di-charge di dock 4-bay di pos (4× TP4056) |
| Konektivitas | WiFi + MQTT ke broker Mosquitto lokal di site, jalan tanpa internet |
| Ganti baterai | Pack dicabut, helm mati, lalu reboot pas pack baru masuk (supercap sengaja dihapus supaya pod kecil). Fast boot (static IP, BSSID + channel di NVS): target online lagi < 1 detik setelah boot |

**Pin mapping ESP32-C3:**

| GPIO | Ke | Catatan |
| --- | --- | --- |
| 6 / 7 | SDA / SCL (MPU6050, VCNL4040) | I2C **100 kHz** + bus recovery di firmware (kabel ke clip bisa lepas, Audit 01 M3), pull-up 4.7k kalau modul belum punya |
| 1 | MPU6050 INT | FIFO watermark / motion interrupt, juga wake dari light sleep |
| 20 | VCNL4040 INT | Opsional |
| 10 | Gate AO3400 → motor | Gate 100 Ω, pull-down 100k |
| 5 | Tombol ACK/SOS | Pull-up internal, aktif LOW, debounce 30 ms |
| 3 | Pack sense | ADC1, divider 1:2 |
| 8 | LED onboard | Strapping pin, cuma buat LED bawaan |

GPIO2, 8, dan 9 adalah strapping pin, jadi tidak dipakai untuk perangkat eksternal. GPIO0 dan GPIO4 kosong (supercap dan LED status dihapus).

## Spek mekanik (CAD v5)

Pod + pack berukuran **61 × 33,8 × 21 mm** dan nonjol sekitar **22,5 mm** dari cangkang. Totalnya diperkirakan ±55–65 g, jauh di bawah batas 120 g.

| Bagian | Ukuran (mm) | Material | Catatan |
| --- | --- | --- | --- |
| Pod (base + lid) | 61 × 33,8 × 13 (tanpa pack) | PETG | Lid juga jadi rail pack, blok pogo pin, area tombol, nomor helm timbul. Lubang LED gak dipakai lagi |
| Pack baterai | 45,6 × 27,6 × 7,2 | PETG | Lapisan paling luar pod. Geser masuk dari kiri, dikunci snap arm, nomor pack di cover |
| Saddle | Footprint pod, tebal tengah 1,5 | PETG | Bawahnya ngikutin lengkung cangkang. Ditempel permanen ke pod (2 pin) dan ke helm (VHB) |
| Forehead clip | 38 × 27,5 × 8 | TPU 95A | Motor getar + VCNL4040 dengan jendela IR, dijepit ke sweatband dahi |
| Cap tombol | ø 10 | PETG | Ditahan flange di bawah lid, dilindungi ring biar tidak kepencet sendiri |
| Gasket | Ring 0,8 | TPU | Antara base dan lid |

**Pemasangan:**

- **Pod ada di belakang luar helm, ±18° di atas rim.** Pod dipasang cukup rendah supaya marker belakang dan marker atas tetap muat
- **Cangkang helm tidak dibor.** Saddle ditempel pakai tape VHB. Helmnya milik HelpMet (helm lengkap disewain), jadi pod + marker dipasang di pabrik
- **Kabel 6 jalur dari pod ke forehead clip**: 2 buat motor, 4 buat I2C + power VCNL4040. Kabelnya lewat bawah brim lalu ngikutin strap suspensi
- **Pack dicabut ke samping kiri**, karena kalau dicabut ke bawah, pack nabrak brim. Jalur tariknya sudah dicek di CAD, tidak kena cangkang

**Marker ArUco:** dictionary `DICT_4X4_50`, ID = nomor helm (0–29), stiker vinyl matte. **Marker atas: kotak hitam ≥ 10 cm** (tanpa border putih). Puncak helm melengkung, jadi ukuran/bentuk final dari tes di helm asli (opsi: pelat datar kecil di atas helm). Skala > 30 helm: `DICT_4X4_250`, ukuran fisik sama. Marker 8 cm yang lama (kotak hitam ±6 cm) cuma andal sampai ±3 m (hitungan di [[AI Design]] §7). Posisinya di atas (utama buat CCTV dari tinggi), kiri, kanan, depan, dan belakang di atas pod.

**Print:** PETG 0,2 mm, 4 perimeter, infill 30% gyroid. TPU 95A buat clip dan gasket. Pod base dicetak dengan bukaan menghadap ke atas.

## Spek software

**AI / computer vision (CV server)**

| Komponen | Spesifikasi |
| --- | --- |
| Deteksi orang + bahaya | Satu model pretrained [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120, AGPL-3.0): `Person`, `Hardhat`, `NO-Hardhat`, `machinery`, `vehicle`, `Safety Cone`. Tidak dilatih dari awal |
| Zona bahaya | (1) Poligon yang digambar petugas K3, bisa diaktif/nonaktifkan (tepi lantai terbuka, bawah perancah, galian). (2) Area dari kumpulan safety cone. (3) Radius di sekitar alat berat. (4) Radius di sekitar kendaraan. Operator di kabin diabaikan |
| Cek masuk zona | Foot point pekerja di dalam zona + hysteresis |
| Identifikasi | Decode ArUco (OpenCV, `DICT_4X4_50`) + tracking antar-frame supaya ID tetap nempel waktu marker sempat ketutup |
| Aturan alert | Getar 3 detik saat masuk zona, lalu 1 detik tiap 10 detik selama masih di zona, berhenti setelah keluar. Satu pola getar untuk semua alert |
| Fallback | Marker tidak kebaca: pakai ID terakhir dari tracking. Kalau tidak ada juga, eskalasi ke petugas K3 (alarm area = roadmap) |
| Tanpa helm | `NO-Hardhat` di zona: eskalasi ke petugas K3 (buat menolong, bukan menegur) |
| Privasi | Gak ada rekaman, gak ada snapshot kejadian. Cuma log event |

Kontrak MQTT/HTTP lengkap ada di [[AI Design]] §5.8.

**Firmware helm (ESP32-C3)**

- State utama IDLE: kirim telemetry tiap 5 detik. State lain: ALERT (heartbeat `helm/{id}/alert` tiap 200 ms: getar 3 detik di heartbeat pertama, lalu 1 detik tiap 10 detik; reset kalau > 3 detik gak ada heartbeat; ACK dari tombol cuma dicatat), COMMISSION (`test_buzz` → getar sekali → tunggu tombol → `ack` dengan `cid`; juga self-test harian pas boot pertama hari itu), FALL CHECK, SOS PENDING (10 detik buat batal pakai tekan 1×), SOS SENT, OFFLINE (simpan event di buffer, reconnect)
- Fall detection 3 tahap: free-fall, lalu impact, lalu diam. Threshold impact dan durasi diam divalidasi di breadboard (lihat Audit M4: hitung di firmware dari FIFO, ≥ 1 kHz)
- Wear detection: tidak ada kepala > 10 detik = `helmet_off`. Proximity membaca ada kepala tapi IMU diam total > 5 menit juga dianggap `helmet_off` (helm kemungkinan ditaruh)
- WiFi modem-sleep (DTIM 1) wajib supaya baterai tahan 1 shift

**Komunikasi (MQTT, broker lokal)** dengan client ID `helm-{id}`, di mana `{id}` = nomor ArUco. Helm connect pakai **clean session**.

| Topic | Arah | QoS | Isi |
| --- | --- | --- | --- |
| `helm/{id}/alert` | CV → helm | **0** | Heartbeat tiap 200 ms selama di zona: `aid`, zona, timestamp, `ttl_ms` (3000) |
| `helm/{id}/cmd` | Backend → helm | 1 | `test_buzz` + `cid` (commissioning) |
| `helm/{id}/event` | Helm → server | 1 | `impact` (peak g), `fall`, `ok`, `ack` (dengan `aid` atau `cid`), `sos`, `helmet_on`, `helmet_off`, `battery_low`, `boot`. Daftar lengkap + eskalasi di [[PRD Produk]] §9 |
| `helm/{id}/telemetry` | Helm → server | 0 | Tegangan baterai, RSSI, tiap 5 detik |
| `helm/{id}/status` | Helm/broker → server | 1, retain | `online`, atau `offline` lewat LWT |

Alert pakai QoS 0 supaya heartbeat yang telat gak numpuk dan bikin helm getar pas reconnect (Audit C6). Keepalive 10 detik.

**Dashboard petugas K3** (backend Express subscriber, frontend React via Socket.IO, detail di [[Web Stack]]):

- Live view kamera zona + semua zona (gambar, cone, alat berat, kendaraan), nomor helm yang sedang ada di zona
- Feed alert + eskalasi: nomor helm, zona, jam, time-to-ACK. Nama cuma muncul di banner eskalasi kalau helm dipairing
- Status tiap helm: online/offline, baterai, dipakai/tidak, nomor pack, self-test hari ini, status commissioning
- **Commissioning pas helm masuk site:** pilih helm N → helm N getar → kamera baca marker N → pekerja tekan tombol. Harian cukup self-test di helm
- Pengaturan aturan bahaya (cone, radius alat berat/kendaraan, eskalasi tanpa helm)
- Log event (bukan rekaman video, bukan gambar, cuma nomor helm) buat laporan K3 dan toolbox meeting
- Pairing nomor helm ke pekerja (opsional), dihapus di akhir shift

Helm tidak merekam audio, video, atau lokasi presisi.

## Target performa

Semua angka di bawah masih estimasi dari datasheet atau target desain, dan harus diukur di prototype.

| Parameter | Target / estimasi | Cara ukur |
| --- | --- | --- |
| Latency CCTV → helm getar | Target **< 500 ms** (CV p95 ≤ 250 ms). Batas yang dijanjiin ke pekerja: < 1 detik | 50 alert, diukur RTT/2 (helm echo `aid`), karena gak ada jam sinkron (Audit 01 M6) |
| Konsumsi daya rata-rata | ±25–37 mA (WiFi modem-sleep) | USB meter / multimeter |
| Daya tahan per pack | **±10 jam** (angka konservatif proposal: 500 mAh × 80% ÷ 37 mA). Range datasheet 10–17 jam | Jalan 8 jam, catat tegangan tiap jam |
| Helm mati terdeteksi `offline` | < 15 detik (keepalive 10 detik + LWT) | Cabut pack, lihat dashboard |
| Ganti pack | Online lagi < 1 detik setelah boot (fast boot) | Ukur waktu dari pack baru masuk sampai `online` |
| Fall detection | 0 miss dari 20 jatuh (1,5 m ke matras), ≤ 2 false positive dari 50 gerakan normal | Tes jatuh + jongkok/angguk/jalan |
| Wear detection | 0 salah status setelah debounce | 5 orang beda rambut/warna kulit pakai-lepas 10×, helm ditaruh di meja dan mepet tembok |
| Getaran terasa | 5/5 orang sadar dalam < 2 detik | Tes sambil ada noise dan aktivitas |
| ArUco terbaca | Kamera ±3 m, marker atas kotak hitam ≥ 10 cm, 1080p | Dengan resolusi CCTV/webcam yang dipakai saat demo |
| Commissioning | Helm getar + marker kebaca + tombol ditekan dalam ≤ 30 detik per helm (sekali pas masuk site). Self-test harian ≤ 5 detik | Stopwatch, 5 helm |
| Berat tambahan di helm | ≤ 120 g (estimasi CAD ±55–65 g) | Timbangan |

## BOM & biaya

Perkiraan biaya elektronik **±Rp240 ribu per helm**, belum termasuk helm SNI (±Rp100 ribu, masuk aset sewa karena yang disewain helm lengkap). Harga approximate dari marketplace lokal. Supercap dihapus. **1 Des:** LED + slide switch dihapus, LM66100 balik ke BOM (Audit C5). Angka ini yang dipakai di proposal.

| Part | Fungsi | Est. harga (Rp) |
| --- | --- | --- |
| ESP32-C3 SuperMini | MCU + WiFi | 35.000 |
| MPU6050 (GY-521) | Deteksi benturan | 25.000 |
| VCNL4040 | Deteksi helm dipakai | 45.000 |
| Coin vibration motor 10 mm | Alert getar | 5.000 |
| AO3400 + 1N4148 | Driver motor | 3.000 |
| Tactile button 12 mm | ACK / SOS | 5.000 |
| LM66100 | Ideal diode VBAT → 5V | 10.000 |
| Pack LiPo 1S ±500 mAh + PCM | Baterai swappable | 60.000 (pakai harga pack 1000 mAh; kemungkinan lebih murah) |
| Bulk cap 220–470 µF | Bulk cap TX WiFi | 2.000 |
| Divider 100k/100k | Baca tegangan pack | 1.000 |
| Kabel 6 core + konektor + 3 pogo pin | Pod ↔ forehead clip, kontak pack | ±10.000 (estimasi) |
| Stiker ArUco vinyl matte | Identitas helm | 10.000 |
| Part 3D print (PETG + TPU) | Pod, pack, saddle, clip | 30.000 |
| **Total per helm** |  | **±241.000 (dibulatkan ±Rp240rb)** |

**Per helm (di luar elektronik):** helm SNI ±Rp100 ribu + pack cadangan ±Rp60 ribu (1 per helm, masuk aset sewa, lihat [[PRD Proposal]] §4).

**Infrastruktur per site (di luar helm):**

- Dock charger 4-bay (4× TP4056 + housing): ±Rp80 ribu per pos
- Broker MQTT + CV server: laptop/mini PC lokal (±Rp3–6 jt)
- **Kamera zona:** ±Rp300–600rb per zona, dipasang 3–4 m ngadep area bahaya (demo pakai webcam). CCTV yang ada opsional, cuma eskalasi tanpa identitas
- 1 access point WiFi (demo). Untuk site besar: WiFi mesh / ESP-NOW relay

## Scope MVP demo vs roadmap

MVP difokuskan supaya 3 fitur inti dan alur CCTV → helm yang tepat jalan mulus di depan juri. Demo pakai **1 helm elektronik + 1 helm biasa bermarker**: dua orang jalan, tapi cuma helm yang masuk zona yang getar (CV tetap kelihatan milih orang yang benar). Adegan live: zona gambar, area cone, orang tanpa helm → eskalasi, commissioning. Alat berat/kendaraan: video replay (rekaman proyek asli, dengan izin).

| Area | MVP demo (Hacking Day) | Roadmap produksi |
| --- | --- | --- |
| Baterai | Pack slide-in CAD v5 kalau print + pogo beres; fallback pack dicolok pakai konektor JST | Pack slide-in dengan rail + pogo pin + snap latch (CAD v5); dock 4-bay |
| Enclosure | Pod v5 + forehead clip, ditempel VHB | Gasket + sealing setara IP54, PETG → ASA atau injection molding |
| Elektronik | Modul + perfboard | PCB custom (target pod ±45 × 30 × 16 mm) |
| Marker | Atas (hitam ≥ 10 cm) + kiri + kanan | 5 sisi, dipasang di pabrik, ukuran dari tes di helm asli, atau digabung dengan IMU matching |
| CV | Model yihong1120 + ArUco + zona gambar/cone/alat berat/kendaraan, 1 webcam | Multi-kamera zona, kalibrasi per kamera, radius dalam meter (homography), alarm area per zona |
| Konektivitas | 1 access point + Mosquitto di laptop | WiFi mesh / ESP-NOW relay, atau private LTE buat site besar (LoRaWAN Class A tidak cocok karena downlink-nya telat) |
| Dashboard | Live view, feed alert + eskalasi, status helm, time-to-ACK, commissioning, aturan bahaya | Heatmap near-miss, laporan K3 mingguan, pairing helm otomatis |

**Open questions:**

- [ ] Boleh nggak bawa helm/pod yang sudah dirakit ke Hacking Day? Guidebook melarang membawa progres produk fungsional yang dibuat sebelum sesi. **Email panitia sekarang**, jangan nunggu Technical Meeting 18 Jan (Audit 01 M7)
- [ ] Ukuran asli sel ±500 mAh, breakout VCNL4040, pogo pin, dan tinggi aktuator tombol, buat finalisasi CAD
- [ ] Model helm yang dipakai buat demo, supaya saddle bisa di-fit ke cangkang yang asli
- [ ] Threshold VCNL4040 dan fall detection, divalidasi di prototype
