# AI Design — PRD Computer Vision (CCTV)

> Status: draft v1 (30 Nov 2026). Yang ditandai **Usulan** belum locked, perlu di-review tim.
> Terkait: [[Hardware Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Ide dan Keputusan]]

## Yang sudah locked
- CCTV + computer vision deteksi **area tidak aman** dan kasih alert kalau ada pekerja di bawahnya.
- Identifikasi pekerja: **ArUco marker** di helm (`DICT_4X4_50`, ID = nomor helm) + tracking. Matching IMU ditunda.
- Alert dikirim ke helm pekerja yang bersangkutan, **satu pola getar**.
- Boleh pakai model/API pihak ketiga, nggak perlu training dari nol.
- CV + broker jalan **lokal** di site (bukan cloud). Target end-to-end CCTV → helm getar **< 500 ms**.

---

## 1. Ringkasan

CV server lokal baca feed CCTV, deteksi orang, kenali nomor helmnya dari ArUco, cek apakah dia berdiri di zona bahaya, lalu kirim alert lewat MQTT **cuma ke helm orang itu**. Kalau ada orang di zona yang nggak bisa di-alert (marker nggak kebaca, helm dilepas, helm offline), sistem eskalasi ke petugas K3.

Yang dikerjain AI di sini: ngawasin semua zona, tiap frame, sepanjang shift 8–10 jam, dan langsung ngabarin orang yang tepat. Mandor nggak harus melototin monitor.

## 2. Kenapa AI-nya esensial (bahan bagian "Implementasi AI" proposal)

- **Tanpa CV**, zona bahaya cuma dijaga rambu, garis pembatas, dan mandor yang teriak. Nggak skala dan nggak personal.
- **Alternatif tag-based** (UWB / BLE beacon geofence) butuh anchor tambahan per area, dan cuma tahu posisi tag. Sistemnya nggak bisa "lihat" orang yang nggak bawa tag. CV bisa lihat semua orang, termasuk yang nggak pakai helm, dan biasanya CCTV-nya udah ada di site.
- **Identitas tanpa wajah.** Yang dikenali nomor helm, bukan muka. Ini inti framing "melindungi, bukan mengawasi".
- **Pekerja yang pertama tahu.** Alert pertama ke helm pekerja (getar), bukan laporan ke atasan.

## 3. User & user story

| User | Peran ke sistem AI |
|---|---|
| Pekerja | Penerima getar. Pasif, nggak perlu ngapa-ngapain |
| Petugas K3 / mandor | Gambar & aktifin zona, terima eskalasi, lihat live view |
| Manajer site | Baca log near-miss buat evaluasi K3 |

**P0 user stories:**
1. Sebagai pekerja, kalau saya masuk zona bahaya, helm saya getar dalam < 1 detik dan berhenti setelah saya keluar.
2. Sebagai pekerja, helm saya **nggak** getar kalau yang masuk zona orang lain.
3. Sebagai petugas K3, saya bisa gambar poligon zona di atas tampilan kamera, lalu nyalain/matiin.
4. Sebagai petugas K3, saya dapat notif kalau ada orang di zona yang nggak bisa di-alert lewat helm.

## 4. Scope

| Prioritas | Fitur |
|---|---|
| **P0 — wajib demo** | 1 kamera · deteksi orang + tracking · decode ArUco + asosiasi ke track · zona poligon statis (manual) · cek foot-point + hysteresis · alert heartbeat MQTT ke helm · event ke dashboard · eskalasi `unidentified_in_zone` · stream video beranotasi |
| **P1 — kalau waktu cukup** | Fusion status helm (worn / offline) → eskalasi · jadwal aktif zona · whitelist pekerja berwenang per zona · deteksi "orang tanpa helm" pakai model PPE · zona dinamis ikut *hazard tag* (ArUco ID khusus di hook/beban crane) · snapshot event dengan wajah di-blur |
| **P2 — roadmap / proposal saja** | Deteksi beban gantung / crane otomatis (open-vocabulary detector atau fine-tune) · multi-kamera + homography ke ground plane · IMU matching buat identitas · heatmap near-miss · inferensi di edge device per kamera |

## 5. Arsitektur pipeline

```
CCTV / webcam (RTSP / USB)
   │
   ▼
[1] Frame grabber ── simpan frame terbaru aja (queue size 1)
   │
   ▼
[2] Person detector (YOLO, class "person")
   │
   ▼
[3] Tracker (ByteTrack) ── track_id stabil antar-frame
   │
   ▼
[4] ArUco decoder ── full frame + crop area kepala
   │
   ▼
[5] Identity resolver ── track_id ↔ helm_id
   │
   ▼
[6] Zone engine ── foot point ∈ poligon? + hysteresis
   │
   ▼
[7] Alert manager ── state per pekerja, heartbeat, eskalasi
   │
   ├──► MQTT  helm/{id}/alert        → helm
   ├──► MQTT  site/cv/event, tracks  → dashboard
   └──► HTTP  /stream (MJPEG beranotasi), /snapshot.jpg → backend dashboard (di-proxy)
```

