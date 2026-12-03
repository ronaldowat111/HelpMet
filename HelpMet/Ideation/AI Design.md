# AI Design — PRD Computer Vision (CCTV)

> Status: v3 (2 Des 2026), disinkronin ke [[PRD Produk]] v3 (sumber kebenaran spec + interface contract) dan [[PRD Proposal]] v3 (dicek 3 Des, [[Audit 03 - Sinkronisasi PRD]]). Yang ditandai **Usulan** belum locked.
> Terkait: [[Hardware Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Ide dan Keputusan]]
> **v3 (2 Des, Audit 02):** kamera zona khusus 3–4 m (CCTV yang ada opsional) · alat berat/kendaraan didemoin lewat video replay · radius alat berat dari max(w,h) bbox + median · operator di kabin diabaikan · whitelist dihapus · timeout heartbeat 3 detik, pola getar diurus helm · commissioning pas helm masuk site · dataset CC BY 4.0.
> **v2:** zona dinamis crane (hazard tag / open-vocab) dihapus. Deteksi bahaya pakai model [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120). Alert QoS 0. Commissioning P0. Snapshot event dihapus.

## Yang sudah locked
- **Kamera zona khusus** (3–4 m, ngadep area bahaya) + computer vision deteksi **area tidak aman** dan kasih alert kalau ada pekerja di dalamnya. CCTV yang ada opsional (marker gak kebaca dari 6–10 m, jadi cuma eskalasi tanpa identitas).
- **Satu model** Construction-Hazard-Detection (yihong1120, AGPL-3.0, dataset CC BY 4.0) buat deteksi orang + bahaya. Gak ada training.
- Aturan bahaya di final (semua P0): **zona gambar** · **area cone** · **dekat alat berat** · **dekat kendaraan** → helm getar. **Orang tanpa helm** di zona → eskalasi. Demo: alat berat + kendaraan lewat **video replay**, sisanya live.
- Identifikasi pekerja: **ArUco marker** di helm (`DICT_4X4_50`, ID = nomor helm) + tracking. Matching IMU ditunda.
- Alert dikirim ke helm pekerja yang bersangkutan, **satu pola getar**. Heartbeat 200 ms + `aid`, **QoS 0**.
- **Commissioning pas helm masuk site** (P0): CV konfirmasi marker N kebaca. Harian cukup self-test di helm (gak lewat CV).
- CV + broker jalan **lokal** di site (bukan cloud). Target end-to-end CCTV → helm getar **< 500 ms**.
- **Gak ada gambar yang disimpan**, termasuk snapshot kejadian.

---

## 1. Ringkasan

CV server lokal baca feed kamera zona, deteksi orang dan bahaya (alat berat, kendaraan, safety cone), kenali nomor helm tiap orang dari ArUco, cek apakah dia ada di zona bahaya, lalu kirim alert lewat MQTT **cuma ke helm orang itu**. Kalau ada orang di zona yang nggak bisa di-alert (tanpa helm, marker nggak kebaca, helm dilepas, helm offline), sistem eskalasi ke petugas K3.

Persepsinya (deteksi bahaya) sama kayak sistem AI CCTV K3 yang udah ada, termasuk proyek yihong1120 yang modelnya kami pakai. Bedanya: sistem itu lapor ke manajemen dan nyimpen gambar pelanggaran, HelpMet **ngasih tahu pekerjanya langsung** lewat helm dan gak nyimpen gambar.

## 2. Kenapa AI-nya esensial (bahan bagian "Implementasi AI" proposal)

- **AI melihat bahaya, bukan cuma orang.** Alat berat dan kendaraan bergerak, area cone dipindah-pindah. Zona yang ngikutin bahaya kayak gini gak mungkin digambar ulang manual terus-terusan.
- **Tanpa CV**, zona bahaya cuma dijaga rambu, cone, dan mandor yang teriak. Nggak skala dan nggak personal.
- **Alternatif tag-based** (UWB / BLE beacon geofence) butuh anchor tambahan per area, dan cuma tahu posisi tag. Sistemnya nggak bisa "lihat" orang yang nggak bawa tag. CV bisa lihat semua orang, termasuk yang nggak pakai helm. Kamera zona murah (±Rp300–600rb), CCTV yang udah ada bisa nambah cakupan buat eskalasi tanpa identitas.
- **Identitas tanpa wajah.** Yang dikenali nomor helm, bukan muka. Ini inti framing "melindungi, bukan mengawasi".
- **Pekerja yang pertama tahu.** Alert pertama ke helm pekerja (getar), bukan laporan ke atasan.

