# Audit 02 — Produk, Bisnis & Konsistensi

> 2 Des 2026 · 4 hari sebelum deadline preliminary.
> Sudut pandang: software engineer + AI engineer yang **punya usaha di proyek konstruksi** (yang bakal nyewa produk ini, bukan cuma yang bikin).
> Sumber yang di-review: [[PRD Proposal]] v2, [[PRD Produk]] v2, [[Draft Proposal]] v1, [[AI Design]] v2, [[Web Stack]] v2, [[Hardware Design]], [[Electrical Design]] rev 0.2, [[K3 Smart Helmet — Product Spec Sheet]], `make_schematic.py`, `helpmet_blender.py`, [[Hackvidia Guidebook]], [[Audit 01 - Arsitektur Sistem]].
> Index: [[Audit Index]]

## Verdict

Arsitekturnya udah rapi (Audit 01 banyak yang beres). Masalahnya sekarang pindah ke **produk vs kenyataan lapangan**:

1. Janji "pakai CCTV yang udah ada" gak nyambung sama batas fisik ArUco dan latency RTSP. Ini fondasi pitch, dan gampang dibongkar juri praktisi.
2. Model sewa bentrok sama desain mekanik (pod ditempel permanen ke helm customer) dan sama limit 30 helm per site (customer-nya kontraktor menengah–besar).
3. Narasi "melindungi, bukan mengawasi" bocor di data model: log per nama pekerja + `no_helmet_in_zone` + `dwell_long` itu, secara teknis, sistem pelaporan pelanggaran.
4. [[Draft Proposal]] masih versi lama (crane, COCO, pola getar kedua, alarm area). Kalau dikirim kayak gini, langsung kontradiksi sama Lean Canvas, video, dan final (konsistensi = 10% nilai final).

> **Sesi resolve 2 Des (diskusi dengan Tam):** keputusan udah ditulis ke [[PRD Proposal]] v3, [[PRD Produk]] v3, [[AI Design]], [[Web Stack]], [[Hardware Design]], Spec Sheet, [[Ide dan Keputusan]]. **[[Draft Proposal]]:** C + D udah ngikutin v3 (2–3 Des). A + B masih versi lama, ditrack di [[Audit 03 - Sinkronisasi PRD]] S1. Yang masih open: C2 + M4 (tes Desember), N6 (export Fusion), N11. N10 beres di sesi proposal 2 Des.

---

## 🔴 Critical

- [x] **C1. "Pakai CCTV yang ada" gak bisa jalan dengan desain identitas sekarang** · *AI + bisnis* · **Diselesaikan (2 Des):** kamera zona khusus 3–4 m (±Rp300–600rb) masuk biaya per site, CCTV yang ada opsional (eskalasi tanpa identitas). Baris latency RTSP masuk PRD Produk §7.5 + AI Design §7
  - Tabel di [[AI Design]] §7 sendiri bilang marker 10 cm cuma andal sampai ±4 m. CCTV proyek di Indonesia biasanya dipasang 6–10 m, sering di gerbang/gudang material (buat keamanan), bukan ngadep area kerja. Di jarak itu identitas gak kebaca, jadi **fitur pembeda utama (alert personal) gak jalan**. Yang jalan cuma eskalasi `unidentified_in_zone` ke petugas K3, dan itu sama aja kayak AI CCTV K3 yang udah ada.
  - **Latency RTSP gak masuk budget.** Budget CV ngitung "nunggu + decode frame 10–45 ms" (itu webcam USB). Stream RTSP dari IP cam / NVR biasanya delay 0,3–2 detik (buffer encoder H.264/H.265 + jitter buffer). Target < 500 ms langsung lewat kalau pakai CCTV yang ada.
  - Cost structure ([[PRD Proposal]] §4) gak ada kamera sama sekali, padahal mitigasi di [[AI Design]] §7 butuh "kamera tele per zona / resolusi lebih tinggi".
  - **Fix:** ganti klaim jadi "**kamera zona khusus** (murah, ±Rp300–600rb, dipasang 3–4 m ngadep area bahaya), CCTV yang ada opsional buat cakupan luas". Masukin kamera ke cost structure + biaya instalasi. Tambah 1 baris latency "RTSP: pakai sub-stream, low-latency mode, diukur" di tabel keterbatasan.

