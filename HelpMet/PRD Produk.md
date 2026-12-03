# PRD Produk — HelpMet

> Status: v3 (2 Des 2026, dicek ulang 3 Des di [[Audit 03 - Sinkronisasi PRD]]). Gabungan [[Hardware Design]], [[Electrical Design]], [[AI Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], ditambah keputusan di [[PRD Proposal]] v3 dan temuan [[Audit 01 - Arsitektur Sistem]] + [[Audit 02 - Produk, Bisnis & Konsistensi]].
> **Ini sumber kebenaran spec produk + interface contract (Audit C4).** Kalau dokumen lain beda, yang benar dokumen ini. Detail teknis (pin map, wiring, skema Prisma, hitungan lengkap) tetap di dokumen sumber, di sini cuma ringkasannya.
> Cara nulis proposal ada di [[PRD Proposal]]. Tanda **Usulan** = belum locked.
> **v3 (2 Des, resolve Audit 02):** helm lengkap milik HelpMet · kamera zona khusus · getar 3 detik masuk + 1 detik tiap 10 detik, timeout heartbeat 3 detik · operator di kabin diabaikan, whitelist dihapus · radius alat berat dari sisi terpanjang bbox + median · commissioning pas helm masuk site + self-test harian · pairing nama opsional, nama cuma di eskalasi, log dipseudonimkan setelah shift · dataset CC BY 4.0.
> **v2 (1 Des):** zona dinamis beban gantung (open-vocab / hazard tag) dihapus. Deteksi bahaya pakai model [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120): area cone, alat berat, kendaraan, tanpa helm, semua P0. Commissioning P0. Alert QoS 0. LM66100. CAD v5. Gak ada gambar yang disimpan.

## 1. Ringkasan

HelpMet = helm proyek (disewain lengkap, milik HelpMet) + kamera zona ber-AI buat **mencegah pekerja masuk zona bahaya**. CV server lokal baca kamera zona, deteksi orang dan bahaya (alat berat, kendaraan, safety cone), kenali nomor helm lewat marker ArUco, cek apakah dia ada di zona bahaya, lalu kirim alert **cuma ke helm orang itu**. Helm getar < 1 detik dan berhenti setelah pekerja keluar. Helm juga deteksi benturan/jatuh dan deteksi dipakai atau nggak. Orang di zona yang gak bisa diberi alert (termasuk orang tanpa helm) dieskalasi ke petugas K3 lewat dashboard.

Helm gak mutusin apa-apa, otaknya di CV. Helm cuma "kurir alert" ke orang yang tepat.

**Pembeda:** persepsinya sama kayak sistem AI CCTV K3 yang udah ada (termasuk proyek open source yang modelnya kami pakai). Bedanya, sistem itu lapor ke manajemen dan nyimpen gambar pelanggaran. HelpMet ngasih tahu **pekerjanya langsung** lewat helm dan **gak nyimpen gambar apa pun**.

**Pesan utama:** melindungi, bukan mengawasi. Pekerja yang pertama tahu.

## 2. User

| User | Kebutuhan | Titik sentuh |
|---|---|---|
| Pekerja | Tahu saat masuk area bahaya, tanpa repot | Helm: getar + 1 tombol belakang. Gak ada aplikasi |
| Petugas K3 / mandor | Commissioning helm, atur zona / pasang cone, tahu siapa yang perlu ditolong | Dashboard di pos K3 (laptop/monitor) |
| Manajer proyek | Data near-miss buat evaluasi & toolbox meeting | Log event |

**Customer:** kontraktor konstruksi menengah–besar. Early adopter belum ditentukan. Gudang = ekspansi.

**P0 user stories**
1. Pekerja masuk zona (zona gambar, area cone, dekat alat berat / kendaraan) → helm saya getar < 1 detik (3 detik, lalu 1 detik tiap 10 detik selama masih di zona), berhenti setelah saya keluar.
2. Yang masuk zona orang lain → helm saya **gak** getar.
3. Petugas K3 gambar poligon zona di atas tampilan kamera lalu nyalain/matiin, atau cukup pasang cone di lapangan.
4. Alat berat / kendaraan bergerak → zona di sekitarnya ikut gerak sendiri.
5. Ada orang di zona yang gak bisa di-alert (tanpa helm, tanpa marker, helm dilepas/offline) → petugas K3 dapat eskalasi.
6. Pekerja jatuh/kena benturan dan gak tekan tombol dalam 10 detik → SOS ke petugas K3.
7. Helm baru masuk site / habis servis, petugas K3 mastiin helm N getar, marker N kebaca kamera, dan tombolnya jalan (commissioning). Awal shift, pekerja cukup self-test: helm getar sekali, tekan tombol.

## 3. Prinsip desain

- **Pekerja yang pertama tahu.** Alert pertama selalu ke helm, bukan laporan ke atasan.
- **Tanpa wajah, tanpa rekaman, tanpa gambar pelanggaran.** CV cuma kenal nomor helm. Nama pekerja (opsional) cuma muncul di eskalasi aktif, dan log dipseudonimkan setelah shift (§11). Video diproses di RAM, gak pernah disimpan. Gak ada snapshot kejadian, biar gak terkesan menghakimi.
- **AI buat persepsi.** AI lihat orang dan bahaya. Identitas pakai ArUco (deterministik), keputusan masuk zona pakai geometri yang bisa diaudit.
- **Jalur alert gak lewat dashboard.** CV → broker → helm tetap jalan walau backend mati.
- **Full lokal.** Gak butuh internet.
- **Fail-safe.** Helm anggap udah keluar zona kalau > 3 detik gak ada heartbeat. CV/kamera/helm mati → dashboard merah, bukan diam.
- **Pencegahan, bukan menghindar.** Latency cukup buat nyegah orang jalan masuk, gak cukup buat menghindar dari benda yang udah jatuh.
- **Gak getar seharian.** Alert = getar panjang pas masuk, getar pendek tiap 10 detik selama di zona. Operator di kabin diabaikan.
- **Helm lengkap dirakit HelpMet, cangkang SNI gak dibor.**

## 4. Keputusan locked (resolusi konflik antar dokumen)

| Topik | Keputusan | Menggantikan |
|---|---|---|
| Pola getar | **Satu pola:** getar 3 detik saat masuk zona, lalu 1 detik tiap 10 detik selama masih di zona (Audit 02 M1). Gak ada pola "sistem putus" (Audit 01 C1 ditolak, kompensasinya di dashboard + pelatihan) | Getar terus selama di zona · usulan Audit 01 C1 |
| Yang disewain | **Helm lengkap milik HelpMet** (helm SNI + pod + marker, dirakit di pabrik). Semua orang di area kerja pakai helm site, dibagi di gerbang (Audit 02 C3, M11) | Kit retrofit ditempel ke helm customer |
| Kamera | **Kamera zona khusus** ±Rp300–600rb, 3–4 m ngadep area bahaya. CCTV yang ada opsional (cuma eskalasi tanpa identitas) (Audit 02 C1) | "Pakai CCTV yang ada" |
| Alert fatigue | **Operator di kabin diabaikan** (bbox orang sebagian besar di dalam bbox `machinery`/`vehicle`). **Whitelist `authorized_ids` dihapus** (Audit 02 M1) | Whitelist per zona (P1) |
| Pairing helm ↔ nama | **Opsional.** Eskalasi nampilin nama kalau dipairing, "Helm #N" kalau enggak (Audit 02 M5) | Pairing tiap shift |
| Demo alat berat / kendaraan | **Video replay** (rekaman proyek asli, dengan izin). Live: zona gambar + cone + tanpa helm + commissioning (Audit 02 M8) | Semua P0 live |
| Output helm | Getar aja, **gak ada LED** | LED status GPIO4 (Spec Sheet) |
| Tombol | **Tekan 1× = OK / ACK · tahan 3 detik = SOS.** Power off = cabut pack. Gak ada slide switch | Tahan 3 detik = power off, 3× = SOS (Hardware/Electrical) |
| Posisi motor + IR | **Forehead clip (dahi)** di sweatband | Headband tengkuk (Hardware Design) |
| Model alert | **Heartbeat 200 ms + timeout 3 detik di helm** (Audit 02 N8), helm yang jalanin pola getar, `aid` buat log, **QoS 0 + clean session**. ACK cuma dicatat (time-to-ACK), gak matiin getar | Timeout 1 detik · `aid` + ACK + ulang 3× + `no_ack`, QoS 1 (Spec Sheet) |
| Topic MQTT | `helm/{id}/*` | `helmet/01/*` |
| Demo | **1 helm elektronik + 1 helm biasa bermarker.** Dua orang jalan, cuma yang masuk zona yang diberi alert | 1 helm (HW) / 2 helm elektronik (Spec Sheet) |
| Deteksi bahaya | **Model Construction-Hazard-Detection (yihong1120), satu model.** Aturan P0: zona gambar · area cone · dekat alat berat · dekat kendaraan → getar. Tanpa helm → eskalasi | Zona dua lapis + open-vocab beban gantung (PRD v1) |
| Zona dinamis beban gantung | **Dihapus** (hazard tag maupun open-vocab) | P0 beban gantung (PRD v1) |
| Alarm area per zona | Roadmap | Usulan Audit M5 (P0) |
| Commissioning | **P0, dibangun di final**, ada layar di dashboard. Dijalanin **pas helm masuk site / habis servis**. Harian: self-test (getar sekali + tombol) tanpa kamera (Audit 02 M5) | Tiap awal shift · prosedur aja tanpa layar (PRD v1) |
| Snapshot kejadian | **Dihapus**, gak ada gambar yang disimpan | P1 snapshot wajah di-blur (AI Design) |
| Backend | Node.js + Express | "Node/Laravel" (Spec Sheet) |
| Power path | **LM66100** ideal diode | B5819W (Electrical rev 0.1) |
| Bulk cap | 220 µF low-profile, naik ke 470 µF kalau muat di CAD v5 | 470 µF (Spec Sheet) |
| Mekanik pod | **CAD v5** (pack slide dari kiri) | CAD v0.2 (tekan + snap arm) |
| Marker atas | Kotak hitam **≥ 10 cm**, kamera demo ±3 m. **Ukuran/bentuk final = hasil tes di helm asli** (kubah melengkung, Audit 02 C2) | 8 cm termasuk border, target 3–5 m (Spec Sheet) |
| Dictionary ArUco | MVP `DICT_4X4_50` (30 helm). Skala `DICT_4X4_250`, ukuran fisik sama, salah baca ditahan voting + commissioning (Audit 02 C4) | "Dictionary lebih besar = marker lebih besar" (Audit 01 N4) |
| Biaya per helm | **±Rp240rb** elektronik (produk) + helm SNI ±Rp100rb | ±Rp236rb |

## 5. Arsitektur

```
                    LAN site (router sendiri, tanpa internet)
Kamera zona/webcam ► CV server (Python, native) ──helm/{id}/alert (QoS 0)──► Mosquitto ──► Helm ESP32-C3 ×N
                   │  site/cv/event,tracks,zones_auto,health ▲           ▲  │
                   │                                         │           │  └─ helm/{id}/event,status,telemetry
                   │ /stream, /snapshot.jpg                  │ site/config/zones, rules (retained)
                   ▼                                         │ site/cv/commission, helm/{id}/cmd
             Backend Express (Docker) ── mqtt ingest → SQLite → Socket.IO ──► Browser pos K3 (React)
```

Tiga komponen: **CV server**, **helm HelpMet**, **dashboard petugas K3**. Semua di 1 laptop/mini PC + 1 access point per site. Packaging: Docker Compose (Mosquitto + backend), CV jalan native (akses webcam/GPU).

## 6. Helm

### 6.1 Fitur

| Fitur | Cara kerja | Event |
|---|---|---|
| **Getar di zona** | Heartbeat pertama `helm/{id}/alert` → getar **3 detik**. Selama heartbeat masih datang → getar **1 detik tiap 10 detik**. > 3 detik tanpa heartbeat = udah keluar, pola direset. Duty PWM ≈ 3.0 / VBAT biar getaran konsisten dari pack penuh sampai mau habis | — |
| **Commissioning** | `test_buzz` di `helm/{id}/cmd` → getar sekali → pekerja tekan tombol. Pas helm masuk site / habis servis | `ack` (+`cid`) |
| **Self-test harian** | Boot pertama hari itu → getar sekali → pekerja tekan tombol. Gak butuh kamera. Pemicunya belum fix (helm gak punya jam, §15) | `ack` (+`cid: "selftest"`) |
| **Benturan** (benda jatuh kena helm) | Lonjakan \|a\| di atas threshold → eskalasi langsung ke petugas K3. Pekerja bisa tekan 1× = `ok` (dashboard tandai "pekerja bilang OK") | `impact` (peak g) → `ok` |
| **Pekerja jatuh** | Free-fall (\|a\| < 0,4 g > 250 ms) → impact → diam. Dihitung di firmware dari FIFO (jangan andelin interrupt free-fall MPU6050, Audit M4). Habis itu countdown SOS 10 detik | `fall` → `sos` / `ok` |
| **Helm jatuh vs orang jatuh** | Habis "jatuh", IR langsung baca gak dipakai → kemungkinan helmnya yang jatuh. Dashboard tandai beda | `fall` + `helmet_off` |
| **Deteksi dipakai** | VCNL4040 di dahi, poll 1 Hz. Gak ada kepala > 10 detik = `helmet_off`. Ada kepala tapi IMU diam total > 5 menit = `helmet_off` (helm ditaruh) | `helmet_on` / `helmet_off` |
| **Tombol** | 1× = `ack` saat alert / commissioning, `ok` saat countdown SOS. Tahan 3 detik = `sos`. Debounce 30 ms. Ring pelindung biar gak kepencet | `ack` / `ok` / `sos` |
| **Baterai hot-swap** | Pack ±500 mAh dicabut → helm mati → pack baru masuk → fast boot (static IP, BSSID + channel di NVS, MQTT clean session). Target online lagi < 1 detik setelah boot. `battery_low` di VBAT < 3,5 V, cutoff (deep sleep) < 3,4 V | `boot`, `battery_low` |

Threshold impact, free-fall, dan durasi diam ditentukan dari uji jatuh (titik awal: impact 3–10 g, diam 2–5 detik). IMU sampling ≥ 1 kHz + DLPF ±260 Hz supaya peak benturan gak kelewat (Audit M4).

**State firmware:** `IDLE` (telemetry tiap 5 detik) · `ALERT` (3 detik lalu 1 detik / 10 detik selama heartbeat) · `COMMISSION` (getar sekali, tunggu tombol) · `FALL_CHECK` · `SOS_PENDING` (10 detik buat batal) · `SOS_SENT` · `OFFLINE` (buffer event, reconnect).

### 6.2 Elektronik

| Bagian | Demo (modul + perfboard) | Produk |
|---|---|---|
| MCU | ESP32-C3 Super Mini | ESP32-C3-MINI-1 di PCB custom |
| Benturan + jatuh | MPU6050 (GY-521) ±16 g | ADXL375 ±200 g + IMU 6-axis |
| Dipakai | VCNL4040 IR proximity (fallback TCRT5000) | sama |
| Getar | Coin ERM 10 mm 3 V + AO3400 low-side + flyback 1N4148, PWM ~20 kHz | DRV2605L + LRA |
| Power | LiPo 1S 500 mAh + PCM di pack, pogo 3P → **LM66100** → 5V Super Mini → LDO onboard. C1 220 µF (470 kalau muat) + C2 10 µF | Ideal diode / power-mux, LDO low-Iq, fuel gauge MAX17048 |
| Proteksi | — | TVS di pogo, ESD di tombol & kabel, IP54 |

Pin: IMU_INT GPIO1 · VBAT_SENSE GPIO3 (divider 100k/100k) · BTN GPIO5 · SDA/SCL GPIO6/7 · MOT_PWM GPIO10. Strapping pin 2/8/9 gak dipakai. GPIO0 dan GPIO4 kosong. Detail di [[Electrical Design]].

**Kabel pod ↔ forehead clip:** 6-core, JST-PH 6P (MOT+, MOT−, GND, 3V3, SDA, SCL), lewat bawah bibir helm. I2C 100 kHz + bus recovery di firmware (kabel bisa lepas pas transaksi, Audit M3).

### 6.3 Mekanik

- **Pod** di belakang luar helm, ±18° di atas rim. Pack jadi lapisan paling luar pod. Pod + pack ±61 × 34 × 21 mm, berat tambahan ±55–65 g (batas 120 g).
- **Pemasangan:** saddle PETG ngikutin lengkung cangkang, ditempel VHB (shell HDPE butuh primer 3M 94, Audit N3). Gak dibor. Dipasang di pabrik ke **helm milik HelpMet** (helm lengkap disewain, Audit 02 C3), jadi permanen gak masalah. Refurbish antar kontrak = ganti saddle/tape kalau perlu.
- **Pack (CAD v5):** digeser masuk dari kiri lewat rail di lid, dikunci snap arm, keyed (gak bisa kebalik), pogo 3P (GND, VBAT, spare) dengan preload ±⅔ travel (Audit M2). Ditarik ke kiri biar gak nabrak brim.
- **Forehead clip** TPU 95A: motor + VCNL4040 dengan jendela IR.
- **Marker ArUco** `DICT_4X4_50`, ID = nomor helm (0–29), stiker vinyl matte. Atas (utama, kotak hitam ≥ 10 cm) + kiri + kanan (+ belakang/depan di produk). Kubah helm melengkung (ada rusuk tengah), jadi ukuran/bentuk final dari tes di helm asli. Opsi: pelat datar kecil di atas helm, marker 4 kelopak, atau 8 cm di 2 sisi + atas (Audit 02 C2).
- **Print:** PETG (pod, pack, saddle), TPU (clip, gasket). Produk: ASA + ventilasi (shell bisa 60–70 °C, Audit N2).

### 6.4 Daya & biaya

| | Demo (WiFi power-save off) | Shift (modem-sleep DTIM 1) |
|---|---|---|
| Arus rata-rata | ±85–105 mA | ±25–37 mA |
| Runtime 500 mAh | ±4–5 jam | ±10–17 jam (cukup 1 shift 8–10 jam) |

Angka dari datasheet, wajib diukur pakai USB meter di prototype. **Angka yang dipakai proposal: ±10 jam** (konservatif, 37 mA × derating 80%).

- **Biaya per helm:** elektronik **±Rp240 ribu** (termasuk LM66100, tanpa LED/switch) + helm SNI ±Rp100 ribu + pack cadangan ±Rp60 ribu. Yang perlu dibeli buat demo ±Rp95–130 ribu karena sebagian part udah punya.
- **Per site (one-off):** dock charger 4-bay (4× TP4056) ±Rp80 ribu per pos, mini PC ±Rp3–6 jt, AP / mesh, **kamera zona** ±Rp300–600rb per zona (demo: webcam), instalasi.
- **Charging gak di helm**, pack di-charge di dock pos K3.

## 7. Computer vision

### 7.1 Pipeline

| # | Tahap | Teknik | Catatan |
|---|---|---|---|
| 1 | Frame grabber | Thread terpisah, simpan frame terbaru aja | 720p/1080p @30 fps, target proses ≥ 15 fps. Kamera putus → reconnect + `camera_down` |
| 2 | Deteksi orang + bahaya | **Construction-Hazard-Detection (yihong1120)**, YOLO26/YOLO11, satu model. Kelas dipakai: `Person`, `NO-Hardhat`, `Hardhat`, `machinery`, `vehicle`, `Safety Cone` | **Usulan:** varian `s` kalau GPU, `n` + ONNX/OpenVINO kalau CPU. Kelas rompi/masker/tiang diabaikan |
| 3 | Tracking | ByteTrack, track_buffer ±30 frame | Orang, alat berat, kendaraan |
| 4 | Decode ArUco | OpenCV `DICT_4X4_50`, 2 pass: full frame + crop kepala (35% atas bbox) upscale 2× | ID 0–29 helm · 40–49 kalibrasi. Skala: `DICT_4X4_250` |
| 5 | Identity resolver | Voting, sticky, unik, konflik, tanpa helm (§7.2) | Bagian paling kritis |
| 6 | Zone engine | Foot point (tengah bawah bbox) ∈ zona + hysteresis (§7.3) | Zona gambar, cone, alat berat, kendaraan |
| 7 | Alert manager | Heartbeat ke helm + eskalasi + commissioning (§7.4) | |

Model: AGPL-3.0, kredit ke yihong1120. Dataset Roboflow Universe "Construction-Hazard-Detection": **CC BY 4.0** (dicek 2 Des), atribusi wajib. Kalau kelas `Person` kurang bagus, fallback YOLO COCO buat orang (**usulan**, dites Desember).

### 7.2 Identity resolver

- Marker dianggap milik orang kalau pusatnya ada di area kepala bbox (35% atas + margin). Overlap → pilih pusat kepala terdekat. Helm dijinjing di tangan = gak ke-assign → orangnya *unidentified*.
- **Voting:** identitas di-set kalau skor ≥ 2 dan ≥ 2× runner-up. **Sticky** sampai track hilang atau ≥ 3 bacaan berturut-turut bilang ID lain.
- **Unik:** 1 helm_id = 1 track aktif. Dua track klaim ID sama → yang bacaan terakhirnya paling baru menang, satunya *unidentified* + log `id_conflict`.
- **Tanpa helm:** `NO-Hardhat` overlap kepala track → track ditandai `no_helmet`.
- **State:** `identified` · `stale` (bacaan terakhir > 10 detik) · `unidentified`.

### 7.3 Zona

| Tipe | Buat bahaya | Siapa / apa yang nentuin | Bentuk |
|---|---|---|---|
| `static` | Tepi lantai terbuka, bawah perancah, galian | Petugas K3 gambar poligon di dashboard | Poligon |
| `cone` | Area yang dibatasi cone di lapangan | AI deteksi `Safety Cone`, cone berdekatan dikelompokin (**usulan:** DBSCAN), min 3 cone | Convex hull titik bawah cone + margin, posisi dihaluskan 1 detik |
| `machinery` | Radius putar excavator / loader | AI deteksi + track `machinery` | Elips di lantai, setengah lebar = `radius_scale` × **max(lebar, tinggi) bbox**, ukuran dihaluskan **median ±2 detik** per track (biar gak "napas" waktu lengan dijulurin/swing, Audit 02 M2). Posisi ikut gerak |
| `vehicle` | Lintasan / area mundur truk | AI deteksi + track `vehicle` | Sama kayak `machinery` |

- **Operator di kabin:** orang yang ≥ ±70% bbox-nya di dalam bbox `machinery`/`vehicle` diabaikan (gak masuk zona, gak dicek `no_helmet`). Threshold dari tes.
- **Keterbatasan 2D (ditulis jujur):** orang jauh di belakang mesin bisa kebaca masuk zona karena perspektif kamera miring · zona kendaraan gak tahu arah gerak / mundur. Roadmap: homography + zona melebar ke arah gerak.

- Zona = jejak di **lantai** (koordinat gambar), karena yang dicek posisi kaki. Gak ngeklaim estimasi 3D / jarak meter (homography = roadmap).
- **Hysteresis:** masuk = foot point di dalam zona 2 frame berturut-turut. Keluar = di luar zona yang diperlebar ±margin px selama 8 frame (±0,5 detik). Zona alat berat/kendaraan dipertahankan 1 detik setelah track hilang. Semua configurable.
- Bbox kepotong tepi frame / kaki ketutup → foot point low-confidence.
- Atribut zona statis: `id`, `name`, `active`, `polygon`, `schedule` (P1). Whitelist `authorized_ids` dihapus (Audit 02 M1). Aturan otomatis diatur di `site/config/rules`.
- Model salah deteksi → zona gambar tetap jalan sebagai lapisan dasar.

### 7.4 Alert, eskalasi, commissioning

- Masuk zona → bikin `aid`, langsung publish `helm/{id}/alert` (QoS 0), lalu heartbeat tiap 200 ms selama masih di zona. Keluar → stop heartbeat. Pola getar (3 detik, lalu 1 detik / 10 detik) dijalanin helm, CV cuma bilang "masih di zona".
- Di 2 zona sekaligus = tetap 1 alert, payload berisi daftar zona.
- **Commissioning:** backend publish `helm/{id}/cmd` (`test_buzz`) + `site/cv/commission`. Lulus kalau helm balas `ack` dengan `cid` **dan** CV kirim `commission_marker_ok` sebelum timeout.

| Event | Kondisi | Severity |
|---|---|---|
| `zone_enter` / `zone_exit` | Pekerja identified masuk/keluar (payload: tipe zona) | info |
| `unidentified_in_zone` | Orang berhelm di zona tanpa identitas > 1 detik | critical |
| `no_helmet_in_zone` | Orang tanpa helm di zona > 1 detik | critical |
| `helmet_off_in_zone` · `helmet_offline_in_zone` | Identified tapi helm dilepas / offline (P1) | critical |
| `dwell_long` | Di zona > N detik. **Log aja, bukan eskalasi** (biar gak jadi alat ngawasin) | warn |
| `id_conflict` | 2 track klaim ID sama | info |
| `commission_marker_ok` / `commission_marker_fail` | Hasil cek marker commissioning | info / warn |
| `camera_down` | Kamera putus (dikirim CV yang masih hidup) | critical |
| `cv_down` | **Diturunin backend** (source `system`): `site/cv/health` gak datang > 3 detik. CV yang mati gak bisa lapor sendiri | critical |
| `impact` · `fall` · `sos` (dari helm) | Benturan / jatuh / SOS. Daftar event helm di §9 | critical |

**Alert fatigue:** pola getar masuk + ulang tiap 10 detik (§6.1), operator di kabin diabaikan (§7.3), jadwal aktif zona (P1). Whitelist dihapus. Metrik pilot: alert per pekerja per jam.

### 7.5 Batas yang udah dihitung

**Jarak baca marker** (1080p, HFOV 70°, perlu ≥ ±30 px lebar kotak hitam):

| Jarak | Hitam 6 cm | Hitam 10 cm | Hitam 12 cm |
|---|---|---|---|
| 3 m | ~27 px ⚠️ | ~46 px ✅ | ~55 px ✅ |
| 4 m | ~21 px ❌ | ~34 px ✅ | ~41 px ✅ |
| 5 m | ~16 px ❌ | ~27 px ⚠️ | ~33 px ✅ |
| 8 m | ~10 px ❌ | ~17 px ❌ | ~21 px ❌ |

Demo: kamera ±3 m, marker atas kotak hitam ≥ 10 cm, crop + upscale kepala. Site beneran: **kamera zona 3–4 m** ngadep area bahaya (produk). CCTV yang ada (6–10 m) gak bisa baca marker, cuma buat eskalasi tanpa identitas. Roadmap: IMU matching.

**Latency** (target end-to-end < 500 ms):

| Tahap | Estimasi |
|---|---|
| Frame + detector + ByteTrack + ArUco + zona | ±50–180 ms |
| Debounce masuk (2 frame @15 fps) | ~70 ms |
| MQTT + WiFi (+ wake power-save) | 20–150 ms |
| Motor ERM mulai terasa | ~40 ms |
| **CV saja p95** | **≤ 250 ms** |

Kalau mepet, debounce masuk diturunin ke 1 frame. Estimasi frame di atas buat webcam USB. **Kamera IP / RTSP** nambah delay 0,3–2 detik (buffer encoder + jitter): wajib sub-stream + low-latency mode, dan diukur sebelum dipakai (Audit 02 C1).

**Akurasi model:** mAP50-95 0,48 (n) – 0,67 (x) menurut pembuatnya (validasi, bukan uji kami). Alat berat/kendaraan didemoin lewat video replay (§4).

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
| **Live** (utama) | Video beranotasi (zona gambar, area cone, radius alat berat/kendaraan beda gaya garis) · panel "di zona sekarang" (**nomor helm aja**) · feed event · banner eskalasi merah + bunyi + tombol "Tangani" (nama muncul di sini kalau helm dipairing) · bar health (fps, latency, kamera) |
| Zona | Editor poligon statis + daftar zona (aktif/nonaktif) · histori perubahan |
| Aturan | Toggle + parameter: area cone, radius alat berat, radius kendaraan, eskalasi tanpa helm |
| Helm & Pekerja | Kartu per helm: online, baterai, dipakai/tidak, self-test hari ini, status commissioning, nama pekerja (kalau dipairing) · tombol **Commissioning** · pairing helm ↔ pekerja (opsional) |
| Log | Tabel event + filter tanggal/tipe/zona. Cuma nomor helm, gak ada nama. Export CSV (P1) |

Gak boleh ada: foto wajah, galeri / snapshot pelanggaran, ranking/skor pelanggaran per pekerja, apa pun yang kesannya "rapor" pekerja.

**Model data:** `User` · `Worker` · `Helmet` (id = nomor ArUco, state terakhir) · `Pairing` (helm ↔ pekerja, opsional, aktif kalau `endAt` null, **dihapus di akhir shift**) · `Zone` + `ZoneRevision` · `Setting` (key `rules`) · `Commission` (cid, helm, buzzAckAt, markerOkAt, result; **gak ada worker**, commissioning itu per helm) · `Event` (ts, type, source, helmetId, zoneId, aid, severity, payload, handledAt/By). Time-to-ACK dihitung dari `Event` dengan `aid` sama. Skema lengkap di [[Web Stack]].

**REST** (`/api`, semua butuh session kecuali login): `auth/login|logout` · `me` · CRUD `zones` (→ publish retained) + `zones/:id/revisions` · `rules` (GET/PUT → publish retained) · `helmets` · `helmets/:id/commission` · `workers` · `pairings` · `events?from&to&type&zoneId` (gak ada filter per helm/pekerja, §11) · `events/:id/handle` · `stream` (proxy MJPEG) · `snapshot`.

**Socket.IO:** `event:new` · `escalation` · `helmet:update` · `tracks` · `zones_auto` · `health` · `zones:update` · `rules:update` · `commission:update`.

## 9. Interface contract

### MQTT

| Topic | Arah | QoS | Payload / isi |
|---|---|---|---|
| `helm/{id}/alert` | CV → helm | **0** | `{"aid":"a1b2","zones":["Z1"],"ts":...,"ttl_ms":3000}` tiap 200 ms selama di zona |
| `helm/{id}/cmd` | backend → helm | 1 | `{"type":"test_buzz","cid":"c9"}` |
| `helm/{id}/event` | helm → CV, backend | 1 | Lihat tabel event helm di bawah |
| `helm/{id}/telemetry` | helm → backend | 0 | Tegangan baterai, RSSI, tiap 5 detik |
| `helm/{id}/status` | helm/broker → CV, backend | 1, retain | `online` / `offline` (LWT, keepalive 10 detik) |
| `site/cv/event` | CV → backend | 1 | `{"type":"zone_enter","helm_id":3,"track_id":17,"zone":"Z1","zone_type":"static","aid":"a1b2","ts":...,"conf":0.82}` |
| `site/cv/tracks` | CV → backend | 0, 5 Hz | `[{"track_id":17,"helm_id":3,"id_state":"identified","no_helmet":false,"bbox":[...],"foot":[x,y],"zones":["Z1"]}]` (gak disimpan) |
| `site/cv/zones_auto` | CV → backend | 0, 5 Hz | Zona `cone` (poligon), `machinery` / `vehicle` (elips). Gak disimpan |
| `site/cv/health` | CV → backend | 0, retain, 1 Hz | `{"fps":17.2,"lat_p50_ms":120,"lat_p95_ms":210,"camera_ok":true,"zones_loaded":2}`. Backend tandai `stale` kalau > 3 detik gak ada |
| `site/cv/commission` | backend → CV | 1 | `{"cid":"c9","helm_id":3,"timeout_s":15}` |
| `site/config/zones` | backend → CV | 1, retain | Array zona statis. CV reload tiap ada pesan baru |
| `site/config/rules` | backend → CV | 1, retain | `{"cone":{...},"machinery":{...},"vehicle":{...},"no_helmet_escalation":true,"min_conf":0.4}` |

**Event helm (`helm/{id}/event`)** — satu-satunya daftar, dokumen lain link ke sini:

| `type` | Kapan | Payload | Eskalasi ke petugas K3? |
|---|---|---|---|
| `impact` | Benturan di atas threshold (benda kena helm) | `peak_g` | **Ya**, critical |
| `fall` | Free-fall → impact → diam, mulai countdown SOS 10 detik | `peak_g` | **Ya**, critical (banner "countdown") |
| `ok` | Tombol 1× setelah `impact` / selama countdown | `ref` (event yang dibatalkan) | Update eskalasi jadi "pekerja bilang OK" |
| `sos` | Countdown habis, atau tombol tahan 3 detik | `reason`: `fall_timeout` / `manual` | **Ya**, critical |
| `ack` | Tombol 1× saat alert / commissioning | `aid` atau `cid` | Gak (dicatat: time-to-ACK / commissioning) |
| `helmet_on` / `helmet_off` | Status dipakai berubah (debounce) | — | Gak sendiri. Jadi `helmet_off_in_zone` kalau digabung CV (P1) |
| `battery_low` | VBAT < 3,5 V | `vbat` | Gak (kartu helm kuning) |
| `boot` | Tiap boot (ganti pack) | `reset_reason` | Gak. `reset_reason` brownout = kemungkinan impact (P1, Audit 01 M2) |

Client ID helm = `helm-{id}`, **clean session**. ACL: helm cuma boleh publish ke `helm/{id}/event,status,telemetry` miliknya dan subscribe `helm/{id}/alert,cmd`. Cuma backend yang boleh publish `site/config/*`, `site/cv/commission`, `helm/+/cmd`. Browser gak pegang kredensial broker. Format lengkap di [[AI Design]] §5.8.

**Format zona statis:**
```json
{ "id": "Z1", "name": "Tepi lantai 3 sisi timur", "type": "static", "active": true,
  "polygon": [[412,530],[780,515],[820,700],[380,715]] }
```
Sumber kebenaran zona + aturan = DB backend (ada histori). CV stateless. Belum ada pesan retained → CV jalan tanpa zona statis, aturan pakai default, lapor `zones_loaded: 0`.

### HTTP CV (cuma diakses backend di LAN)
- `GET /stream` — MJPEG beranotasi (bbox, nomor helm, semua zona, merah kalau di zona). Live aja.
- `GET /snapshot.jpg` — 1 frame mentah buat background editor zona. Gak disimpan.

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
| Commissioning | ≤ 30 detik per helm (sekali pas masuk site). Self-test harian ≤ 5 detik, tanpa antre kamera |
| Fail-safe | Backend mati gak ngaruh ke alert. CV/kamera/helm mati → dashboard merah |
| Recovery | Backend restart → state helm dari pesan retained, zona + aturan dari DB dipublish ulang |
| Keamanan | Session httpOnly, bcrypt, Mosquitto password + ACL |

## 11. Privasi & data

- Video gak pernah disimpan, frame diproses di RAM. Tracks dan zona otomatis gak disimpan.
- **Gak ada gambar kejadian / pelanggaran yang disimpan.** Snapshot buat editor zona cuma di memori.
- Yang disimpan cuma log event (nomor helm, zona, tipe zona, waktu, durasi, time-to-ACK). Retensi 90 hari (configurable).
- CV cuma tahu nomor helm. **Pairing nama opsional**, dan nama cuma muncul di eskalasi aktif (orang yang perlu ditolong sekarang).
- **Pseudonimisasi (Audit 02 C5):** `Event` gak pernah nyimpen nama. Pairing dihapus di akhir shift, dan helm dibagi di gerbang (gak tetap per orang), jadi log lama gak bisa disambung balik ke nama. Gak ada query / laporan per pekerja.
- Data tinggal di site. Sync ke cloud (roadmap) cuma kirim log, bukan video.
- Helm gak merekam audio, video, atau lokasi presisi.
- Video evaluasi direkam dengan persetujuan, dihapus setelah evaluasi.
- Sejalan dengan UU PDP No. 27/2022 (minimisasi data, pembatasan tujuan).

## 12. Scope

| Area | P0 (Hacking Day) | P1 (kalau waktu cukup) | Roadmap |
|---|---|---|---|
| CV | 1 kamera · deteksi orang + bahaya (model yihong1120) + tracking · ArUco + identity resolver · zona gambar · area cone · radius alat berat & kendaraan (max sisi + median) · abaikan operator di kabin · alert heartbeat · eskalasi `unidentified_in_zone` + `no_helmet_in_zone` · konfirmasi marker commissioning · stream beranotasi · health | Fusion status helm → eskalasi · jadwal zona | Multi-kamera + homography (radius meter) · zona kendaraan melebar ke arah gerak · IMU matching · heatmap near-miss · inferensi edge per kamera · lisensi komersial / detector Apache-2.0 |
| Helm | Pola getar (3 detik masuk + 1 detik / 10 detik) · commissioning (`test_buzz`) · self-test harian · benturan/jatuh + countdown SOS · deteksi dipakai · tombol OK/SOS · telemetry + LWT · fast boot | Brownout reset dilaporkan sebagai kemungkinan impact (Audit M2) | PCB custom · ADXL375 · LRA · IP54 · integrasi produsen helm · alarm area per zona |
| Dashboard | Live + eskalasi · editor zona → retained · halaman Aturan · commissioning · status helm · pairing (boleh di-seed) · log | Histori revisi zona · export CSV | Role · laporan near-miss mingguan · PWA push · sync multi-site ke cloud · integrasi HSE/SSO |
| **Dihapus** | Zona dinamis beban gantung (hazard tag / open-vocab) · snapshot kejadian · cek rompi/masker | | |

**Aturan lomba:** produk fungsional cuma boleh dibangun selama Hacking Day. Kode/rakitan sebelum final = eksplorasi buat validasi angka proposal (jarak marker, latency, daya, deteksi prop), **gak dibawa sebagai barang jadi**. Commit tiap checkpoint 6 jam.

| Checkpoint | CV | Web | Helm (usulan) |
|---|---|---|---|
| 0–6 jam | Grabber + detector + ByteTrack + stream, decode ArUco, konek MQTT | Scaffold Vite + Express + Prisma + Mosquitto, MQTT ingest → DB, Socket.IO, simulator event | Rakit, firmware WiFi + MQTT + getar heartbeat |
| 6–12 jam | Identity resolver + zona statis + alert. **End-to-end pertama** | Live (stream, feed, di zona, health), status helm | Deteksi dipakai, tombol, telemetry + LWT, `test_buzz` |
| 12–18 jam | Area cone + radius alat berat/kendaraan, eskalasi (`unidentified`, `no_helmet`), commissioning, subscribe config, `/snapshot.jpg`, ukur latency | Editor zona + Aturan + publish retained, commissioning, pairing, eskalasi + bunyi | Benturan/jatuh + SOS, fast boot |
| 18–24 jam | Tuning di venue, 12 skenario tes, freeze | Integrasi penuh, log, polish, latihan demo | Uji jatuh, kalibrasi threshold |

## 13. Evaluasi

| Metrik | Target |
|---|---|
| Recall masuk zona | ≥ 95% |
| False alert jalan di pinggir zona | ≤ 1 per 10 menit |
| Alert ke helm yang benar | ≥ 98%, di skenario demo **0 salah helm** |
| ID switch saat papasan | ≤ 1 dari 20 |
| Orang tanpa marker / tanpa helm di zona → eskalasi | 100% |
| Deteksi cone / alat berat / kendaraan di skenario demo | Recall ≥ 90% (usulan) |
| Commissioning | Lulus ≤ 30 detik per helm, stiker ketuker → gagal 100% |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |
| Latency end-to-end | < 500 ms, diukur RTT/2 (helm echo `aid`) karena gak ada jam sinkron (Audit M6) |
| Fall detection | 0 miss dari 20 jatuh (1,5 m ke matras), ≤ 2 false positive dari 50 gerakan normal |
| Wear detection | 0 salah status, 5 orang beda rambut/kulit pakai-lepas 10× |
| Getaran terasa | 5/5 orang sadar < 2 detik, sambil ada noise |
| Alert per pekerja per jam | **Metrik pilot** (alert fatigue), bukan target demo |

**Skenario rekaman** (dengan persetujuan, dipakai juga sebagai replay): 1 orang masuk-keluar · **2 orang, cuma 1 masuk zona** (adegan utama demo) · papasan · marker ketutup tangan · cahaya redup · berdiri di pinggir zona · jongkok / kaki ketutup · orang tanpa helm masuk zona · helm dijinjing masuk zona · cone dipasang lalu dipindah · commissioning lulus & helm salah. **Video replay (rekaman proyek asli, dengan izin):** orang mendekat alat berat / kendaraan · orang jauh di belakang alat berat (perspektif) · operator di kabin (harus diabaikan).

## 14. Risiko teknis

| Risiko | Mitigasi |
|---|---|
| Sistem mati, helm diam, pekerja ngira aman | Health heartbeat → dashboard merah, helm offline < 15 detik. Ditulis terang-terangan: helm = lapisan tambahan, bukan pengganti rambu |
| Salah helm yang getar (marker / firmware gak cocok) | Helm + marker dirakit di pabrik. Commissioning pas helm masuk site (P0): helm N getar → kamera baca marker N → pekerja tekan tombol |
| Marker gak kebaca | Kamera zona 3–4 m, marker atas ≥ 10 cm (final dari tes di helm asli), crop + upscale, identitas sticky, eskalasi orang tak dikenal |
| ID ketuker saat papasan | ByteTrack + konfirmasi marker + aturan konflik, koreografi demo dilatih |
| Alert fatigue | Getar masuk + ulang tiap 10 detik, operator di kabin diabaikan, hysteresis, jadwal zona |
| Alat berat / kendaraan di demo | Video replay (keputusan Audit 02 M8). Tes prop RC di Desember opsional |
| Model salah deteksi cone / alat berat | Zona gambar tetap jalan, threshold confidence, evaluasi per kelas di venue |
| Brownout di power path (Audit C5) | LM66100. Ukur rail 3V3 pakai scope saat WiFi TX |
| Kontak pack goyang saat benturan (Audit M2) | Preload pogo ±⅔ travel, cek `esp_reset_reason()` tiap boot |
| I2C hang lewat kabel (Audit M3) | 100 kHz, bus recovery, GND di antara MOT− dan SDA/SCL |
| RF venue ramai 2.4 GHz (Audit M6) | Router sendiri, channel scan saat check-in |
| Lisensi model yihong1120 + Ultralytics (AGPL) | Aman buat hackathon (repo open, kredit). Produk: lisensi enterprise atau latih ulang detector Apache-2.0. Dataset CC BY 4.0 (atribusi) |

## 15. Keputusan terbuka

- [ ] Fast boot simpan BSSID vs roaming di site yang AP-nya banyak (Audit N5)
- [ ] Zona disimpan pakai koordinat ternormalisasi + `camera_id` (Audit N1)
- [x] Prop alat berat / kendaraan → video replay (2 Des, Audit 02 M8)
- [x] Lisensi dataset Roboflow → CC BY 4.0 (2 Des)
- [ ] Kelas `Person` yihong1120 cukup, atau perlu YOLO COCO buat orang
- [ ] Laptop demo ada GPU atau CPU only (varian `n` vs `s`)
- [x] Whitelist `authorized_ids` → dihapus (2 Des, Audit 02 M1)
- [ ] Tes marker di helm asli (kubah, rusuk): ukuran + bentuk final (Audit 02 C2), eksplorasi Desember
- [ ] Helm bermarker kebaca `NO-Hardhat`? 20 foto dari 3 m (Audit 02 M4). Kalau iya, pertimbangin aturan "track identified gak mungkin `no_helmet`"
- [ ] Threshold "operator di kabin" (±70% bbox di dalam mesin) dari video replay
- [ ] Trim scope web 24 jam (Audit N7): pairing di-seed, revisi zona P1, login diganti tombol "Aktifkan audio"? (commissioning + Aturan nambah beban)
- [ ] UI kit, editor zona (canvas / react-konva), file bunyi eskalasi (harus open source / public domain)
- [ ] Threshold impact, free-fall, diam, dan VCNL4040 (dari uji di prototype)
- [ ] Model ESP32, IMU, dan ukuran sel LiPo yang udah dimiliki (CAD v5 asumsi 502540)
- [ ] C1 470 µF muat di CAD v5?
- [ ] Feedback getar pendek setelah tekan tombol "OK" (bukan pola alert kedua)?
- [ ] `impact` tanpa jatuh: cukup eskalasi + tombol `ok` (sekarang), atau ikut countdown SOS 10 detik kayak `fall`? (Audit 02 M6)
- [ ] Boleh bawa pod/helm yang udah dirakit ke Hacking Day? Email panitia sekarang (Audit M7)
- [ ] **Siapa yang mulai self-test harian?** Helm gak punya jam (gak ada RTC, gak ada NTP di LAN), jadi gak tahu "boot pertama hari itu", dan ganti pack = reboot. Usulan: backend (punya jam) kirim `test_buzz` dengan `cid: "selftest"` pas helm `online` pertama kali hari itu (Audit 03 S8)
- [ ] **Kapan "akhir shift"?** Pairing dihapus di akhir shift, tapi belum ada pemicunya. Usulan: jam akhir shift di `Setting`, atau tombol "Tutup shift" di dashboard (Audit 03 S9)