Status helm (`helmet_on/off`, `online/offline`) di-subscribe balik dari broker buat dipakai di [7]. Config zona di-subscribe dari `site/config/zones` (retained), yang di-publish backend dashboard (lihat [[Web Stack]]).

### 5.1 Frame grabber
- Thread terpisah, cuma nyimpen frame **terbaru**. Frame lama dibuang supaya latency nggak numpuk kalau inferensi lebih lambat dari kamera.
- Input 1280×720 atau 1920×1080 @ 30 fps. Target diproses ≥ 15 fps.
- Kamera putus → reconnect otomatis + event `camera_down`.

### 5.2 Deteksi orang
- **Usulan:** YOLOv8n / YOLO11n pretrained COCO, class 0 (person), `imgsz=640`, `conf≈0.35`.
- Naik ke varian `s` kalau laptop demo ada GPU. Kalau CPU only: export ke ONNX/OpenVINO, turunin `imgsz` ke 480.

### 5.3 Tracking
- ByteTrack (udah built-in di Ultralytics: `model.track(tracker="bytetrack.yaml")`).
- `track_buffer` ±30 frame (≈2 detik @15 fps) supaya ID tetap nempel waktu orang sempat ketutup sebentar.

### 5.4 ArUco decoder
- `cv2.aruco.ArucoDetector`, `DICT_4X4_50`, corner refinement subpixel.
- Dua pass:
  1. Full frame (murah, nangkep marker yang dekat).
  2. Crop area kepala tiap orang (35% atas bbox), di-upscale 2× kalau kecil. Membantu marker yang jauh.
- **Usulan pembagian ID:** 0–29 helm · 30–39 hazard tag (P1) · 40–49 kalibrasi.

### 5.5 Identity resolver
Tugasnya mastiin alert nyampe ke **helm yang benar**. Ini bagian paling kritis.

- **Asosiasi:** marker dianggap milik orang kalau pusat marker ada di area kepala bbox-nya (35% atas, plus margin horizontal sedikit). Kalau beberapa bbox overlap, pilih yang pusat kepalanya paling dekat.
  Efek samping yang bagus: helm yang dijinjing di tangan nggak ke-assign, jadi orangnya dianggap *unidentified*.
- **Voting per track:** tiap track nyimpen skor `{helm_id: jumlah_baca}`. Identitas di-set kalau skor ≥ 2 dan ≥ 2× runner-up. Setelah di-set, **sticky** sampai track hilang, atau ada ≥ 3 bacaan berturut-turut yang bilang ID lain.
- **Unik:** satu `helm_id` cuma boleh nempel di satu track aktif. Kalau dua track klaim ID yang sama, yang bacaan terakhirnya paling baru menang. Track satunya jadi *unidentified* + log `id_conflict`.
- **State identitas:** `identified` · `stale` (bacaan terakhir > 10 detik lalu, masih dipakai tapi ditandai) · `unidentified` (belum pernah kebaca).
- Track hilang lalu muncul lagi dengan track_id baru → identitas diset ulang di bacaan marker berikutnya. Re-link berdasarkan posisi masuk P1.

### 5.6 Zone engine
- **Zona = poligon di koordinat gambar, digambar di lantai**, yaitu jejak area di bawah bahaya (bawah beban crane, bawah perancah, tepi lantai terbuka). Yang digambar **bukan** benda bahayanya, karena pengecekannya pakai posisi kaki.
- **Foot point** = titik tengah bawah bbox. Kalau bbox kepotong tepi frame, foot point dianggap low-confidence.
- **Hysteresis** biar nggak kedip-kedip di pinggir zona:
  - Masuk: foot point di dalam poligon selama **N_in = 2 frame** berturut-turut (≈70–130 ms).
  - Keluar: foot point di luar poligon yang **diperlebar ±margin px** selama **N_out = 8 frame** (≈0,5 detik).
  - Semua angka configurable, di-tuning di lokasi demo.
- **Atribut zona:** `id`, `name`, `polygon`, `active`, `type` (`static` / `dynamic`), `schedule` (P1), `authorized_ids` (P1).
- **Zona dinamis (P1):** hazard tag (ArUco 30–39) ditempel di hook / beban. Zona = lingkaran radius r di bawah posisi tag. Beban pindah, zonanya ikut. Versi tanpa tag (deteksi beban gantung pakai model) masuk P2.