- [ ] **C2. Marker 10 cm datar di puncak helm yang melengkung** · *AI + mekanik* · **Sebagian (2 Des):** proposal nulis "ukuran/bentuk marker = hasil tes di helm asli", opsi pelat datar dicatat (helm dirakit HelpMet). Tesnya sendiri masih eksplorasi Desember (PRD Produk §15)
  - Di `helpmet_blender.py` marker atas 133 mm total (kotak hitam ±10 cm). Puncak helm proyek itu kubah (radius ±11–13 cm) dan banyak model punya **rusuk (ridge) di tengah**. Stiker 13 cm di kubah: sudutnya turun ±2 cm dari bidang datar, dan stiker vinyl bakal kerut. ArUco ngasumsiin marker planar, jadi bit di pinggir kebaca salah atau gak lolos validasi kotak.
  - Render Blender kemungkinan nempel marker ke permukaan secara ideal, jadi masalah ini gak kelihatan.
  - **Fix (eksplorasi Desember, sebelum angka masuk proposal):** tes stiker 10 cm di helm asli + kamera 3 m. Alternatif: marker dipotong 4 kelopak (tiap kelopak lebih datar), atau **pelat datar kecil** yang diklip di atas helm (tanpa bor), atau turun ke marker 8 cm di 2 sisi + atas. Tulis di proposal: ukuran marker = hasil tes di helm asli.

- [x] **C3. Model sewa bentrok sama cara pasang pod** · *bisnis + mekanik* · **Diselesaikan (2 Des):** yang disewain = helm lengkap milik HelpMet (helm SNI + pod + marker, dirakit di pabrik). Floor per helm ±Rp30rb/bulan (helm masuk cadangan rusak/hilang juga)
  - Model bisnis locked: "hardware tetap punya HelpMet, balik dan dipakai lagi di proyek berikutnya, refurbish antar kontrak".
  - Desain mekanik: saddle **ditempel permanen** ke helm pakai VHB (Spec Sheet, PRD Produk §6.3), di helm **customer** ("helm proyek biasa"). Pod gak bisa dicabut tanpa ngerusak tape / helm. Stiker marker juga nempel di helm customer.
  - Jadi yang sebenernya mau disewain apa: **kit retrofit** (harus bisa dilepas) atau **helm lengkap** (berarti harga helm SNI ±Rp50–150rb masuk aset, dan HelpMet jadi penyedia APD)?
  - **Fix:** pilih satu sebelum 6 Des. Saran: **helm lengkap milik HelpMet** (pod + marker + helm SNI satu paket, nomor helm = aset). Lebih masuk akal buat sewa, marker bisa dipasang rapi di pabrik, dan cerita SNI lebih bersih. Update cost floor: (240 + 60 + helm ±100) ÷ 24 ≈ Rp16,7rb, total floor ±Rp29rb/helm/bulan.

- [x] **C4. Limit 30 helm per site vs customer "kontraktor menengah–besar"** · *AI + bisnis* · **Diselesaikan (2 Des):** demo 1 helm elektronik + 1 bermarker, MVP `DICT_4X4_50` (30), skala `DICT_4X4_250` ukuran sama + voting + commissioning
  - `DICT_4X4_50` dengan ID 0–29 = maksimal 30 pekerja. Proyek menengah biasanya 50–300 pekerja per hari, proyek besar bisa ribuan. Revenue = jumlah helm × tarif, jadi limit ini langsung motong revenue.
  - Audit 01 N4 bilang "dictionary lebih besar = marker lebih besar". **Itu gak sepenuhnya benar:** `DICT_4X4_100/250/1000` tetap grid 4×4 (ukuran fisik sama). Trade-off-nya jarak Hamming antar-marker lebih kecil, jadi risiko salah baca ID naik. Buat sistem yang tujuan utamanya "gak salah helm", itu trade-off serius.
  - **Fix:** di proposal tulis jujur: MVP 30 helm, skala pakai `DICT_4X4_250` + **voting identitas yang udah ada** (≥ 2 bacaan, sticky) + commissioning buat nutup risiko salah baca. Atau segmentasi: 1 kamera zona cuma butuh bedain pekerja **di zona itu**, bukan seluruh site (tapi ID tetap harus unik per site).