## 3. User & user story

| User | Peran ke sistem AI |
|---|---|
| Pekerja | Penerima getar. Pasif, nggak perlu ngapa-ngapain (kecuali tekan tombol pas commissioning) |
| Petugas K3 / mandor | Commissioning helm, gambar zona / pasang cone, atur aturan bahaya, terima eskalasi, lihat live view |
| Manajer site | Baca log near-miss buat evaluasi K3 |

**P0 user stories:**
1. Sebagai pekerja, kalau saya masuk zona bahaya (zona gambar, area cone, dekat alat berat/kendaraan), helm saya getar dalam < 1 detik dan berhenti setelah saya keluar.
2. Sebagai pekerja, helm saya **nggak** getar kalau yang masuk zona orang lain.
3. Sebagai petugas K3, saya bisa gambar poligon zona di atas tampilan kamera, lalu nyalain/matiin. Atau cukup pasang cone di lapangan.
4. Sebagai petugas K3, saya dapat notif kalau ada orang di zona yang nggak bisa di-alert lewat helm (termasuk orang tanpa helm).
5. Sebagai petugas K3, waktu helm baru masuk site saya bisa mastiin helm N beneran getar dan marker N kebaca kamera.

## 4. Scope

| Prioritas | Fitur |
|---|---|
| **P0 — wajib demo** | 1 kamera · deteksi orang + bahaya (1 model) + tracking · decode ArUco + asosiasi ke track · zona gambar (poligon manual) · area cone · radius alat berat & kendaraan · abaikan operator di kabin · cek foot-point + hysteresis · alert heartbeat MQTT ke helm · event ke dashboard · eskalasi `unidentified_in_zone` + `no_helmet_in_zone` · konfirmasi marker buat commissioning · stream video beranotasi |
| **P1 — kalau waktu cukup** | Fusion status helm (worn / offline) → eskalasi · jadwal aktif zona |
| **P2 — roadmap / proposal saja** | Multi-kamera + homography ke ground plane (radius dalam meter) · zona kendaraan melebar ke arah gerak · IMU matching buat identitas · heatmap near-miss · inferensi di edge device per kamera · alarm area per zona |
| **Dihapus** | Zona dinamis beban crane (hazard tag ArUco / open-vocab detector) · snapshot event (termasuk yang wajahnya di-blur) · cek rompi / masker · whitelist `authorized_ids` (Audit 02 M1) |

## 5. Arsitektur pipeline

```
CCTV / webcam (RTSP / USB)
   │
   ▼
[1] Frame grabber ── simpan frame terbaru aja (queue size 1)
   │
   ▼
[2] Detector (Construction-Hazard-Detection) ── Person, NO-Hardhat, Hardhat,
   │                                            machinery, vehicle, Safety Cone
   ▼
[3] Tracker (ByteTrack) ── track_id stabil antar-frame (orang, alat berat, kendaraan)
   │
   ▼
[4] ArUco decoder ── full frame + crop area kepala
   │
   ▼
[5] Identity resolver ── track_id ↔ helm_id
   │
   ▼
[6] Zone engine ── zona gambar + area cone + radius alat berat/kendaraan
   │               foot point ∈ zona? + hysteresis
   ▼
[7] Alert manager ── state per pekerja, heartbeat, eskalasi, commissioning
   │
   ├──► MQTT  helm/{id}/alert        → helm
   ├──► MQTT  site/cv/event, tracks, zones_auto  → dashboard
   └──► HTTP  /stream (MJPEG beranotasi), /snapshot.jpg → backend dashboard (di-proxy)
```

