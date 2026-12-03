# Audit 01 — Arsitektur Sistem

> 1 Des 2026 · Scope: hardware → electrical → firmware/protokol → AI → web, dari dokumen desain (belum ada kode).
> Sumber yang di-review: [[Ide dan Keputusan]], [[Hardware Design]], [[Electrical Design]], `HelpMet-Schematics.png` (rev 0.1), [[AI Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Hackvidia Guidebook]] (bobot nilai).
> Index: [[Audit Index]]

## Verdict
Arsitekturnya solid buat level hackathon: jalur alert dipisah dari dashboard, lokal/offline, privacy by design. Titik lemahnya ada di **fail-silent**, **provisioning identitas**, **spec yang beda-beda antar dokumen**, **cerita AI yang tipis**, dan beberapa masalah elektrikal yang bakal ketemu pas testing.

---

## 🔴 Critical

- [x] **C1. Helm diam = "aman" di kepala pekerja, padahal bisa aja rusak** · *system / HW* · **Ditolak (1 Des):** tetap 1 pola getar. Kompensasi: health heartbeat + dashboard merah + ditulis terang-terangan di proposal (PRD §8)
  CV crash, WiFi putus, marker gak kebaca, baterai habis, atau lagi ganti pack: helm diam. Dashboard memang merah, tapi **pekerja** gak dapat sinyal apa-apa. Lama-lama pekerja lebih percaya helm daripada rambu (automation complacency). Keputusan locked "1 pola getar + no LED" bikin makin parah: gak ada cara bilang "kamu lagi gak dilindungi". **Countdown SOS** (10 detik buat batal) juga gak keliatan sama pekerja.
  **Fix:** tetap 1 pola **bahaya**, tambah 1 pola **sistem** (mis. 2× getar pendek = link putus / CV down / SOS pending). Helm subscribe `site/cv/health`, kalau > 3 detik gak ada → getar pola sistem. Gak ngelanggar "satu pola alert".

- [x] **C2. Salah helm: ID firmware ↔ stiker ArUco ↔ pairing** · *HW + AI + web* · **Diterima (1 Des):** commissioning awal shift jadi P0 di final (AI Design §5.7, Web Stack, Hardware Design)
  ID helm ada di 3 tempat (firmware/NVS, stiker, tabel `Pairing`). Kalau gak cocok (stiker ketuker, flash ID salah), CV bener lihat helm #3 di zona tapi yang getar helm #5, dan gak ada yang sadar. Ini failure paling bahaya: orang yang terancam gak di-alert sama sekali.
  **Fix:** **commissioning check** tiap awal shift. Dashboard kirim "test buzz" ke helm N, kamera harus baca marker N, pekerja tekan tombol buat konfirmasi. Loop marker = firmware = orang jadi tertutup. Bagus juga buat adegan demo.

- [x] **C3. Cerita AI tipis buat bobot 20% + 20%** · *AI* · **Diterima, versi lain (1 Des):** bukan zona crane, tapi deteksi bahaya pakai model Construction-Hazard-Detection (yihong1120): area cone, radius alat berat, radius kendaraan, orang tanpa helm, semua P0. Pembeda: alert ke helm pekerja
  Di P0, "zona tidak aman" = poligon yang **digambar manual**. AI-nya cuma YOLO pretrained buat deteksi orang, ArUco itu deterministik. Juri bisa bilang: *"ini geofencing pakai kamera dong?"* Bahayanya sendiri (beban gantung, tepi terbuka) baru dideteksi AI di P1/P2.
  **Fix:** pilih 1 hero: zona dinamis dari hazard yang dideteksi AI (hook/beban crane pakai open-vocab detector, mis. YOLO-World / Grounding DINO), deteksi PPE "orang tanpa helm" sebagai layer tambahan, atau risk scoring (dwell × jenis bahaya × jarak). Minimal satu masuk P0-lite.