- [x] **C5. "Melindungi, bukan mengawasi" bocor di data model** · *web + produk + narasi* · **Diselesaikan (2 Des):** diambil fix (1) pseudonim setelah shift (`Pairing` dihapus akhir shift, `Event` gak nyimpen nama, helm dibagi di gerbang) dan (3) nama cuma di eskalasi aktif. Fix (2) laporan per zona dan (4) blur kepala **gak diambil**
  - Tabel `Event` nyimpen `helmetId` + `zone_enter` / `dwell_long` / `helmet_off` / `no_helmet_in_zone`, dan nama diambil dari `Pairing` aktif. Retensi 90 hari, filter per helm, export CSV (P1). Satu query `GROUP BY worker` = **rapor pelanggaran per pekerja**, persis hal yang dilarang di wireframe.
  - `no_helmet_in_zone` itu deteksi pelanggaran APD yang dilapor ke atasan. Framing "buat menolong" cuma di kalimat, di sistemnya gak ada bedanya.
  - Panel "di zona sekarang" nampilin **nama**, dan live view nampilin **wajah** (stream MJPEG). "Tanpa wajah" itu benar buat *pengenalan*, bukan buat *tampilan*.
  - Juri praktisi / serikat pekerja bakal nanya: "manajer bisa lihat siapa yang paling sering masuk zona gak?" Jawaban jujur sekarang: bisa.
  - **Fix (murah, bisa masuk proposal):** (1) log yang disimpan > 1 shift **dipseudonimkan** (nomor helm aja, putus join ke nama setelah shift selesai); (2) laporan near-miss diagregasi **per zona / per jam**, bukan per orang; (3) nama cuma muncul di eskalasi aktif (orang yang perlu ditolong sekarang); (4) live view opsi blur area kepala (atau minimal tulis jujur bahwa stream live nampilin orang, tapi gak disimpan). Ini ngubah slogan jadi fitur yang bisa ditunjukin.