Status helm (`helmet_on/off`, `online/offline`) di-subscribe balik dari broker buat dipakai di [7]. Config zona dari `site/config/zones` dan config aturan dari `site/config/rules` (dua-duanya retained, di-publish backend dashboard, lihat [[Web Stack]]).

### 5.1 Frame grabber
- Thread terpisah, cuma nyimpen frame **terbaru**. Frame lama dibuang supaya latency nggak numpuk kalau inferensi lebih lambat dari kamera.
- Input 1280×720 atau 1920×1080 @ 30 fps. Target diproses ≥ 15 fps.
- Kamera putus → reconnect otomatis + event `camera_down`.

### 5.2 Deteksi (orang + bahaya)
- **Model:** Construction-Hazard-Detection (yihong1120), YOLO26 (ada juga checkpoint YOLO11). Lisensi **AGPL-3.0**. Dataset Roboflow Universe: **CC BY 4.0** (dicek 2 Des), atribusi wajib.
- **Kelas yang dipakai:** `Person`, `NO-Hardhat`, `Hardhat`, `machinery`, `vehicle`, `Safety Cone`. Kelas `Safety Vest`, `NO-Safety Vest`, `Mask`, `NO-Mask`, `utility pole` **diabaikan** (cek pelanggaran, bukan perlindungan).
- **Usulan ukuran:** varian `s` (mAP50-95 0,60) kalau laptop demo ada GPU. Varian `n` (0,48) kalau CPU only, export ONNX/OpenVINO, `imgsz` 480–640.
- **Usulan:** kalau kelas `Person` dari model ini kurang bagus dibanding YOLO COCO, fallback ke YOLO COCO buat orang (2 model, latency naik). Dites di eksplorasi Desember.
- **Hak cipta:** kredit ke yihong1120 di README repo, proposal, dan daftar pustaka.

### 5.3 Tracking
- ByteTrack (built-in di Ultralytics: `model.track(tracker="bytetrack.yaml")`), dipakai buat orang, alat berat, dan kendaraan.
- `track_buffer` ±30 frame (≈2 detik @15 fps) supaya ID tetap nempel waktu sempat ketutup sebentar.
- Safety cone gak perlu di-track (diam), cukup dihaluskan antar-frame (lihat §5.6).

### 5.4 ArUco decoder
- `cv2.aruco.ArucoDetector`, `DICT_4X4_50`, corner refinement subpixel.
- Dua pass:
  1. Full frame (murah, nangkep marker yang dekat).
  2. Crop area kepala tiap orang (35% atas bbox), di-upscale 2× kalau kecil. Membantu marker yang jauh.
- **Pembagian ID:** 0–29 helm · 40–49 kalibrasi. (30–39 dulu buat hazard tag, sekarang kosong.)
- **Marker atas:** kotak hitam ≥ 10 cm (lihat §7).

### 5.5 Identity resolver
Tugasnya mastiin alert nyampe ke **helm yang benar**. Ini bagian paling kritis.

- **Asosiasi:** marker dianggap milik orang kalau pusat marker ada di area kepala bbox-nya (35% atas, plus margin horizontal sedikit). Kalau beberapa bbox overlap, pilih yang pusat kepalanya paling dekat.
  Efek samping yang bagus: helm yang dijinjing di tangan nggak ke-assign, jadi orangnya dianggap *unidentified*.
- **Voting per track:** tiap track nyimpen skor `{helm_id: jumlah_baca}`. Identitas di-set kalau skor ≥ 2 dan ≥ 2× runner-up. Setelah di-set, **sticky** sampai track hilang, atau ada ≥ 3 bacaan berturut-turut yang bilang ID lain.
- **Unik:** satu `helm_id` cuma boleh nempel di satu track aktif. Kalau dua track klaim ID yang sama, yang bacaan terakhirnya paling baru menang. Track satunya jadi *unidentified* + log `id_conflict`.
- **State identitas:** `identified` · `stale` (bacaan terakhir > 10 detik lalu, masih dipakai tapi ditandai) · `unidentified` (belum pernah kebaca).
- **Tanpa helm:** kalau `NO-Hardhat` overlap sama kepala track orang, track ditandai `no_helmet`. Orang ini gak mungkin digetarin.
- Track hilang lalu muncul lagi dengan track_id baru → identitas diset ulang di bacaan marker berikutnya. Re-link berdasarkan posisi masuk P1.