- [x] **C4. Spec beda-beda di 4 dokumen** · *semua layer · kena "Konsistensi Karya" 10% + koordinasi tim* · **Diselesaikan (1 Des):** semua dokumen disamain ke PRD Proposal v2. Kontrak MQTT ada di AI Design §5.8 (gak bikin note terpisah). Hasil: topic `helm/{id}/*` · heartbeat + `aid` QoS 0 · demo 1 elektronik + 1 bermarker · motor + IR di dahi · tanpa LED/switch · CAD v5 · bulk cap 220 µF (470 kalau muat) · tombol 1× ACK, tahan 3 detik SOS · BOM ±Rp240rb · backend Express. Rate IMU, threshold impact, diam setelah jatuh: ikut M4, divalidasi di breadboard

  | Item | Spec Sheet | Hardware / Electrical Design |
  |---|---|---|
  | Topic | `helm/{id}/*` | `helmet/01/*` |
  | Model alert | `aid` + ACK + ulang 3× + `no_ack` | heartbeat 200 ms + timeout 1 detik |
  | Helm demo | 2 | 1 |
  | Posisi motor + IR | dahi | tengkuk (headband) |
  | LED / slide switch | ada | di-drop |
  | Rate IMU | 100 Hz | ≥ 400 Hz |
  | Threshold impact | > 3 g | 8–10 g |
  | Diam setelah jatuh | 2 detik | 5 detik |
  | Pack | JST (MVP) / slide rail v5 | pogo + snap (v0.2) |
  | Bulk cap | 470 µF | 220 µF |
  | Tombol | singkat = ACK, tahan 3 detik = SOS | tahan 3 detik = **power off**, 3× = SOS |
  | BOM | Rp236rb | < Rp150rb |
  | Backend | "Node/Laravel" | Express (locked) |

  **Fix:** satu note **Interface Contract** (topic, payload, model alert, mapping tombol), dokumen lain nge-link ke situ. Proposal + Lean Canvas harus ikut konsisten sebelum 6 Des.

- [ ] **C5. Power path: brownout jauh di atas 3.4 V** · *electrical* · **Sebagian (1 Des):** LM66100 masuk BOM + Electrical Design rev 0.2. Schematic belum di-generate ulang, rail 3V3 belum diukur
  VBAT → B5819W (±0.35–0.4 V di peak TX ±350 mA) → ME6211 (dropout naik ke ±0.2–0.3 V di peak). Di VBAT 3.6 V, rail 3V3 bisa turun ke ±2.95 V pas burst TX, di bawah minimum C3 (3.0 V) dan dekat brownout. Hitungan "aman sampai 3.4 V" pakai drop di arus kecil. **Realistisnya ±30–40% kapasitas pack kebuang.** C1 ada di sisi VBAT, jadi gak nolong drop diode + LDO.
  **Fix:** balikin **LM66100** (ideal diode, ±28 mV drop di 350 mA, SC-70). Dulu ke-drop bareng supercap, padahal fungsinya beda. Alternatif: hapus diode, jangan pernah colok USB pas pack kepasang (kasih label). Ukur rail 3V3 pakai scope pas WiFi TX.

- [x] **C6. Alert basi pas reconnect** · *firmware / protokol* · **Diterima (1 Des):** alert QoS 0 + clean session di semua dokumen
  Heartbeat QoS 1 + persistent session (Hardware Design). Pas helm offline (ganti pack, WiFi putus), broker **numpuk** heartbeat, terus dimuntahin pas reconnect → helm getar buat kejadian yang udah lewat. `ttl_ms` + `ts` gak bisa nyaring karena ESP32 gak punya jam yang sinkron (gak ada internet = gak ada NTP).
  **Fix:** topic alert **QoS 0 + clean session**. Heartbeat itu idempotent dan time-sensitive, retransmit malah bahaya. QoS 1 cuma buat event uplink. Kalau mau validasi `ts`, jalanin NTP server lokal di laptop.

## 🟠 Major

- [x] **M1. Tombol: "tahan 3 detik" = power off (satu dokumen) vs SOS (dokumen lain).** Pekerja panik nahan tombol → helm malah **mati**. · **Diterima (1 Des):** tahan 3 detik = SOS, power off = cabut pack, gak ada switch
  **Fix:** power off jangan di tombol (cabut pack = mati), atau tahan 10 detik + konfirmasi getar. Tombol di belakang kepala juga susah dicari pakai sarung tangan dan gampang kepencet pas nyender tembok, jadi perlu ring pelindung (CAD v5 udah ada).