- [x] **C6. [[Draft Proposal]] masih v1, PRD udah v2. Deadline 4 hari** · *konsistensi (Audit 01 prioritas #6 masih open)* · **Diselesaikan (2 Des):** Draft ditulis ulang ke v2 ngikutin PRD Proposal. Bagian yang nunggu keputusan C1, C3, C5, M8 ditandai [TANYA]. Panjang ±4.200 kata termasuk tabel, cek di format final
  Yang bertentangan langsung sama keputusan locked:

  | Draft Proposal (v1) | Keputusan locked (PRD v2) |
  |---|---|
  | Contoh bahaya "di bawah beban crane" di Ringkasan, Alur §3.1, Akar masalah §2.2 | Zona crane **dihapus** |
  | Roadmap Pilot: "zona dinamis dari beban crane" | Dihapus, gak masuk roadmap |
  | Detector "YOLO pretrained COCO, kelas person" (§4.2, §6.1) | Model yihong1120 satu model (orang + bahaya) |
  | §4.4 masih [TANYA] hero AI (a)/(b)/(c) | Hero = deteksi bahaya + alert personal |
  | §6.1 fine-tune dataset SHWD / Roboflow | Gak ada training |
  | §3.3 pola getar kedua "diam tidak berarti aman" | **Ditolak**, satu pola |
  | §3.1 alarm area [TANYA] | Roadmap |
  | §5.2 mapping tombol [TANYA], cuma 1× OK | 1× OK · tahan 3 detik SOS |
  | Wireframe 5 layar, commissioning [TANYA] | 7 layar, commissioning P0 |
  | 9 skenario uji | 12 skenario |
  | Gak ada cone / alat berat / kendaraan / tanpa helm | Semua P0 |
  | Gak ada subbab manajemen risiko | Wajib (PRD Proposal §8) |
  | MVP roadmap: "zona manual" | Zona gambar + cone + alat berat + kendaraan |

  **Fix:** tulis ulang hari ini/besok, baru Lean Canvas disamain ke proposal (bukan sebaliknya).

---

## 🟠 Major

- [x] **M1. Alert fatigue: orang yang kerjanya memang di zona bakal digetarin seharian** · *produk* · **Diselesaikan (2 Des):** getar 3 detik saat masuk + 1 detik tiap 10 detik · operator di kabin diabaikan (±70% bbox di dalam mesin) · **whitelist dihapus** (bukan diperluas) · metrik pilot alert/pekerja/jam
  - Operator excavator, signalman/banksman, rigger, tukang besi di tepi slab (pakai full body harness), scaffolder di bawah perancah. Di proyek beneran, **sebagian besar kerjaan justru terjadi di "zona bahaya"**. Getar terus-terusan selama di zona = pekerja nyabut pod/clip di hari kedua. Produk yang dilepas = nol perlindungan, plus `helmet_off` numpuk di log.
  - Whitelist `authorized_ids` cuma P1, dan cuma ada di zona **statis**. Zona `machinery` / `vehicle` (yang paling sering dimasukin orang berwenang) gak punya whitelist sama sekali.
  - **Operator di dalam kabin** kedeteksi `Person` di dalam bbox `machinery` → masuk zona alat beratnya sendiri, atau `no_helmet_in_zone` (operator di kabin sering gak pakai helm). Eskalasi palsu tiap menit.
  - **Fix:** (1) exclude orang yang bbox-nya ≥ X% di dalam bbox alat berat/kendaraan (= di kabin); (2) whitelist berlaku buat semua tipe zona, minimal di proposal ditulis sebagai desain; (3) pertimbangkan getar **saat masuk** (mis. 3 detik) + diulang tiap N detik, bukan terus-terusan. Ini tetap "satu pola", cuma beda durasi. Tulis metrik "alert per pekerja per jam" sebagai metrik pilot.

- [x] **M2. Zona alat berat/kendaraan = elips 2D dari lebar bbox** · *AI* · **Diselesaikan (2 Des):** radius dari max(w,h) + median ±2 detik. Perspektif "di belakang mesin" = skenario uji + keterbatasan. Zona melebar ke arah gerak = roadmap
  - Lebar bbox excavator berubah-ubah waktu lengan dijulurin / ditarik / swing, jadi zona "napas" sendiri padahal mesinnya diam. Radius putar sebenernya ditentukan panjang lengan + counterweight, gak ada hubungannya sama lebar bbox dari sudut kamera tertentu.
  - Di kamera miring, orang yang berdiri **jauh di belakang** mesin bisa punya foot point di dalam elips (perspektif). False alert → M1 makin parah.
  - Yang paling bahaya dari kendaraan itu **mundur**, dan model cuma ngasih bbox (gak tahu arah hadap / gerak).
  - **Fix:** di MVP pakai radius dari **tinggi bbox** atau max(lebar, tinggi), dihaluskan (median beberapa detik) biar gak napas. Tambah heuristik "kendaraan bergerak" (velocity track > threshold) → zona dibesarin ke arah gerak. Proposal tetap bilang 2D, homography di roadmap (udah). Masukin skenario uji "orang di belakang alat berat, jauh" ke daftar 12 skenario.

- [x] **M3. Problem–solution fit: angka masalahnya soal jatuh, fitur kuatnya soal tertabrak** · *narasi + produk* · **Diselesaikan (2 Des):** PRD Proposal §7.2 fokus *struck-by*, jatuh = cakupan sebagian. Angka OSHA struck-by masih [VERIFIKASI] di draft
  - Latar belakang buka pakai "jatuh dari ketinggian 26%" sebagai penyebab terbesar. Tapi CCTV dari bawah gak bisa lihat tepi slab di lantai 5, dan poligon 2D di gambar gak punya konsep "lantai berapa". Fitur yang benar-benar didukung CV (alat berat, kendaraan, cone) itu ngelawan **struck-by**, bukan jatuh. Deteksi jatuh di helm cuma ngasih tahu **setelah** kejadian.
  - Juri yang teliti bakal lihat celah antara angka di §2 dan solusi di §3.
  - **Fix:** fokusin data ke **struck-by (tertabrak alat berat/kendaraan, tertimpa)** + jatuh dari tepi **yang kelihatan kamera** (galian, tepi lantai dasar, bukaan lantai). Cari angka OSHA struck-by vehicle/equipment (udah ada di PRD §10 sebagai TODO, prioritasin). Jatuh dari ketinggian disebut sebagai cakupan sebagian + respon cepat lewat deteksi jatuh.

- [ ] **M4. `Hardhat` vs helm HelpMet: bentuk helm berubah, deteksi APD bisa salah** · *AI* · **Open (2 Des):** masuk keputusan terbuka PRD Produk §15, tes Desember. Aturan "identified gak mungkin `no_helmet`" belum diambil, nunggu hasil tes
  - Model yihong1120 dilatih pakai helm polos. Helm HelpMet punya **kotak hitam 10 cm di atas + pod di belakang**. Risiko nyata: helm bermarker kebaca `NO-Hardhat` → eskalasi palsu "orang tanpa helm" ke pekerja yang justru pakai HelpMet.
  - **Fix:** masukin ke eksplorasi Desember: 20 foto helm bermarker dari 3 m, cek kelas yang keluar. Kalau jelek, rule: track yang **identified (marker kebaca) gak mungkin `no_helmet`**.

- [x] **M5. Pairing + commissioning harian = beban baru buat petugas K3** · *produk + operasional* · **Diselesaikan (2 Des):** commissioning (pakai kamera) cuma pas helm masuk site / habis servis, harian self-test di helm (getar + tombol). Pairing nama opsional. Stasiun gerbang gak dipakai
  - Commissioning ≤ 30 detik per helm, **berurutan**, pekerja harus berdiri di depan kamera 3 m. 30 helm = 15 menit; 100 helm = 50 menit antrean pagi. Belum pairing nama ke helm tiap shift.
  - Di proyek Indonesia banyak pekerja **harian lepas** lewat mandor borongan, ganti orang tiap hari. Data `Worker` + `Pairing` bakal gak akurat dalam seminggu.
  - Ini bentrok sama prinsip "gak nambah beban kerja" di [[PRD Proposal]] §7.3.
  - **Fix:** **stasiun commissioning di gerbang** (webcam khusus + layar kecil), paralel: helm otomatis `test_buzz` waktu pekerja lewat, pekerja pencet tombol. Pairing nama dijadiin **opsional** (helm nomor aja udah cukup buat alert, nama cuma buat eskalasi). Ini juga nyambung ke C5 (privasi).

- [x] **M6. Kontrak event helm belum satu suara** · *firmware ↔ backend* · **Diselesaikan (2 Des):** tabel event helm + kolom eskalasi di [[PRD Produk]] §9, dokumen lain link ke situ. `impact` = eskalasi + tombol `ok`. Countdown buat `impact` masuk keputusan terbuka PRD Produk §15

  | Dokumen | Event helm |
  |---|---|
  | [[PRD Produk]] §9 | `impact` (peak g), `fall`, `ok`, `ack`, `sos`, `helmet_on/off`, `battery_low`, `boot` |
  | [[Hardware Design]] | `fall` (peak g, **jenis hit/fall** di payload), tanpa `impact` dan `ok` |
  | Spec Sheet | tanpa `impact` dan `ok` |
  | [[Web Stack]] | tanpa `impact` dan `ok` |

  Dampaknya: **benturan kepala (benda jatuh kena helm) gak ada di daftar eskalasi** [[Web Stack]] (`sos`, `fall`, ... tapi gak ada `impact`). Padahal [[Hardware Design]] bilang "habis impact, petugas K3 dapat notif", dan tertimpa benda itu kasus klasik konstruksi. Juga gak jelas apakah `impact` punya countdown SOS kayak `fall`.
  **Fix:** satu tabel event helm di [[PRD Produk]] §9 dengan kolom "eskalasi? / countdown?", dokumen lain link ke situ. Saran: `impact` di atas threshold → countdown SOS juga (pekerja yang kena hantam bisa pingsan tanpa jatuh dari ketinggian).

- [x] **M7. Event yang gak mungkin dikirim pengirimnya** · *kontrak* · **Diselesaikan (2 Des):** `cv_down` diturunin backend dari health stale (PRD Produk §7.4, AI Design §5.7, Web Stack). Baris 2.5 V di Spec Sheet diganti LWT `offline`. LWT khusus CV gak ditambah (health stale udah cukup)
  - `cv_down` didaftarin sebagai event CV di `site/cv/event` ([[AI Design]] §5.7, [[PRD Produk]] §7.4). CV yang mati gak bisa publish "saya mati". Yang bener: backend nurunin `cv_down` dari `site/cv/health` stale > 3 detik (mekanismenya udah ada di [[Web Stack]]), atau LWT di client MQTT CV.
  - Spec Sheet: "< 2.5 V = pack dilepas". Pack dilepas = ESP32 mati (gak ada supercap), jadi gak ada yang ngukur. Status "pack dilepas" cuma bisa dari LWT `offline`.
  - **Fix:** pindahin `cv_down` ke sumber `system` (backend), kasih CV LWT `site/cv/status`. Hapus baris 2.5 V.

- [x] **M8. Scope Hacking Day makin gede sejak Audit 01, padahal N7 belum dijawab** · *eksekusi* · **Diselesaikan (2 Des):** live = zona gambar + cone + tanpa helm + commissioning, video replay = alat berat + kendaraan
  - Sejak Audit 01: + area cone (clustering), + radius alat berat, + radius kendaraan, + eskalasi tanpa helm, + halaman Aturan, + commissioning end-to-end (backend ↔ helm ↔ CV), **semua P0 "didemoin live"**. Ditambah rakit hardware, firmware fall detection, Docker + Prisma + auth. Tim 2–4 orang, 24 jam, termasuk tidur nol.
  - [[PRD Proposal]] §4 bilang "Semua P0, didemoin live", tapi §11 bilang "kalau prop gak kebaca, proposal gak janjiin demo live alat berat". Proposal ditulis **sebelum** tes prop (Desember). Jadi proposal harus milih sekarang.
  - **Fix:** di proposal, bagi jelas: **live** = zona gambar + area cone + tanpa helm + commissioning; **video replay** = alat berat + kendaraan (rekaman proyek asli, dengan izin). Janji yang lebih kecil tapi pasti jalan > janji besar yang setengah jalan (konsistensi 10% + fungsionalitas 25%).

- [x] **M9. Lisensi: AGPL + dataset belum dicek, padahal ini model bisnis sewa** · *legal + bisnis* · **Diselesaikan (2 Des):** dataset Roboflow Universe "Construction-Hazard-Detection" = **CC BY 4.0** (atribusi wajib). Kode + bobot = AGPL-3.0. Cost structure punya baris "lisensi detector komersial" tanpa angka
  - Ultralytics + model yihong1120 = AGPL-3.0. Produk yang dijalanin buat customer (walau lokal) dan dimodifikasi = kewajiban buka source ke penerima, atau beli Ultralytics Enterprise (bayar per tahun, angkanya belum ada di cost structure).
  - Dataset Roboflow belum dicek, padahal aturan lomba minta aset open source / public domain. Kalau dataset-nya ternyata gak boleh, satu-satunya model di sistem jadi bermasalah.
  - **Fix:** cek lisensi dataset **sebelum 6 Des** (15 menit kerjaan). Di proposal, cost structure tulis "lisensi detector komersial (Ultralytics Enterprise atau detector Apache-2.0 latih ulang)", gak usah angka, tapi jangan dihilangin.

- [x] **M10. Cost floor ±Rp25rb belum mencakup biaya yang paling gede** · *bisnis* · **Diselesaikan (2 Des):** biaya dipisah per helm (floor ±Rp30rb) vs per site (mini PC, AP/mesh, kamera zona, dock, instalasi). Asumsi hilang/rusak **tetap 10%** (keputusan tim)
  - Rp25rb cuma hardware + baterai + kehilangan. Belum: mini PC (±Rp3–6 jt per site), AP (di proyek bertingkat beton + besi, 1 AP gak cukup; Spec Sheet sendiri nyebut mesh), kamera zona (C1), instalasi, support on-site, lisensi (M9).
  - Asumsi **hilang/rusak 10%/tahun** itu optimis buat proyek Indonesia. Pack LiPo kecil + pod elektronik di helm yang dibawa pulang pekerja harian = barang yang gampang hilang. 20–30% lebih realistis buat tahun pertama.
  - Dock 4-bay "per pos": 30 helm butuh ±8 dock kalau semua ganti pack tiap hari.
  - **Fix:** di proposal, pisahin **biaya per helm** (floor ±Rp25–29rb) dan **biaya per site** (one-off: mini PC, AP/mesh, kamera zona, dock; ditutup biaya instalasi). Naikin asumsi kehilangan ke 20% atau tulis sebagai sensitivitas.

- [x] **M11. Siapa yang bayar dan siapa yang pakai** · *bisnis* · **Diselesaikan (2 Des):** aturan site: semua orang di area kerja pakai helm site HelpMet, dibagi di gerbang. Value prop SMK3 **gak diambil**
  - Kontraktor utama yang sewa, tapi pekerjanya kebanyakan dari subkon / mandor borongan dengan APD masing-masing. Kalau helm HelpMet cuma dipakai pekerja kontraktor utama, sisanya jadi `unidentified_in_zone` terus → eskalasi banjir.
  - Value buat pembeli di [[Draft Proposal]] §7.4 masih umum ("biaya jauh lebih kecil dari satu kecelakaan"). Kontraktor beli karena **kewajiban SMK3 / syarat owner / tender BUMN**, bukan karena ROI kecelakaan yang abstrak.
  - **Fix:** tulis aturan pakai: semua orang yang masuk area kerja pakai helm HelpMet (helm site, bukan helm pribadi), dikasih di gerbang. Value prop tambahin "bukti penerapan SMK3 (data near-miss) buat audit dan tender".

---

## 🟡 Minor

- [x] **N1. Target latency beda-beda** (beres 2 Des, Spec Sheet disamain)**:** user story "< 1 detik" · PRD "< 500 ms" · Spec Sheet "p95 < 1 detik" + cara ukur "publish → motor ON" (butuh jam sinkron, padahal PRD §13 udah ganti ke RTT/2). Samain: **< 500 ms target, < 1 detik batas yang dijanjiin ke user**, cara ukur RTT/2.
- [x] **N2. Spec Sheet ketinggalan dari PRD Produk** (beres 2 Des)**:** MPU6050 "accel-only 100 Hz" (PRD: ≥ 1 kHz) · I2C 400 kHz (PRD: 100 kHz + bus recovery) · kelas `Hardhat` gak ada di daftar · "ganti pack reboot beberapa detik" (PRD: online < 1 detik) · cara ukur latency.
- [x] **N3. Hardware Design ketinggalan** (beres 2 Des)**:** IMU "≥ 400 Hz" (PRD ≥ 1 kHz) · "Offline: belum dipikirin buat demo" (PRD punya state `OFFLINE` + buffer event).
- [x] **N4. Angka daya/runtime ada 3 versi** (beres 2 Des: semua dokumen bilang angka proposal ±10 jam)**:** Spec Sheet ±37 mA → 10,8 jam (80%) · Electrical ±25–35 mA → 12–17 jam (85%) · PRD ±25–37 mA → 10–17 jam · Draft "±10 jam". Proposal pakai satu: **"±10 jam (estimasi konservatif), diukur di prototype"**. Shift proyek sering 10–12 jam + lembur, jadi sebut "ganti pack di jam istirahat" sebagai SOP.
- [x] **N5. `battery_low`:** Spec Sheet < 3.5 V · Electrical "±3.3–3.4 V" · `make_schematic.py` catatan "cutoff ~3.4 V". Samain satu angka. **Beres 2 Des:** `battery_low` < 3,5 V, cutoff < 3,4 V di semua dokumen.
- [ ] **N6. Schematic masih B5819W** (`make_schematic.py` baris 336, `HelpMet.sch`, `Electrical Schematic.svg`), padahal BOM + PRD udah LM66100. Kalau gambar schematic masuk lampiran proposal, juri lihat part yang beda dari BOM. (Lanjutan Audit 01 C5.) **Sebagian (2 Des):** `make_schematic.py` + `HelpMet.sch` udah rev 0.2 (LM66100, catatan tombol, I2C 100 kHz). `Electrical Schematic.svg` + `HelpMet-Schematics.png` masih rev 0.1, perlu export ulang dari Fusion.
- [x] **N7. `dwell_long`** (beres 2 Des: log + feed aja, bukan eskalasi, di semua dokumen)**:** [[PRD Produk]] severity `warn`, [[AI Design]] "ke petugas K3", [[Web Stack]] gak masuk daftar eskalasi. Plus ini salah satu yang bikin kesan "ngawasin" (C5). Saran: log aja, bukan eskalasi.
- [x] **N8. Heartbeat QoS 0 + timeout 1 detik di WiFi ramai** (beres 2 Des: timeout naik ke 3 detik, `ttl_ms` 3000, karena motor udah gak nyala terus sejak M1)**:** 5 heartbeat hilang berturut-turut = getar putus-putus padahal masih di zona. Pekerja bisa ngira udah aman. Pertimbangin timeout 1,5 detik atau toleransi; ukur packet loss di venue (Audit 01 M6).
- [x] **N9. Open question Spec Sheet masih "tanya di Technical Meeting"** (teks Spec Sheet udah diganti 2 Des; email-nya sendiri tetap tugas tim, lihat Audit 01 M7) soal bawa hardware rakitan, padahal Audit 01 M7 bilang email panitia sekarang. Technical Meeting 18 Jan, 11 hari sebelum final, terlalu mepet kalau jawabannya "gak boleh".
- [x] **N10. SNI:** nempel pod 55–65 g + stiker besar di helm bersertifikat bisa dipertanyakan (modifikasi APD). Kalau ambil saran C3 (helm lengkap milik HelpMet), tulis rencana sertifikasi/kerja sama produsen helm di roadmap. *(2 Des: C3 udah ambil helm lengkap. Ditunda ke sesi proposal)* · **Diselesaikan (2 Des, sesi proposal):** helm SNI dipasok produsen helm, dirakit HelpMet tanpa bor cangkang. Sertifikasi helm + pod bareng produsen pemasok itu, masuk roadmap tahap Produk. Ditulis di Draft Proposal bagian C (C.1, C.5). Roadmap (G.2) belum ditulis, masukin pas nulis bagian itu
- [ ] **N11. Kesan judul** *(2 Des: ditunda ke sesi proposal)***:** "Helm Proyek Pintar Berbasis Computer Vision" kedengeran kayak produk hardware. Tema lomba soal AI. Pertimbangin judul yang naruh AI + manusia di depan, mis. "HelpMet: AI yang Melihat Bahaya dan Memberi Tahu Pekerja yang Tepat".

---

## Cek ulang temuan Audit 01 yang masih open

| Temuan | Status 2 Des | Catatan |
|---|---|---|
| C5 brownout / LM66100 | 🟡 Sebagian | BOM + docs + `HelpMet.sch` udah (2 Des). SVG/PNG belum, rail 3V3 belum diukur |
| M2 kontak pack | Open | Udah masuk PRD (preload ⅔, `esp_reset_reason`), nunggu breadboard |
| M3 I2C kabel | Open (docs ✅) | Semua dokumen 100 kHz + bus recovery (2 Des). Tinggal tes di breadboard |
| M4 MPU6050 | Open (docs ✅) | Semua dokumen ≥ 1 kHz, FIFO, gak pakai interrupt FF (2 Des). Tinggal validasi |
| M6 SPOF + RF venue | Open | RTT/2 udah di PRD + Spec Sheet (2 Des). Channel scan tetap pas check-in |
| M7 aturan hardware pre-built | **Open, mendesak** | Belum ada email (N9) |
| N1 zona koordinat pixel | Open | Masih di PRD §15 |
| N2 panas | Open | Masuk PRD §6.3 (ASA). Belum ada kalimat di proposal |
| N3 VHB di HDPE | Open (primer) | C3 beres 2 Des: helm milik HelpMet, VHB permanen gak masalah. Primer 3M 94 tetap perlu |
| N4 30 helm | ✅ 2 Des | Lewat C4 |
| N5 BSSID roaming | Open | Lebih relevan kalau site pakai mesh (M10) |
| N6 framing latency | ✅ | Udah di PRD Proposal §5, §8 |
| N7 scope web 24 jam | Open, lebih ringan | M8 beres (alat berat/kendaraan replay), whitelist dihapus. Trim web (pairing di-seed, dll.) masih di PRD Produk §15 |
| Prioritas #6 tulis ulang Draft | ✅ 2 Des | Lihat C6 |

---

## Prioritas sebelum 6 Des

1. [x] Putusin **apa yang disewain** (C3: helm lengkap) dan **kamera apa yang dipakai** (C1: kamera zona). 2 Des.
2. [x] Tulis ulang [[Draft Proposal]] ke v2 (C6). C + D udah disamain ke keputusan 2 Des. **A + B belum** (lihat [[Audit 03 - Sinkronisasi PRD]] S1).
3. [x] Cek lisensi dataset Roboflow (M9): CC BY 4.0. 2 Des.
4. [ ] Samain Lean Canvas **setelah** proposal final.
5. [ ] Email panitia soal hardware rakitan (N9 / Audit 01 M7).
6. [x] Rapihin kontrak event helm di [[PRD Produk]] §9 (M6, M7). 2 Des.

Eksplorasi Desember (sebelum final): marker di helm asli (C2), helm bermarker vs kelas `Hardhat` (M4), prop alat berat, latency RTSP kalau mau pakai IP cam.