### 5.6 Zone engine
Semua pengecekan pakai **foot point** (titik tengah bawah bbox orang). Kalau bbox kepotong tepi frame, foot point dianggap low-confidence.

**Tiga sumber zona:**

| Tipe | Sumber | Bentuk |
|---|---|---|
| `static` | Digambar petugas K3 di dashboard (`site/config/zones`) | Poligon di lantai: tepi lantai terbuka, bawah perancah, galian |
| `cone` | Otomatis dari deteksi `Safety Cone` | Cone yang berdekatan dikelompokin (**usulan:** DBSCAN, jarak antar-cone ≤ `cone_link_px`), ambil titik bawah tiap cone, zona = convex hull + margin. Minimal `min_cones` (default 3). Posisi cone dihaluskan (median 1 detik) biar zona gak kedip |
| `machinery` / `vehicle` | Otomatis dari deteksi alat berat / kendaraan yang di-track | Elips di lantai, pusat di tengah tepi bawah bbox, setengah lebar = `radius_scale` × **max(lebar, tinggi) bbox**. Ukuran dihaluskan **median ±2 detik per track** biar zona gak "napas" waktu lengan excavator dijulurin / swing (Audit 02 M2). Posisi ikut gerak |

- **Operator di kabin:** track orang yang ≥ ±70% bbox-nya di dalam bbox `machinery` / `vehicle` diabaikan: gak dicek zona, gak dicek `no_helmet` (Audit 02 M1). Threshold dari video replay.
- **Keterbatasan 2D:** orang jauh di belakang mesin bisa kebaca masuk elips karena perspektif kamera miring (skenario uji). Zona kendaraan gak tahu arah gerak / mundur (roadmap: zona melebar ke arah velocity track).

- Zona `cone`, `machinery`, `vehicle` dibangun ulang tiap frame dan di-publish ke dashboard lewat `site/cv/zones_auto` (5 Hz, gak disimpan).
- **Hysteresis** biar nggak kedip-kedip di pinggir zona (berlaku ke semua tipe):
  - Masuk: foot point di dalam zona selama **N_in = 2 frame** berturut-turut (≈70–130 ms).
  - Keluar: foot point di luar zona yang **diperlebar ±margin px** selama **N_out = 8 frame** (≈0,5 detik).
  - Zona `machinery` / `vehicle` yang track-nya hilang dipertahankan 1 detik sebelum dihapus.
  - Semua angka configurable, di-tuning di lokasi demo.
- **Atribut zona statis:** `id`, `name`, `polygon`, `active`, `schedule` (P1).
- **Gak ngeklaim jarak dalam meter.** Radius pakai skala bbox di gambar. Meter butuh homography (P2).

### 5.7 Alert manager
**Model alert (locked):**
- Pekerja masuk zona → buat `aid` baru, langsung publish `helm/{id}/alert`, lalu **heartbeat tiap 200 ms** selama masih di zona.
- MQTT **QoS 0**, helm connect dengan **clean session** (Audit C6). Heartbeat yang hilang gak masalah karena yang berikutnya datang 200 ms lagi, dan gak ada heartbeat basi yang numpuk pas helm reconnect.
- Pola getar diurus helm: heartbeat pertama → getar 3 detik, selama heartbeat masih datang → getar 1 detik tiap 10 detik (Audit 02 M1). Helm anggap udah keluar kalau > 3 detik nggak ada pesan (Audit 02 N8), jadi nggak bakal getar terus kalau pesan "stop" hilang.
- Keluar zona → stop heartbeat.
- Pekerja di 2 zona sekaligus tetap 1 alert (polanya cuma satu), payload berisi daftar zona.
- ACK dari tombol helm **cuma dicatat** buat metrik time-to-ACK, nggak matiin getar selama masih di zona.