- [ ] **M2. Kontak pack goyang pas benturan.** Pogo preload 0.6 mm + snap arm kena hentakan dari impact yang mau dideteksi → brownout → reset → event impact hilang. 220 µF cuma nahan ±1 ms di 100 mA.
  **Fix:** preload pogo dinaikin (±⅔ travel), pack dikunci proper, dan tiap boot cek `esp_reset_reason()`: brownout reset = laporkan sebagai "kemungkinan impact".

- [ ] **M3. I2C ke sensor IR lewat kabel copotan 35–50 cm, satu bus sama IMU.** JST lepas pas transaksi → SDA bisa nyangkut LOW → bus hang → **deteksi impact ikut mati**. Plus PWM motor 20 kHz di kabel yang sama.
  **Fix:** firmware pakai bus recovery (9 pulsa SCL + timeout), I2C 100 kHz, GND di antara MOT− dan SDA/SCL. Catatan: C3 cuma punya 1 hardware I2C.

- [ ] **M4. Batasan MPU6050.** Free-fall interrupt (FF_THR/FF_DUR) gak ada di register map revisi baru, jadi jangan andelin GPIO1 buat free-fall; hitung di firmware dari FIFO. 100 Hz kelewat peak impact (pulsanya cuma beberapa ms), jadi pakai ≥ 1 kHz + DLPF ±260 Hz. ±16 g mentok, gak bisa bedain ketuk vs bata (oke buat demo, ADXL375 udah di spec produk). Free-fall cuma nangkep **jatuh dari ketinggian**, bukan kesandung. Framing aja gitu, toh jatuh dari ketinggian itu masalah utama di konstruksi.

- [x] **M5. Pekerja paling berisiko dapat respon paling lambat.** · **Ditunda (1 Des):** alarm area = roadmap. Final: `no_helmet_in_zone` / `unidentified_in_zone` → eskalasi petugas K3. Orang tanpa helm/marker → `unidentified_in_zone` → petugas K3 di pos. Kelamaan buat nyelamatin orang.
  **Fix:** **alarm area** (ESP32 + buzzer/strobo per zona, subscribe MQTT) naik ke P0. ±Rp50rb, nutup celah ini.

- [ ] **M6. Single point of failure + RF di venue.** CV + broker + backend di 1 laptop. Venue ITB bakal penuh 2.4 GHz dari ratusan hotspot (C3 cuma 2.4 GHz). Budget < 500 ms belum ngitung retransmit WiFi di lingkungan ramai.
  **Fix:** channel scan pas check-in. Ukur latency pakai RTT/2 (helm echo `aid`) biar gak butuh clock sync. Rencana ukur "publish → motor ON" sekarang ngandelin jam yang sinkron, padahal gak ada.

- [ ] **M7. Aturan hardware pre-built belum dikonfirmasi.** Pertanyaannya diparkir sampai Technical Meeting (Jan), padahal print 3D, CAD, dan perfboard dibikin sekarang.
  **Fix:** email panitia **sekarang**. Kalau jawabannya "gak boleh", rencana Hacking Day harus masukin waktu rakit.

## 🟡 Minor

- [ ] **N1. Zona disimpan di koordinat pixel.** Kamera kesenggol / resolusi ganti → semua poligon meleset. **Fix:** simpan koordinat ternormalisasi + `camera_id` + snapshot referensi, kasih warning kalau kamera geser (feature match ke referensi).
- [ ] **N2. Panas.** LiPo ada di lapisan paling luar, kena matahari. Shell helm di proyek Indonesia bisa 60–70 °C, udah di batas discharge LiPo. PETG mulai lembek ±80 °C. Cukup 1 kalimat di proposal (produk: ASA + celah ventilasi).
- [ ] **N3. VHB di shell HDPE** (low surface energy) gak nempel tanpa primer (3M 94). Nambah 55–65 g ke helm bersertifikat juga bisa ditanya soal SNI/EN397. **Fix:** roadmap produk bilang "integrasi dengan OEM helm / suspensi".
- [x] **N4. `DICT_4X4_50`** = maksimal 30 helm per site. Oke buat MVP, tapi bilang di proposal kalau skala butuh dictionary lebih besar (berarti marker lebih besar juga). · **Beres 2 Des lewat Audit 02 C4:** `DICT_4X4_250` ukuran fisik sama (koreksi: marker gak perlu lebih besar), salah baca ditahan voting + commissioning
- [ ] **N5. Simpan BSSID** buat fast boot bikin roaming gak jalan di site yang AP-nya banyak.
- [x] **N6. Framing latency.** (Beres: [[PRD Proposal]] §5 + §8, [[PRD Produk]] §3 "pencegahan, bukan menghindar") 500 ms cukup buat nyegah orang jalan masuk ke line of fire, tapi gak bisa bikin pekerja menghindar dari benda jatuh (jatuh dari 5 m ±1 detik). Pitch sebagai **pencegahan**, bukan menghindar, sebelum juri yang nanya.
- [ ] **N7. Scope web buat 24 jam berat:** Docker + Prisma + auth + revisi zona + pairing + editor canvas, sambil HW dan CV juga dibangun. **Fix:** pairing di-seed, revisi P1, login ganti tombol "Aktifkan audio".