### 5.7 Alert manager
**Model alert (usulan, ikut Hardware Design 30 Nov):**
- Pekerja masuk zona → buat `aid` baru, langsung publish `helm/{id}/alert`, lalu **heartbeat tiap 200 ms** selama masih di zona.
- Helm getar selama heartbeat datang. Helm stop sendiri kalau > 1 detik nggak ada pesan, jadi nggak bakal getar terus kalau pesan "stop" hilang.
- Keluar zona → stop heartbeat (opsional kirim `stop` eksplisit).
- Pekerja di 2 zona sekaligus tetap 1 alert (polanya cuma satu), payload berisi daftar zona.
- ACK dari tombol helm **cuma dicatat** buat metrik time-to-ACK, nggak matiin getar selama masih di zona.

**Eskalasi ke dashboard** (`site/cv/event`):

| Event | Kondisi | Ke |
|---|---|---|
| `zone_enter` / `zone_exit` | Pekerja identified masuk/keluar zona | Log + feed |
| `unidentified_in_zone` | Orang di zona tanpa identitas > 1 detik | Petugas K3 (+ alarm area, P1) |
| `helmet_off_in_zone` | Identified, tapi helm lapor `helmet_off` (P1) | Petugas K3 |
| `helmet_offline_in_zone` | Identified, tapi helm `offline` (P1) | Petugas K3 |
| `dwell_long` | Di zona > N detik | Petugas K3 |
| `id_conflict` | 2 track klaim ID sama | Log |
| `camera_down` / `cv_down` | Kamera putus / CV health mati | Petugas K3, dashboard merah |

**Alert fatigue:** pekerja yang memang tugasnya di zona (rigger, signalman) bakal digetarin terus. Usulan P1: `authorized_ids` per zona. Yang ada di whitelist nggak digetarin, tapi tetap dicatat.

### 5.8 Interface (kontrak buat helm & dashboard)

Dashboard: backend Express subscribe MQTT, browser gak pernah ngomong langsung ke CV atau broker. Detail di [[Web Stack]].

**MQTT**

| Topic | Arah | QoS | Payload |
|---|---|---|---|
| `helm/{id}/alert` | CV → helm | 1 | `{"aid":"a1b2","zones":["Z1"],"ts":1767225600123,"ttl_ms":1000}` |
| `site/cv/event` | CV → dashboard | 1 | `{"type":"zone_enter","helm_id":3,"track_id":17,"zone":"Z1","aid":"a1b2","ts":...,"conf":0.82}` |
| `site/cv/tracks` | CV → dashboard | 0, 5 Hz | `[{"track_id":17,"helm_id":3,"id_state":"identified","bbox":[x1,y1,x2,y2],"foot":[x,y],"zones":["Z1"]}]` |
| `site/cv/health` | CV → dashboard | 0, retain, 1 Hz | `{"fps":17.2,"lat_p50_ms":120,"lat_p95_ms":210,"camera_ok":true,"zones_loaded":2}` |
| `helm/+/event`, `helm/+/status` | helm → CV | — | Di-subscribe buat fusion status helm |
| `site/config/zones` | backend dashboard → CV | 1, retain | Array zona (format di bawah). CV reload zona tiap ada pesan baru; pas CV start langsung dapat config terakhir |

**Zona:** sumber kebenarannya DB backend dashboard (ada histori perubahan). CV gak nyimpen zona sendiri. Kalau belum ada pesan retained, CV jalan tanpa zona dan lapor `zones_loaded: 0` di `site/cv/health`.

**HTTP (CV server, cuma diakses backend dashboard di LAN)**
- `GET /stream` — MJPEG beranotasi (bbox, ID helm, zona, warna merah kalau di zona).
- `GET /snapshot.jpg` — 1 frame mentah tanpa anotasi, buat background editor zona.

Format satu zona (isi `site/config/zones` = array dari ini):

```json
{
  "id": "Z1",
  "name": "Bawah crane tower",
  "type": "static",
  "active": true,
  "polygon": [[412, 530], [780, 515], [820, 700], [380, 715]],
  "authorized_ids": []
}
```

## 6. Non-functional requirements