**Commissioning (P0):**
- Backend publish `site/cv/commission` `{cid, helm_id, timeout_s}`. CV cari track `identified` dengan `helm_id` itu selama `timeout_s`.
- Kebaca → event `commission_marker_ok`. Gak kebaca → `commission_marker_fail`.
- Getar + tombol diurus backend ↔ helm langsung (lihat [[Web Stack]]).

**Eskalasi ke dashboard** (`site/cv/event`):

| Event | Kondisi | Ke |
|---|---|---|
| `zone_enter` / `zone_exit` | Pekerja identified masuk/keluar zona (payload: tipe zona) | Log + feed |
| `unidentified_in_zone` | Orang berhelm di zona tanpa identitas > 1 detik | Petugas K3 |
| `no_helmet_in_zone` | Orang `no_helmet` di zona > 1 detik | Petugas K3 |
| `helmet_off_in_zone` | Identified, tapi helm lapor `helmet_off` (P1) | Petugas K3 |
| `helmet_offline_in_zone` | Identified, tapi helm `offline` (P1) | Petugas K3 |
| `dwell_long` | Di zona > N detik | Log + feed (warn), bukan eskalasi |
| `id_conflict` | 2 track klaim ID sama | Log |
| `commission_marker_ok` / `commission_marker_fail` | Hasil cek marker commissioning | Dashboard |
| `camera_down` | Kamera putus | Petugas K3, dashboard merah |

`cv_down` **gak dikirim CV** (CV yang mati gak bisa lapor). Backend yang nurunin dari `site/cv/health` stale > 3 detik, lihat [[Web Stack]].

**Alert fatigue:** pekerja yang memang tugasnya di zona atau dekat alat berat (operator, rigger, signalman) bakal sering masuk zona. Jawabannya (Audit 02 M1): pola getar masuk + ulang tiap 10 detik (bukan terus-terusan), operator di kabin diabaikan, jadwal zona (P1). Whitelist dihapus. Metrik pilot: alert per pekerja per jam.

### 5.8 Interface (kontrak buat helm & dashboard)

Dashboard: backend Express subscribe MQTT, browser gak pernah ngomong langsung ke CV atau broker. Detail di [[Web Stack]].

**MQTT**

| Topic | Arah | QoS | Payload |
|---|---|---|---|
| `helm/{id}/alert` | CV → helm | **0** | `{"aid":"a1b2","zones":["Z1"],"ts":1767225600123,"ttl_ms":3000}` |
| `helm/{id}/cmd` | backend → helm | 1 | `{"type":"test_buzz","cid":"c9"}` (commissioning) |
| `site/cv/event` | CV → dashboard | 1 | `{"type":"zone_enter","helm_id":3,"track_id":17,"zone":"Z1","zone_type":"static","aid":"a1b2","ts":...,"conf":0.82}` |
| `site/cv/tracks` | CV → dashboard | 0, 5 Hz | `[{"track_id":17,"helm_id":3,"id_state":"identified","no_helmet":false,"bbox":[x1,y1,x2,y2],"foot":[x,y],"zones":["Z1"]}]` |
| `site/cv/zones_auto` | CV → dashboard | 0, 5 Hz | `[{"id":"cone-1","type":"cone","polygon":[...]},{"id":"mach-4","type":"machinery","ellipse":[cx,cy,rx,ry]}]` |
| `site/cv/health` | CV → dashboard | 0, retain, 1 Hz | `{"fps":17.2,"lat_p50_ms":120,"lat_p95_ms":210,"camera_ok":true,"zones_loaded":2}` |
| `site/cv/commission` | backend → CV | 1 | `{"cid":"c9","helm_id":3,"timeout_s":15}` |
| `helm/+/event`, `helm/+/status` | helm → CV | — | Di-subscribe buat fusion status helm. Daftar event helm di [[PRD Produk]] §9 |
| `site/config/zones` | backend → CV | 1, retain | Array zona statis (format di bawah). CV reload tiap ada pesan baru |
| `site/config/rules` | backend → CV | 1, retain | Config aturan otomatis (format di bawah) |