---

## ✅ Yang udah bagus

**Arsitektur**
- **Jalur alert gak lewat backend.** CV → Mosquitto → helm tetap jalan walau dashboard mati. Pemisahan yang bener.
- **Heartbeat + timeout di helm.** Pesan "stop" hilang gak bikin helm getar selamanya. Fail-safe thinking yang proper.
- **Full lokal/offline**, broker di site, bisa demo "cabut internet tetap jalan".
- **Satu sumber kebenaran zona** (DB → MQTT retained). CV stateless, restart langsung dapat config terakhir.
- Browser gak pegang kredensial broker, Mosquitto pakai ACL per helm.

**Privasi / kesesuaian tema**
- Tanpa face recognition, CV cuma kenal nomor helm, nama cuma di DB backend, video gak pernah disimpan. "Melindungi, bukan mengawasi" kebukti di arsitektur, bukan cuma di copy.

**Desain AI (walau masih perlu refinement)**
- **Hitungan ArUco pixel vs jarak** jarang ada di hackathon, dan jadi batasan jujur yang bisa dibela pas Q&A.
- Identity resolver dipikirin matang: voting, sticky, unik, konflik, helm dijinjing = *unidentified*.
- Hysteresis asimetris, grabber cuma frame terbaru, latency budget per tahap, 9 skenario tes dengan target, sadar lisensi AGPL.

**Hardware / electrical**
- Motor di headband, bukan di shell: insight haptic yang bener. Shell gak dibor, sadar SNI.
- Detail bagus: D1 ngelindungin LiPo pas flashing, duty motor = 3.0/VBAT biar getaran konsisten, motor dari VBAT bukan LDO, flyback + gate pull-down, hindarin strapping pin, pin wake deep sleep benar (C3 GPIO0–5), pack keyed.
- IR baca "gak dipakai" langsung setelah jatuh = bedain helm jatuh vs orang jatuh. Pinter.
- **Pemisahan demo vs produk** (ADXL375, DRV2605L, fuel gauge, TVS, IP54) nunjukin kematangan engineering ke juri.

**Proses**
- Checkpoint 6 jam per layer, simulator web biar gak nunggu CV/HW, test plan dengan target yang bisa diukur.

---

## Prioritas sebelum 6 Des (preliminary)
- [x] 1. Sinkronin spec sheet + proposal (C4). Kontrak di AI Design §5.8 · 1 Des
- [x] 2. Pilih **AI hero feature** (C3): deteksi bahaya yihong1120 + alert ke helm · 1 Des
- [x] 3. Pola getar sistem ditolak, alarm area roadmap. "Diam ≠ aman" tetap ditulis terang-terangan di proposal (C1, M5) · 1 Des
- [x] 4. **Commissioning check** masuk flow + wireframe + build final (C2) · 1 Des
- [ ] 5. Email panitia soal aturan hardware (M7)
- [x] 6. Tulis ulang [[Draft Proposal]] ngikutin [[PRD Proposal]] v2 · 2 Des (lihat [[Audit 02 - Produk, Bisnis & Konsistensi]] C6)

Fix elektrikal (C5, C6, M2–M4) bisa nunggu breadboard, tapi LM66100 masukin BOM dari sekarang.
