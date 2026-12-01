# PRD Produk — HelpMet

> Status: v1 (1 Des 2026). Gabungan [[Hardware Design]], [[Electrical Design]], [[AI Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], ditambah keputusan wawancara di [[PRD Proposal]] dan temuan [[Audit 01 - Arsitektur Sistem]].
> **Ini sumber kebenaran spec produk + interface contract (Audit C4).** Kalau dokumen lain beda, yang benar dokumen ini. Detail teknis (pin map, wiring, skema Prisma, hitungan lengkap) tetap di dokumen sumber, di sini cuma ringkasannya.
> Cara nulis proposal ada di [[PRD Proposal]]. Tanda **Usulan** = belum locked.

## 1. Ringkasan

HelpMet = helm proyek + CCTV ber-AI buat **mencegah pekerja masuk zona bahaya**. CV server lokal baca CCTV, deteksi orang, kenali nomor helm lewat marker ArUco, cek apakah dia berdiri di zona bahaya, lalu kirim alert **cuma ke helm orang itu**. Helm getar < 1 detik dan berhenti setelah pekerja keluar. Helm juga deteksi benturan/jatuh dan deteksi dipakai atau nggak. Orang di zona yang gak bisa diberi alert dieskalasi ke petugas K3 lewat dashboard.

Helm gak mutusin apa-apa, otaknya di CV. Helm cuma "kurir alert" ke orang yang tepat.

**Pesan utama:** melindungi, bukan mengawasi. Pekerja yang pertama tahu.

## 2. User

| User | Kebutuhan | Titik sentuh |
|---|---|---|
| Pekerja | Tahu saat masuk area bahaya, tanpa repot | Helm: getar + 1 tombol belakang. Gak ada aplikasi |
| Petugas K3 / mandor | Atur zona, tahu siapa yang perlu ditolong | Dashboard di pos K3 (laptop/monitor) |
| Manajer proyek | Data near-miss buat evaluasi & toolbox meeting | Log event |

**Customer:** kontraktor konstruksi menengah–besar (early adopter: BUMN Karya / proyek wajib SMK3). Gudang = ekspansi.

**P0 user stories**
1. Pekerja masuk zona → helm saya getar < 1 detik, berhenti setelah saya keluar.
2. Yang masuk zona orang lain → helm saya **gak** getar.
3. Petugas K3 gambar poligon zona di atas tampilan kamera, lalu nyalain/matiin.
4. Beban gantung bergerak → zona bahaya di bawahnya ikut gerak sendiri, tanpa digambar ulang.
5. Ada orang di zona yang gak bisa di-alert (tanpa marker, helm dilepas/offline) → petugas K3 dapat eskalasi.
6. Pekerja jatuh/kena benturan dan gak tekan tombol dalam 10 detik → SOS ke petugas K3.

## 3. Prinsip desain

- **Pekerja yang pertama tahu.** Alert pertama selalu ke helm, bukan laporan ke atasan.
- **Tanpa wajah, tanpa rekaman.** CV cuma kenal nomor helm. Nama pekerja cuma ada di DB dashboard. Video diproses di RAM, gak pernah disimpan.
- **AI cuma buat persepsi.** Identitas pakai ArUco (deterministik), keputusan masuk zona pakai geometri yang bisa diaudit.
- **Jalur alert gak lewat dashboard.** CV → broker → helm tetap jalan walau backend mati.
- **Full lokal.** Gak butuh internet.
- **Fail-safe.** Helm berhenti getar sendiri kalau > 1 detik gak ada heartbeat. CV/kamera/helm mati → dashboard merah, bukan diam.
- **Pencegahan, bukan menghindar.** Latency cukup buat nyegah orang jalan masuk, gak cukup buat menghindar dari benda yang udah jatuh.
- **Cangkang helm SNI gak dibor.**

## 4. Keputusan locked (resolusi konflik antar dokumen)

| Topik | Keputusan | Menggantikan |
|---|---|---|
| Pola getar | **Satu pola.** Gak ada pola "sistem putus" (Audit C1 ditolak, kompensasinya di dashboard + pelatihan) | Usulan Audit C1 |
| Output helm | Getar aja, **gak ada LED** | LED status GPIO4 (Spec Sheet) |
| Tombol | **Tekan 1× = OK / ACK · tahan 3 detik = SOS.** Power off = cabut pack. Gak ada slide switch | Tahan 3 detik = power off, 3× = SOS (Hardware/Electrical) |
| Posisi motor + IR | **Forehead clip (dahi)** di sweatband | Headband tengkuk (Hardware Design) |
| Model alert | **Heartbeat 200 ms + timeout 1 detik di helm.** `aid` buat log. ACK cuma dicatat (time-to-ACK), gak matiin getar | `aid` + ACK + ulang 3× + `no_ack` (Spec Sheet) |
| Topic MQTT | `helm/{id}/*` | `helmet/01/*` |
| Demo | **1 helm elektronik + 1 helm biasa bermarker.** Dua orang jalan, cuma yang masuk zona yang diberi alert | 1 helm (HW) / 2 helm elektronik (Spec Sheet) |
| Zona | **Dua lapis:** statis (digambar manual) + dinamis (AI deteksi beban gantung). Final demo 1 objek: beban gantung | Zona dinamis P1 hazard tag / P2 AI (AI Design) |
| Alarm area per zona | Roadmap | Usulan Audit M5 (P0) |
| Commissioning awal shift | Prosedur mitigasi salah helm (Audit C2), gak ada layar khusus di MVP | — |
| Backend | Node.js + Express | "Node/Laravel" (Spec Sheet) |
| Bulk cap | 220 µF low-profile (muat di pod v0.2) | 470 µF (Spec Sheet) |

## 5. Arsitektur

```
                    LAN site (router sendiri, tanpa internet)
CCTV/webcam ──► CV server (Python, native) ──helm/{id}/alert──► Mosquitto ──► Helm ESP32-C3 ×N
                   │  site/cv/event,tracks,health ▲                ▲  │
                   │                              │                │  └─ helm/{id}/event,status,telemetry
                   │ /stream, /snapshot.jpg       │ site/config/zones (retained)
                   ▼                              │
             Backend Express (Docker) ── mqtt ingest → SQLite → Socket.IO ──► Browser pos K3 (React)
```

Tiga komponen: **CV server**, **helm HelpMet**, **dashboard petugas K3**. Semua di 1 laptop/mini PC + 1 access point per site. Packaging: Docker Compose (Mosquitto + backend), CV jalan native (akses webcam/GPU).

## 6. Helm

### 6.1 Fitur

| Fitur | Cara kerja | Event |
|---|---|---|
| **Getar di zona** | Getar selama heartbeat `helm/{id}/alert` datang, stop sendiri > 1 detik tanpa pesan. Duty PWM ≈ 3.0 / VBAT biar getaran konsisten dari pack penuh sampai mau habis | — |
| **Benturan** (benda jatuh kena helm) | Lonjakan \|a\| di atas threshold | `impact` (peak g) |
| **Pekerja jatuh** | Free-fall (\|a\| < 0,4 g > 250 ms) → impact → diam. Dihitung di firmware dari FIFO (jangan andelin interrupt free-fall MPU6050, Audit M4). Habis itu countdown SOS 10 detik | `fall` → `sos` / `ok` |
| **Helm jatuh vs orang jatuh** | Habis "jatuh", IR langsung baca gak dipakai → kemungkinan helmnya yang jatuh. Dashboard tandai beda | `fall` + `helmet_off` |
| **Deteksi dipakai** | VCNL4040 di dahi, poll 1 Hz. Gak ada kepala > 10 detik = `helmet_off`. Ada kepala tapi IMU diam total > 5 menit = `helmet_off` (helm ditaruh) | `helmet_on` / `helmet_off` |
| **Tombol** | 1× = `ack` saat alert, `ok` saat countdown SOS. Tahan 3 detik = `sos`. Debounce 30 ms. Ring pelindung biar gak kepencet | `ack` / `ok` / `sos` |
| **Baterai hot-swap** | Pack ±500 mAh dicabut → helm mati → pack baru masuk → fast boot (static IP, BSSID + channel di NVS). Target online lagi < 1 detik setelah boot | `boot`, `battery_low` |

Threshold impact, free-fall, dan durasi diam ditentukan dari uji jatuh (titik awal: impact 3–10 g, diam 2–5 detik). IMU sampling ≥ 1 kHz + DLPF ±260 Hz supaya peak benturan gak kelewat (Audit M4).

**State firmware:** `IDLE` (telemetry tiap 5 detik) · `ALERT` (getar selama heartbeat) · `FALL_CHECK` · `SOS_PENDING` (10 detik buat batal) · `SOS_SENT` · `OFFLINE` (buffer event, reconnect).

### 6.2 Elektronik

| Bagian | Demo (modul + perfboard) | Produk |
|---|---|---|
| MCU | ESP32-C3 Super Mini | ESP32-C3-MINI-1 di PCB custom |
| Benturan + jatuh | MPU6050 (GY-521) ±16 g | ADXL375 ±200 g + IMU 6-axis |
| Dipakai | VCNL4040 IR proximity (fallback TCRT5000) | sama |
| Getar | Coin ERM 10 mm 3 V + AO3400 low-side + flyback 1N4148, PWM ~20 kHz | DRV2605L + LRA |
| Power | LiPo 1S 500 mAh + PCM di pack, pogo 3P → D1 → 5V Super Mini → LDO onboard. C1 220 µF + C2 10 µF | Ideal diode / power-mux, LDO low-Iq, fuel gauge MAX17048 |
| Proteksi | — | TVS di pogo, ESD di tombol & kabel, IP54 |

Pin: IMU_INT GPIO1 · VBAT_SENSE GPIO3 (divider 100k/100k) · BTN GPIO5 · SDA/SCL GPIO6/7 · MOT_PWM GPIO10. Strapping pin 2/8/9 gak dipakai. Detail di [[Electrical Design]].

**Kabel pod ↔ forehead clip:** 6-core, JST-PH 6P (MOT+, MOT−, GND, 3V3, SDA, SCL), lewat bawah bibir helm. I2C 100 kHz + bus recovery di firmware (kabel bisa lepas pas transaksi, Audit M3).

### 6.3 Mekanik

- **Pod** di belakang luar helm, ±18° di atas rim. Pack jadi lapisan paling luar pod. Pod + pack ±61 × 34 × 21 mm, berat tambahan ±55–65 g (batas 120 g).
- **Pemasangan:** saddle PETG ngikutin lengkung cangkang, ditempel VHB (shell HDPE butuh primer 3M 94, Audit N3). Gak dibor.
- **Pack:** ditekan lurus ke pod, 2 snap arm asimetris (keyed, gak bisa kebalik), pogo 3P (GND, VBAT, spare). CAD `hardware/fusion/HelpMetPod` v0.2.
- **Forehead clip** TPU 95A: motor + VCNL4040 dengan jendela IR.
- **Marker ArUco** `DICT_4X4_50`, ID = nomor helm, stiker vinyl matte. Atas (utama) + kiri + kanan (+ belakang/depan di produk).
- **Print:** PETG (pod, pack, saddle), TPU (clip, gasket). Produk: ASA + ventilasi (shell bisa 60–70 °C, Audit N2).

### 6.4 Daya & biaya

| | Demo (WiFi power-save off) | Shift (modem-sleep DTIM 1) |
|---|---|---|
| Arus rata-rata | ±85–105 mA | ±25–37 mA |
| Runtime 500 mAh | ±4–5 jam | ±10–17 jam (cukup 1 shift 8–10 jam) |

Angka dari datasheet, wajib diukur pakai USB meter di prototype.

- **Biaya elektronik per helm:** ±Rp236 ribu (belum termasuk helm). Yang perlu dibeli buat demo ±Rp85–120 ribu karena sebagian part udah punya.
- **Per site:** pack cadangan ±Rp60 ribu, dock charger 4-bay (4× TP4056) ±Rp80 ribu per pos, mini PC + access point, CCTV pakai yang udah ada (demo: webcam).
- **Charging gak di helm**, pack di-charge di dock pos K3.

## 7. Computer vision

### 7.1 Pipeline

| # | Tahap | Teknik | Catatan |
|---|---|---|---|
| 1 | Frame grabber | Thread terpisah, simpan frame terbaru aja | 720p/1080p @30 fps, target proses ≥ 15 fps. Kamera putus → reconnect + `camera_down` |
| 2 | Deteksi orang | YOLOv8n / YOLO11n pretrained COCO, class person, imgsz 640, conf ≈ 0,35 | CPU only: ONNX/OpenVINO, imgsz 480 |
| 3 | Tracking | ByteTrack, track_buffer ±30 frame | ID stabil walau sempat ketutup |
| 4 | Decode ArUco | OpenCV `DICT_4X4_50`, 2 pass: full frame + crop kepala (35% atas bbox) upscale 2× | ID 0–29 helm · 40–49 kalibrasi |
| 5 | Identity resolver | Voting, sticky, unik, konflik (§7.2) | Bagian paling kritis |
| 6 | Zone engine | Foot point (tengah bawah bbox) ∈ poligon + hysteresis (§7.3) | Statis + dinamis |
| 7 | Alert manager | Heartbeat ke helm + eskalasi ke dashboard (§7.4) | |
| 8 | Detector bahaya | Open-vocabulary (YOLO-World / Grounding DINO), prompt teks "suspended load" | Bikin zona dinamis. **Usulan:** jalan di thread sendiri 2–5 Hz karena beban gerak pelan, biar gak nambah latency jalur orang |

### 7.2 Identity resolver

- Marker dianggap milik orang kalau pusatnya ada di area kepala bbox (35% atas + margin). Overlap → pilih pusat kepala terdekat. Helm dijinjing di tangan = gak ke-assign → orangnya *unidentified*.
- **Voting:** identitas di-set kalau skor ≥ 2 dan ≥ 2× runner-up. **Sticky** sampai track hilang atau ≥ 3 bacaan berturut-turut bilang ID lain.
- **Unik:** 1 helm_id = 1 track aktif. Dua track klaim ID sama → yang bacaan terakhirnya paling baru menang, satunya *unidentified* + log `id_conflict`.
- **State:** `identified` · `stale` (bacaan terakhir > 10 detik) · `unidentified`.

### 7.3 Zona dua lapis

| Lapis | Buat bahaya | Contoh | Siapa yang nentuin |
|---|---|---|---|
| **Statis** | Yang diam | Tepi lantai terbuka, bawah perancah, galian | Petugas K3 gambar poligon di dashboard |
| **Dinamis** | Yang bergerak | Beban gantung crane (MVP). Alat berat & truk = roadmap | AI deteksi objek, zona lingkaran radius r di proyeksi bawah objek, ikut gerak |

- Zona = jejak di **lantai** (koordinat gambar), bukan bendanya, karena yang dicek posisi kaki. Gak ngeklaim estimasi 3D.
- **Hysteresis:** masuk = foot point di dalam poligon 2 frame berturut-turut. Keluar = di luar poligon yang diperlebar ±margin px selama 8 frame (±0,5 detik). Semua configurable.
- Bbox kepotong tepi frame / kaki ketutup → foot point low-confidence.
- Atribut zona: `id`, `name`, `type` (`static`/`dynamic`), `active`, `polygon`, `authorized_ids` (P1), `schedule` (P1).
- Zona dinamis salah deteksi → zona statis tetap jalan sebagai lapisan dasar.

**Pelengkap (P1):** deteksi orang tanpa helm (model PPE dari dataset hard-hat open source, cek lisensi). Framing: orang tanpa helm gak bisa digetarin, jadi petugas K3 perlu tahu supaya bisa **menolong**.

### 7.4 Alert & eskalasi

- Masuk zona → bikin `aid`, langsung publish `helm/{id}/alert`, lalu heartbeat tiap 200 ms selama masih di zona. Keluar → stop heartbeat.
- Di 2 zona sekaligus = tetap 1 alert, payload berisi daftar zona.

| Event | Kondisi | Severity |
|---|---|---|
| `zone_enter` / `zone_exit` | Pekerja identified masuk/keluar | info |
| `unidentified_in_zone` | Orang di zona tanpa identitas > 1 detik | critical |
| `helmet_off_in_zone` · `helmet_offline_in_zone` | Identified tapi helm dilepas / offline (P1) | critical |
| `dwell_long` | Di zona > N detik | warn |
| `id_conflict` | 2 track klaim ID sama | info |
| `camera_down` · `cv_down` | Kamera putus / health CV mati | critical |
| `fall` · `sos` (dari helm) | Jatuh / SOS | critical |

**Alert fatigue (P1):** `authorized_ids` per zona (rigger, signalman) gak digetarin tapi tetap dicatat. Plus jadwal aktif zona.

### 7.5 Batas yang udah dihitung

**Jarak baca marker** (1080p, HFOV 70°, perlu ≥ ±30 px lebar kotak hitam):

| Jarak | Hitam 6 cm | Hitam 10 cm | Hitam 12 cm |
|---|---|---|---|
| 3 m | ~27 px ⚠️ | ~46 px ✅ | ~55 px ✅ |
| 5 m | ~16 px ❌ | ~27 px ⚠️ | ~33 px ✅ |
| 8 m | ~10 px ❌ | ~17 px ❌ | ~21 px ❌ |

Demo: kamera ±3 m, marker atas kotak hitam ≥ 10 cm, crop + upscale kepala. Site beneran (CCTV 6–10 m): kamera tele per zona / resolusi lebih tinggi, atau IMU matching (roadmap).

**Latency** (target end-to-end < 500 ms):

| Tahap | Estimasi |
|---|---|
| Frame + YOLO-n + ByteTrack + ArUco + zona | ±50–160 ms |
| Debounce masuk (2 frame @15 fps) | ~70 ms |
| MQTT + WiFi (+ wake power-save) | 20–150 ms |
| Motor ERM mulai terasa | ~40 ms |
| **CV saja p95** | **≤ 250 ms** |

Kalau mepet, debounce masuk diturunin ke 1 frame.

## 8. Dashboard petugas K3

| Layer | Pilihan |
|---|---|
| Frontend | React 18 + Vite + TypeScript, Tailwind + shadcn/ui (usulan), TanStack Query, socket.io-client |
| Editor zona | `<canvas>` di atas snapshot (fallback react-konva) |
| Backend | Node 20 + Express + TypeScript, zod, mqtt.js, Socket.IO |
| DB | Prisma + SQLite (MVP) → PostgreSQL (produk) |
| Auth | 1 akun petugas K3, express-session + bcrypt. Role = roadmap |
| Broker | Mosquitto 2, password + ACL per user (backend, cv, tiap helm) |

**Halaman:**

| Halaman | Isi |
|---|---|
| Login | 1 akun. Klik "Masuk" sekalian unlock audio |
| **Live** (utama) | Video beranotasi (zona statis + zona dinamis beda gaya garis) · panel "di zona sekarang" (nomor helm + nama) · feed event · banner eskalasi merah + bunyi + tombol "Tangani" · bar health (fps, latency, kamera) |
| Zona | Editor poligon statis + daftar zona (aktif/nonaktif) · pengaturan zona dinamis (jenis objek + toggle + radius) · histori perubahan |
| Helm & Pekerja | Kartu per helm: online, baterai, dipakai/tidak, nama pekerja · pairing helm ↔ pekerja |
| Log | Tabel event + filter tanggal/tipe/helm. Export CSV (P1) |

Gak boleh ada: foto wajah, ranking/skor pelanggaran per pekerja, apa pun yang kesannya "rapor" pekerja.

**Model data:** `User` · `Worker` · `Helmet` (id = nomor ArUco, state terakhir) · `Pairing` (helm ↔ pekerja, aktif kalau `endAt` null) · `Zone` + `ZoneRevision` · `Event` (ts, type, source, helmetId, zoneId, aid, severity, payload, handledAt/By). Time-to-ACK dihitung dari `Event` dengan `aid` sama. Skema lengkap di [[Web Stack]].

**REST** (`/api`, semua butuh session kecuali login): `auth/login|logout` · `me` · CRUD `zones` (→ publish retained) + `zones/:id/revisions` · `helmets` · `workers` · `pairings` · `events?from&to&type&helmetId` · `events/:id/handle` · `stream` (proxy MJPEG) · `snapshot`.

**Socket.IO:** `event:new` · `escalation` · `helmet:update` · `tracks` · `health` · `zones:update`.

## 9. Interface contract

### MQTT

| Topic | Arah | QoS | Payload / isi |
|---|---|---|---|
| `helm/{id}/alert` | CV → helm | 0 (usulan, §13) | `{"aid":"a1b2","zones":["Z1"],"ts":...,"ttl_ms":1000}` tiap 200 ms selama di zona |
| `helm/{id}/event` | helm → CV, backend | 1 | `impact` (peak g), `fall`, `ok`, `ack` (+`aid`), `sos`, `helmet_on`, `helmet_off`, `battery_low`, `boot` |
| `helm/{id}/telemetry` | helm → backend | 0 | Tegangan baterai, RSSI, tiap 5 detik |
| `helm/{id}/status` | helm/broker → CV, backend | 1, retain | `online` / `offline` (LWT, keepalive 10 detik) |
| `site/cv/event` | CV → backend | 1 | `{"type":"zone_enter","helm_id":3,"track_id":17,"zone":"Z1","aid":"a1b2","ts":...,"conf":0.82}` |
| `site/cv/tracks` | CV → backend | 0, 5 Hz | `[{"track_id":17,"helm_id":3,"id_state":"identified","bbox":[...],"foot":[x,y],"zones":["Z1"]}]` (gak disimpan) |
| `site/cv/health` | CV → backend | 0, retain, 1 Hz | `{"fps":17.2,"lat_p50_ms":120,"lat_p95_ms":210,"camera_ok":true,"zones_loaded":2}`. Backend tandai `stale` kalau > 3 detik gak ada |
| `site/config/zones` | backend → CV | 1, retain | Array zona. CV reload tiap ada pesan baru |

Client ID helm = `helm-{id}`. ACL: helm cuma boleh publish ke `helm/{id}/#` miliknya, cuma backend yang boleh publish `site/config/*`. Browser gak pegang kredensial broker.

**Format zona:**
```json
{ "id": "Z1", "name": "Bawah crane tower", "type": "static", "active": true,
  "polygon": [[412,530],[780,515],[820,700],[380,715]], "authorized_ids": [] }
```
Sumber kebenaran zona = DB backend (ada histori). CV stateless. Belum ada pesan retained → CV jalan tanpa zona, lapor `zones_loaded: 0`.

### HTTP CV (cuma diakses backend di LAN)
- `GET /stream` — MJPEG beranotasi (bbox, nomor helm, zona, merah kalau di zona).
- `GET /snapshot.jpg` — 1 frame mentah buat background editor zona.

## 10. Non-functional

| Aspek | Target |
|---|---|
| Latency CCTV → helm getar | < 500 ms (CV p95 ≤ 250 ms) |
| Latency event → UI | < 1 detik |
| Throughput CV | ≥ 15 fps di 720p, laptop demo |
| Offline | 100% jalan tanpa internet |
| Helm mati terdeteksi | < 15 detik (keepalive 10 detik + LWT) |
| Runtime per pack | ≥ 1 shift (8–10 jam) dengan modem-sleep |
| Berat tambahan | ≤ 120 g |
| Fail-safe | Backend mati gak ngaruh ke alert. CV/kamera/helm mati → dashboard merah |
| Recovery | Backend restart → state helm dari pesan retained, zona dari DB dipublish ulang |
| Keamanan | Session httpOnly, bcrypt, Mosquitto password + ACL |

## 11. Privasi & data

- Video gak pernah disimpan, frame diproses di RAM. Tracks gak disimpan.
- Yang disimpan cuma log event (nomor helm, zona, waktu, durasi, time-to-ACK). Retensi 90 hari (configurable).
- CV cuma tahu nomor helm. Nama pekerja cuma di DB dashboard di balik login.
- Data tinggal di site. Sync ke cloud (roadmap) cuma kirim log, bukan video.
- Helm gak merekam audio, video, atau lokasi presisi.
- Video evaluasi direkam dengan persetujuan, dihapus setelah evaluasi.
- Sejalan dengan UU PDP No. 27/2022 (minimisasi data, pembatasan tujuan).

## 12. Scope

| Area | P0 (Hacking Day) | P1 (kalau waktu cukup) | Roadmap |
|---|---|---|---|
| CV | 1 kamera · deteksi orang + tracking · ArUco + identity resolver · zona statis · zona dinamis beban gantung · alert heartbeat · eskalasi `unidentified_in_zone` · stream beranotasi · health | Fusion status helm → eskalasi · whitelist + jadwal zona · deteksi tanpa helm (PPE) · snapshot event wajah di-blur | Zona dinamis alat berat & truk · multi-kamera + homography · IMU matching · heatmap near-miss · inferensi edge per kamera |
| Helm | Getar heartbeat · benturan/jatuh + countdown SOS · deteksi dipakai · tombol OK/SOS · telemetry + LWT · fast boot | Brownout reset dilaporkan sebagai kemungkinan impact (Audit M2) | PCB custom · ADXL375 · LRA · IP54 · integrasi produsen helm · alarm area per zona |
| Dashboard | Live + eskalasi · editor zona → retained · status helm · pairing (boleh di-seed) · log | Histori revisi zona · export CSV | Role · laporan near-miss mingguan · PWA push · sync multi-site ke cloud · integrasi HSE/SSO |

**Aturan lomba:** produk fungsional cuma boleh dibangun selama Hacking Day. Kode/rakitan sebelum final = eksplorasi buat validasi angka proposal (jarak marker, latency, daya), **gak dibawa sebagai barang jadi**. Commit tiap checkpoint 6 jam.

| Checkpoint | CV | Web | Helm (usulan) |
|---|---|---|---|
| 0–6 jam | Grabber + YOLO + ByteTrack + stream, decode ArUco, konek MQTT | Scaffold Vite + Express + Prisma + Mosquitto, MQTT ingest → DB, Socket.IO, simulator event | Rakit, firmware WiFi + MQTT + getar heartbeat |
| 6–12 jam | Identity resolver + zona statis + alert. **End-to-end pertama** | Live (stream, feed, di zona, health), status helm | Deteksi dipakai, tombol, telemetry + LWT |
| 12–18 jam | Zona dinamis beban gantung, eskalasi, subscribe zona, `/snapshot.jpg`, ukur latency | Editor zona + publish retained, pairing, eskalasi + bunyi | Benturan/jatuh + SOS, fast boot |
| 18–24 jam | Tuning di venue, 9 skenario tes, freeze | Integrasi penuh, log, polish, latihan demo | Uji jatuh, kalibrasi threshold |

## 13. Evaluasi

| Metrik | Target |
|---|---|
| Recall masuk zona | ≥ 95% |
| False alert jalan di pinggir zona | ≤ 1 per 10 menit |
| Alert ke helm yang benar | ≥ 98%, di skenario demo **0 salah helm** |
| ID switch saat papasan | ≤ 1 dari 20 |
| Orang tanpa marker di zona → eskalasi | 100% |
| Deteksi beban gantung (zona dinamis) | Recall ≥ 90% di skenario demo (usulan) |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |
| Latency end-to-end | < 500 ms, diukur RTT/2 (helm echo `aid`) karena gak ada jam sinkron (Audit M6) |
| Fall detection | 0 miss dari 20 jatuh (1,5 m ke matras), ≤ 2 false positive dari 50 gerakan normal |
| Wear detection | 0 salah status, 5 orang beda rambut/kulit pakai-lepas 10× |
| Getaran terasa | 5/5 orang sadar < 2 detik, sambil ada noise |

**Skenario rekaman** (dengan persetujuan, dipakai juga sebagai replay): 1 orang masuk-keluar · **2 orang, cuma 1 masuk zona** (adegan utama demo) · papasan · marker ketutup tangan · cahaya redup · berdiri di pinggir zona · jongkok / kaki ketutup · orang tanpa helm masuk zona · helm dijinjing masuk zona · beban gantung bergerak di atas orang.

## 14. Risiko teknis

| Risiko | Mitigasi |
|---|---|
| Sistem mati, helm diam, pekerja ngira aman | Health heartbeat → dashboard merah, helm offline < 15 detik. Ditulis terang-terangan: helm = lapisan tambahan, bukan pengganti rambu |
| Salah helm yang getar (stiker / firmware / pairing gak cocok) | Commissioning awal shift: pilih helm N → helm N getar → kamera baca marker N → pekerja tekan tombol |
| Marker gak kebaca | Marker lebih besar, kamera lebih rendah, crop + upscale, identitas sticky, eskalasi orang tak dikenal |
| ID ketuker saat papasan | ByteTrack + konfirmasi marker + aturan konflik, koreografi demo dilatih |
| Alert fatigue | Hysteresis, whitelist per zona, jadwal zona |
| Zona dinamis salah deteksi | Zona statis tetap jalan, threshold confidence, evaluasi per jenis objek |
| Brownout di power path (Audit C5) | Lihat §15. Ukur rail 3V3 pakai scope saat WiFi TX |
| Kontak pack goyang saat benturan (Audit M2) | Preload pogo ±⅔ travel, cek `esp_reset_reason()` tiap boot |
| I2C hang lewat kabel (Audit M3) | 100 kHz, bus recovery, GND di antara MOT− dan SDA/SCL |
| RF venue ramai 2.4 GHz (Audit M6) | Router sendiri, channel scan saat check-in |
| Lisensi Ultralytics AGPL | Aman buat hackathon (repo open). Produk: lisensi enterprise atau detector Apache-2.0 |

## 15. Keputusan terbuka

- [ ] **Power path:** tetap D1 B5819W, atau balikin **LM66100** ideal diode (Audit C5, drop ±28 mV vs ±0,35 V di peak TX)
- [ ] **Alert QoS 0 + clean session** (Audit C6) biar heartbeat basi gak dimuntahin pas reconnect. Event uplink tetap QoS 1
- [ ] Fast boot simpan BSSID vs roaming di site yang AP-nya banyak (Audit N5)
- [ ] Zona disimpan pakai koordinat ternormalisasi + `camera_id` (Audit N1)
- [ ] Fallback zona dinamis kalau open-vocab detector gak andal / kelambatan di laptop demo: hazard tag ArUco ID 30–39 di beban?
- [ ] Ukuran marker atas (kotak hitam ≥ 10–12 cm, muat di puncak helm?) + tinggi kamera demo
- [ ] Laptop demo ada GPU atau CPU only
- [ ] Whitelist `authorized_ids` P0 atau P1
- [ ] Ultralytics (AGPL) atau detector Apache-2.0
- [ ] Trim scope web 24 jam (Audit N7): pairing di-seed, revisi zona P1, login diganti tombol "Aktifkan audio"?
- [ ] UI kit, editor zona (canvas / react-konva), file bunyi eskalasi (harus open source / public domain)
- [ ] Threshold impact, free-fall, diam, dan VCNL4040 (dari uji di prototype)
- [ ] Model ESP32, IMU, dan ukuran sel LiPo yang udah dimiliki (CAD v0.2 asumsi 503035)
- [ ] Boleh bawa pod/helm yang udah dirakit ke Hacking Day? Email panitia sekarang (Audit M7)