**Zona & aturan:** sumber kebenarannya DB backend dashboard (ada histori perubahan). CV gak nyimpen config sendiri. Kalau belum ada pesan retained, CV jalan tanpa zona statis, aturan otomatis pakai default, dan lapor `zones_loaded: 0` di `site/cv/health`.

**HTTP (CV server, cuma diakses backend dashboard di LAN)**
- `GET /stream` — MJPEG beranotasi (bbox, ID helm, semua zona, warna merah kalau di zona). Live aja, gak disimpan.
- `GET /snapshot.jpg` — 1 frame mentah tanpa anotasi, **cuma** buat background editor zona. Gak disimpan di mana pun.

Format satu zona statis (isi `site/config/zones` = array dari ini):

```json
{
  "id": "Z1",
  "name": "Tepi lantai 3 sisi timur",
  "type": "static",
  "active": true,
  "polygon": [[412, 530], [780, 515], [820, 700], [380, 715]]
}
```

Format `site/config/rules`:

```json
{
  "cone": { "enabled": true, "min_cones": 3, "cone_link_px": 250, "margin_px": 30 },
  "machinery": { "enabled": true, "radius_scale": 1.0, "smooth_s": 2, "cabin_overlap": 0.7 },
  "vehicle": { "enabled": true, "radius_scale": 1.0, "smooth_s": 2, "cabin_overlap": 0.7 },
  "no_helmet_escalation": true,
  "min_conf": 0.4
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
| Privasi | Tanpa face recognition. Frame cuma diproses di RAM. **Gak ada rekaman, gak ada snapshot kejadian.** Yang disimpan cuma log event |
| Lisensi | Model yihong1120 + Ultralytics = AGPL-3.0. Aman buat hackathon (repo open source). Buat produk komersial perlu lisensi enterprise, atau latih ulang detector Apache-2.0 (mis. YOLOX, RT-DETR). Masuk Cost Structure. Dataset Roboflow: CC BY 4.0 (dicek 2 Des), atribusi |

## 7. Cek kelayakan: ukuran marker vs jarak kamera

Ini risiko teknis terbesar, jadi perlu dihitung sekarang.

Marker 4×4 = 6×6 sel (termasuk border hitam). **Rule of thumb: perlu ±5 px per sel, jadi ≥ 30 px lebar kotak hitam.** Di bawah ±20 px biasanya mulai sering gagal, apalagi kalau ada motion blur. Angka ini harus divalidasi pakai kamera yang dipakai demo.

Estimasi lebar marker dalam pixel (kamera 1080p, HFOV 70°, marker menghadap kamera):

| Jarak kamera | Hitam 6 cm | Hitam 10 cm | Hitam 12 cm |
|---|---|---|---|
| 3 m | ~27 px ⚠️ | ~46 px ✅ | ~55 px ✅ |
| 4 m | ~21 px ❌ | ~34 px ✅ | ~41 px ✅ |
| 5 m | ~16 px ❌ | ~27 px ⚠️ | ~33 px ✅ |
| 8 m (CCTV beneran) | ~10 px ❌ | ~17 px ❌ | ~21 px ❌ |

`px ≈ ukuran_marker × 1920 / (2 × jarak × tan 35°)`. Di 720p, kalikan 2/3. Kalau kamera lihat dari sudut miring, kalikan lagi dengan cos(sudut), dan lengkung helm bikin lebih jelek lagi.

**Keputusan (1 Des):**
- **Marker atas: kotak hitam ≥ 10 cm** (cek muat di puncak helm). Marker samping boleh lebih kecil.
- **Demo: kamera di ketinggian ±3 m**, 1080p, pakai crop + upscale kepala.
- **Buat proposal:** jujur bilang marker punya batas jarak. Makanya produk pakai **kamera zona 3–4 m** ngadep area bahaya (Audit 02 C1). CCTV yang ada (6–10 m) cuma buat cakupan luas / eskalasi tanpa identitas. Roadmap: IMU matching.
- **Kubah helm:** marker datar 10 cm di puncak yang melengkung (kadang ada rusuk) bisa kerut / gak planar. Ukuran + bentuk final dari tes di helm asli (Audit 02 C2). Opsi: pelat datar kecil di atas helm, 4 kelopak, atau 8 cm di 2 sisi + atas.

**Latency kamera IP:** tabel §8 ngitung webcam USB. RTSP dari IP cam / NVR nambah 0,3–2 detik (buffer encoder + jitter). Kalau pakai IP cam: sub-stream + low-latency mode, diukur dulu.

## 8. Latency budget (sisi CV)

| Tahap | Estimasi |
|---|---|
| Nunggu + decode frame | 10–45 ms |
| Detector `n`/`s` @640 | ~15–25 ms (GPU) / 40–100 ms (CPU) |
| ByteTrack | < 5 ms |
| ArUco (full + crop kepala) | 10–25 ms |
| Zone (cone clustering + elips) + alert logic | < 5 ms |
| Debounce masuk (N_in = 2 @15 fps) | ~70 ms |
| MQTT publish | < 10 ms |
| **Total** | **±120–260 ms** |

Masih muat di budget Hardware Design (CV 100–250 ms, sisanya buat WiFi + motor). Kalau mepet, N_in diturunin ke 1 dan hysteresis ditaruh di sisi keluar aja.

## 9. Evaluasi & test plan

**Metrik:**

| Metrik | Target |
|---|---|
| Recall masuk zona (kejadian masuk yang ketangkep) | ≥ 95% |
| False alert (jalan normal di pinggir zona) | ≤ 1 per 10 menit |
| Alert ke helm yang benar | ≥ 98%. Di skenario demo: **0 salah helm** |
| ID switch waktu 2 orang papasan | ≤ 1 dari 20 papasan |
| Orang tanpa marker / tanpa helm di zona → eskalasi | 100% |
| Deteksi cone / alat berat / kendaraan di skenario demo | **[TBD, usulan ≥ 90% recall]** |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |
| Read rate marker per jarak & sudut | Tabel hasil, buat ngisi bagian 7 dengan angka asli |

**Skenario (rekam video sendiri, dengan persetujuan yang direkam):**
1. 1 orang jalan masuk lalu keluar zona gambar.
2. **2 orang, cuma 1 yang masuk zona** (ini adegan utama demo).
3. 2 orang papasan / tukeran posisi (tes ID swap).
4. Marker ketutup tangan / kupluk.
5. Cahaya redup / backlight.
6. Berdiri persis di pinggir zona (tes kedip).
7. Orang jongkok / kaki ketutup barang.
8. Orang tanpa helm masuk zona → `no_helmet_in_zone`.
9. Helm dijinjing di tangan masuk zona (harusnya *unidentified* + eskalasi).
10. Cone dipasang membentuk area, lalu dipindah → zona ikut berubah.
11. **Video replay** (rekaman proyek asli, dengan izin): orang mendekat ke alat berat / kendaraan yang diam lalu bergerak · orang jauh di belakang alat berat (perspektif) · operator di kabin (harus diabaikan).
12. Commissioning: helm N, marker N kebaca; helm N tapi marker lain di depan kamera → `commission_marker_fail`.

Video rekaman dipakai juga sebagai "kamera palsu" (replay) biar tes bisa diulang. Tiap frame log timestamp per tahap buat ngukur latency.

## 10. Rencana data (bahan bagian proposal)

- **Tanpa training:** pakai model pretrained Construction-Hazard-Detection (yihong1120). ArUco itu algoritma deterministik, nggak butuh data.
- **Lisensi:** model AGPL-3.0. Dataset Roboflow Universe "Construction-Hazard-Detection" (6,7rb gambar) **CC BY 4.0** (dicek 2 Des), lolos aturan lomba, atribusi di daftar pustaka.
- **Data evaluasi:** video rekaman sendiri di kampus / mock site, dengan persetujuan peserta. Dihapus setelah evaluasi, nggak dipublikasikan.
- **Data produksi:** cuma log event (`helm_id`, zona, tipe zona, waktu, durasi, time-to-ACK). Gak ada video, gak ada gambar. Dipakai buat statistik near-miss dan bahan toolbox meeting K3.

## 11. Rencana build Hacking Day (24 jam)

Produk fungsional cuma boleh dibangun selama sesi. Kode sebelum final = eksplorasi buat ngisi angka di proposal (validasi ukuran marker, latency, deteksi prop), **nggak dibawa sebagai produk jadi**.

| Checkpoint | Target commit |
|---|---|
| 0–6 jam | Frame grabber + detector + ByteTrack + stream beranotasi. Decode ArUco. Konek MQTT |
| 6–12 jam | Identity resolver + zone engine (zona statis dari JSON) + alert ke helm. **End-to-end pertama dengan helm** |
| 12–18 jam | Area cone + radius alat berat/kendaraan, eskalasi (`unidentified`, `no_helmet`), commissioning, subscribe `site/config/*` + `/snapshot.jpg`, health + ukur latency |
| 18–24 jam | Tuning threshold di lokasi demo, jalanin 12 skenario tes, rekam video demo, freeze |

## 12. Risiko & mitigasi

| Risiko | Mitigasi |
|---|---|
| Marker nggak kebaca (jarak, sudut, blur) | Marker atas ≥ 10 cm, kamera ±3 m, crop + upscale kepala, identitas sticky dari tracking. Roadmap: IMU matching |
| ID ketuker waktu papasan | ByteTrack + konfirmasi ulang marker + aturan sticky/konflik. Koreografi demo dilatih |
| Alert palsu → pekerja cuek (alert fatigue) | Getar masuk + ulang tiap 10 detik, operator di kabin diabaikan, hysteresis, jadwal zona |
| Foot point salah karena kaki ketutup | Tandai low-confidence. P2: estimasi dari posisi kepala + tinggi rata-rata |
| Poligon 2D ≠ "di dalam area" yang sebenarnya | Zona digambar di lantai, kamera dipasang cukup tinggi / agak top-down. P2: homography ground plane |
| Alat berat/kendaraan di demo (model dilatih foto proyek asli) | **Video replay** (keputusan 2 Des, Audit 02 M8). Live: zona gambar + cone + tanpa helm + commissioning |
| Cone gak kedeteksi / zona cone kedip | `min_cones`, penghalusan posisi 1 detik, cone warna oranye standar |
| Laptop kelambatan | Model `n`, `imgsz` 480, ONNX/OpenVINO |
| Cahaya venue ITB beda | Tuning di lokasi jam 18–24 |
| CV mati diam-diam | `site/cv/health` heartbeat, dashboard merah |

## 13. Keputusan

**Udah diputusin (1 Des):**
- [x] **Model alert:** heartbeat 200 ms + `aid`, QoS 0, clean session. ACK cuma dicatat.
- [x] **Nama topic:** `helm/{id}/*`.
- [x] **Demo:** 1 helm elektronik + 1 helm biasa bermarker.
- [x] **Ukuran marker atas:** kotak hitam ≥ 10 cm, kamera demo ±3 m.
- [x] **Zona dinamis crane:** dihapus.
- [x] **Deteksi bahaya:** model yihong1120, satu model. Aturan: zona gambar, cone, alat berat, kendaraan (P0), tanpa helm → eskalasi (P0).
- [x] **Commissioning:** P0.
- [x] **Snapshot event:** dihapus.

**Masih terbuka:**
- [ ] Laptop demo ada GPU atau CPU only? (nentuin varian `n` vs `s`)
- [ ] Kelas `Person` dari model yihong1120 cukup bagus, atau perlu YOLO COCO buat orang?
- [x] Alat berat / kendaraan → video replay (2 Des)
- [x] Lisensi dataset Roboflow → CC BY 4.0 (2 Des)
- [x] Whitelist pekerja berwenang → dihapus (2 Des)
- [ ] Helm bermarker kebaca `NO-Hardhat`? (Audit 02 M4, tes Desember)
- [ ] Produk komersial: lisensi enterprise atau latih ulang detector Apache-2.0?