| Aspek | Target |
|---|---|
| Latency CV (frame ditangkap → MQTT publish) | p95 ≤ 250 ms |
| Latency end-to-end (→ helm getar) | < 500 ms (ikut Hardware Design) |
| Throughput | ≥ 15 fps di 720p, laptop demo |
| Konektivitas | Full offline di LAN, nggak butuh internet |
| Fail-safe | CV / kamera mati → dashboard merah lewat `site/cv/health`. Diamnya helm ≠ aman |
| Privasi | Tanpa face recognition. Frame cuma diproses di RAM, nggak ada rekaman terus-menerus. Yang disimpan cuma log event. Snapshot event default off (P1: wajah di-blur) |
| Lisensi | Ultralytics = AGPL-3.0. Aman buat hackathon (repo open source). Buat produk komersial perlu lisensi enterprise atau ganti ke detector Apache-2.0 (mis. YOLOX, RT-DETR). Bisa jadi poin di Cost Structure |

## 7. Cek kelayakan: ukuran marker vs jarak kamera

Ini risiko teknis terbesar, jadi perlu dihitung sekarang.

Marker 4×4 = 6×6 sel (termasuk border hitam). **Rule of thumb: perlu ±5 px per sel, jadi ≥ 30 px lebar kotak hitam.** Di bawah ±20 px biasanya mulai sering gagal, apalagi kalau ada motion blur. Angka ini harus divalidasi pakai kamera yang dipakai demo.

Spec sheet sekarang: 8×8 cm **termasuk border putih**, jadi kotak hitamnya cuma ±6 cm.

Estimasi lebar marker dalam pixel (kamera 1080p, HFOV 70°, marker menghadap kamera):

| Jarak kamera | Hitam 6 cm (spec sekarang) | Hitam 10 cm | Hitam 12 cm |
|---|---|---|---|
| 3 m | ~27 px ⚠️ | ~46 px ✅ | ~55 px ✅ |
| 4 m | ~21 px ❌ | ~34 px ✅ | ~41 px ✅ |
| 5 m | ~16 px ❌ | ~27 px ⚠️ | ~33 px ✅ |
| 8 m (CCTV beneran) | ~10 px ❌ | ~17 px ❌ | ~21 px ❌ |

`px ≈ ukuran_marker × 1920 / (2 × jarak × tan 35°)`. Di 720p, kalikan 2/3. Kalau kamera lihat dari sudut miring, kalikan lagi dengan cos(sudut), dan lengkung helm bikin lebih jelek lagi.

**Kesimpulan:**
- Marker 8 cm sekarang cuma reliable sampai ±3 m di 1080p. Target spec sheet (3–5 m, sudut 45°) **nggak kecapai** dengan ukuran ini.
- **Usulan demo:** kamera di ketinggian ±3 m, marker atas dengan kotak hitam ≥ 10 cm (cek dulu muat nggak di puncak helm), kamera 1080p, dan pakai crop + upscale kepala.
- **Buat proposal:** jujur bilang marker punya batas jarak. Di site beneran (CCTV 6–10 m) solusinya kamera tele per zona / resolusi lebih tinggi, atau identitas digabung IMU matching (roadmap). Juri lebih suka keterbatasan yang udah dihitung daripada klaim kosong.

## 8. Latency budget (sisi CV)

| Tahap | Estimasi |
|---|---|
| Nunggu + decode frame | 10–45 ms |
| YOLO-n @640 | ~15 ms (GPU) / 40–80 ms (CPU) |
| ByteTrack | < 5 ms |
| ArUco (full + crop kepala) | 10–25 ms |
| Zone + alert logic | < 2 ms |
| Debounce masuk (N_in = 2 @15 fps) | ~70 ms |
| MQTT publish | < 10 ms |
| **Total** | **±120–240 ms** |

Masih muat di budget Hardware Design (CV 100–250 ms, sisanya buat WiFi + motor). Kalau mepet, N_in diturunin ke 1 dan hysteresis ditaruh di sisi keluar aja.

## 9. Evaluasi & test plan

**Metrik:**

| Metrik | Target |
|---|---|
| Recall masuk zona (kejadian masuk yang ketangkep) | ≥ 95% |
| False alert (jalan normal di pinggir zona) | ≤ 1 per 10 menit |
| Alert ke helm yang benar | ≥ 98%. Di skenario demo: **0 salah helm** |
| ID switch waktu 2 orang papasan | ≤ 1 dari 20 papasan |
| Orang tanpa marker di zona → eskalasi | 100% |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |
| Read rate marker per jarak & sudut | Tabel hasil, buat ngisi bagian 7 dengan angka asli |

**Skenario (rekam video sendiri, dengan persetujuan yang direkam):**
1. 1 orang jalan masuk lalu keluar zona.
2. **2 orang, cuma 1 yang masuk zona** (ini adegan utama demo).
3. 2 orang papasan / tukeran posisi (tes ID swap).
4. Marker ketutup tangan / kupluk.
5. Cahaya redup / backlight.
6. Berdiri persis di pinggir zona (tes kedip).
7. Orang jongkok / kaki ketutup barang.
8. Orang tanpa helm masuk zona.
9. Helm dijinjing di tangan masuk zona (harusnya *unidentified* + eskalasi).

Video rekaman dipakai juga sebagai "kamera palsu" (replay) biar tes bisa diulang. Tiap frame log timestamp per tahap buat ngukur latency.

## 10. Rencana data (bahan bagian proposal)

- **MVP tanpa training:** pakai model pretrained COCO buat deteksi orang. ArUco itu algoritma deterministik, nggak butuh data.
- **Data evaluasi:** video rekaman sendiri di kampus / mock site, dengan persetujuan peserta. Dihapus setelah evaluasi, nggak dipublikasikan.
- **Fine-tune opsional (P1/P2):** dataset hard-hat yang open, misalnya SHWD (Safety Helmet Wearing Dataset) atau dataset hard hat di Roboflow Universe. **Lisensinya dicek dulu** sebelum dipakai (aturan lomba: aset harus open source / public domain).
- **Data produksi:** cuma log event (`helm_id`, zona, waktu, durasi, time-to-ACK), bukan video. Dipakai buat statistik near-miss dan bahan toolbox meeting K3.

## 11. Rencana build Hacking Day (24 jam)

Produk fungsional cuma boleh dibangun selama sesi. Kode sebelum final = eksplorasi buat ngisi angka di proposal (validasi ukuran marker, latency), **nggak dibawa sebagai produk jadi**.

| Checkpoint | Target commit |
|---|---|
| 0–6 jam | Frame grabber + YOLO + ByteTrack + stream beranotasi. Decode ArUco. Konek MQTT |
| 6–12 jam | Identity resolver + zone engine (zona dari JSON) + alert ke helm. **End-to-end pertama dengan helm** |
| 12–18 jam | Eskalasi, event ke dashboard, subscribe `site/config/zones` + `/snapshot.jpg`, health + ukur latency |
| 18–24 jam | Tuning threshold di lokasi demo, jalanin 9 skenario tes, rekam video demo, freeze |

## 12. Risiko & mitigasi

| Risiko | Mitigasi |
|---|---|
| Marker nggak kebaca (jarak, sudut, blur) | Marker lebih besar, kamera lebih rendah, crop + upscale kepala, identitas sticky dari tracking. Roadmap: IMU matching |
| ID ketuker waktu papasan | ByteTrack + konfirmasi ulang marker + aturan sticky/konflik. Koreografi demo dilatih |
| Alert palsu → pekerja cuek (alert fatigue) | Hysteresis, whitelist pekerja berwenang, jadwal zona |
| Foot point salah karena kaki ketutup | Tandai low-confidence. P2: estimasi dari posisi kepala + tinggi rata-rata |
| Poligon 2D ≠ "di bawah" yang sebenarnya | Zona digambar di lantai, kamera dipasang cukup tinggi / agak top-down. P2: homography ground plane |
| Laptop kelambatan | Model `n`, `imgsz` 480, ONNX/OpenVINO |
| Cahaya venue ITB beda | Tuning di lokasi jam 18–24 |
| CV mati diam-diam | `site/cv/health` heartbeat, dashboard merah |

## 13. Keputusan terbuka

- [ ] **Model alert:** heartbeat 200 ms + timeout 1 detik (Hardware Design 30 Nov) vs `aid` + tunggu ACK + ulang 3× + `no_ack` (Spec Sheet). Usulan: heartbeat + `aid`. ACK cuma dicatat, nggak matiin getar.
- [ ] **Nama topic:** `helm/{id}/*` (Spec Sheet) vs `helmet/01/*` (Hardware Design). Usulan: `helm/{id}/*`. [[Web Stack]] udah pakai `helm/{id}/*`.
- [ ] **Demo 1 atau 2 helm?** (Hardware Design bilang 1, Spec Sheet bilang 2.) Adegan "cuma helm yang benar yang getar" butuh 2 orang. Kalau budget cuma 1 helm elektronik, orang kedua cukup pakai helm biasa + stiker marker. CV tetap kelihatan milih orang yang benar.
- [ ] Ukuran marker atas (8 cm vs ≥ 12 cm total) + tinggi kamera demo. Lihat bagian 7.
- [ ] Laptop demo ada GPU atau CPU only?
- [ ] Zona dinamis (hazard tag) masuk P0 atau P1?
- [ ] Perlu whitelist pekerja berwenang per zona?
- [ ] Ultralytics (AGPL) atau detector Apache-2.0?

## Catatan
