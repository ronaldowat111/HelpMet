# PRD Proposal — HelpMet

> Status: v2 (1 Des 2026), hasil wawancara + sesi sinkronisasi dengan Tam. Ini spec buat **dokumen proposal**, bukan produk.
> Draft proposal ([[Draft Proposal]]) ditulis ulang ngikutin dokumen ini. Kalau draft dan PRD beda, yang benar PRD.
> Spec produk + interface contract: [[PRD Produk]]. Sumber: [[Hackvidia Guidebook]], [[Ide dan Keputusan]], [[AI Design]], [[Hardware Design]], [[Electrical Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Audit 01 - Arsitektur Sistem]]
> **v2 (1 Des):** zona dinamis crane (open-vocab / hazard tag) dihapus. Deteksi bahaya ngikutin model open source [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120). Pembeda HelpMet: alert langsung ke helm pekerja yang bersangkutan. Commissioning naik jadi fitur final.

## 1. Tujuan dokumen

Proposal harus bikin juri **lolos-in HelpMet ke 10 besar final**. Caranya: tiap aspek penilaian punya bukti yang gampang ditemuin, dan semua yang dijanjiin bisa dibangun di Hacking Day 24 jam (konsistensi dinilai 10% di final).

**Deliverable:** `<Nama Tim>_Proposal.pdf` · A4 · Times New Roman 12 · spasi 1.5 · margin 1 inci · **maks 10 halaman teks** (cover + lampiran wireframe di luar hitungan) · deadline **6 Des 2026, 23:59 WIB**.

## 2. Pesan utama

> **"Melindungi, bukan mengawasi."**

Satu kalimat yang harus diingat juri. Pesan pendukungnya: **pekerja yang pertama tahu**. Alert ke helm pekerja itu sendiri, bukan laporan ke atasan.

Pesan ini harus **dibuktiin lewat desain di tiap bagian**, gak cuma ditulis di slogan:

| Bagian | Bukti "melindungi, bukan mengawasi" |
|---|---|
| 1. Ringkasan | Kalimat pembuka + penutup pakai framing ini |
| 2. Latar belakang | Solusi yang ada fokus ke pelanggaran dan lapor ke manajemen (contoh nyata: sistem AI CCTV K3 yang kirim notifikasi ke manajemen + simpan gambar pelanggaran). Pekerja gak dikasih tahu |
| 3. Solusi | Alert pertama selalu ke helm pekerja. Pekerja gak perlu ngapa-ngapain. Helm gak merekam apa pun |
| 4. AI | Identitas pakai nomor helm (ArUco), **bukan wajah**. AI dipakai buat persepsi (orang, alat berat, kendaraan, cone, helm), keputusan zona pakai aturan yang bisa diaudit |
| 5. UX | Pekerja gak punya aplikasi, cuma getar + 1 tombol. Dashboard dirancang buat **menolong** (eskalasi), bukan buat cari kesalahan |
| 6. Data | Video dan gambar gak pernah disimpan, **termasuk gambar kejadian**. Cuma log kejadian (nomor helm, zona, waktu). Nama pekerja cuma ada di DB dashboard. Sejalan dengan UU PDP |
| 7. Implementasi | Full lokal, data gak keluar dari site. Metrik dampak = near-miss turun, **bukan** jumlah pelanggaran yang ketangkep |

**Yang dilarang di tulisan:** kata "memantau pekerja", "mendisiplinkan", "menangkap pelanggaran", "surveillance". Ganti jadi "melindungi", "memberi tahu", "membantu petugas K3 menolong".

## 3. Pembaca & gaya

- **Penilai:** campuran akademisi + praktisi. Baca banyak proposal, jadi harus gampang di-skim.
- **Gaya:** semi-formal, bahasa baku, **berbasis cerita**. Dibuka dengan skenario pekerja yang konkret, kalimat pendek, banyak tabel. Tiap bagian dibuka dengan 1–2 kalimat yang langsung jawab "apa poinnya".
- **Kejujuran teknis jadi nilai jual.** Keterbatasan yang udah dihitung (jarak marker, latency, satu pola getar) ditulis terang-terangan beserta mitigasinya. Lebih baik juri baca di proposal daripada nemu sendiri pas Q&A.

## 4. Keputusan yang dipakai proposal (locked)

| Topik | Keputusan |
|---|---|
| Pesan utama | Melindungi, bukan mengawasi |
| Customer utama | **Kontraktor konstruksi menengah–besar.** Early adopter **dikosongin dulu** (di proposal maupun Lean Canvas), lihat §11. Gudang cuma disebut sebagai ekspansi di roadmap |
| Revenue | **Sewa per helm per bulan** (hardware + software + perawatan + ganti baterai), hardware tetap punya HelpMet. **Nilai kontrak = jumlah helm × tarif/helm/bulan × lama kontrak (bulan) + biaya instalasi per site.** Angka tarif belum, dibahas di sesi bisnis khusus (lihat §11) |
| Cost structure | Versi sewa: aset hardware diamortisasi (helm ±Rp240rb + pack cadangan ±Rp60rb, ±24 bulan) · infrastruktur per site (mini PC + AP, dock charger) · instalasi + tarik + refurbish antar kontrak · perawatan & support (ganti baterai, modul rusak/hilang) · lisensi detector + pengembangan + demo/pilot. Batas bawah biaya hardware **±Rp25rb/helm/bulan** (lihat §7.7) |
| Deteksi bahaya (AI) | **Model open source Construction-Hazard-Detection (yihong1120)**, satu model buat semua: orang, alat berat, kendaraan, safety cone, orang tanpa helm. Gak ada training. Lihat §5 |
| Pembeda | Deteksi bahayanya mirip sistem AI CCTV K3 yang udah ada. **Kontribusi HelpMet: alert dikirim langsung ke helm pekerja yang bersangkutan** (identitas ArUco, tanpa wajah), bukan ke manajemen |
| Zona dinamis crane / beban gantung | **Dihapus**, gak masuk final maupun roadmap |
| Aturan bahaya di final | Zona digambar petugas K3 · area dari safety cone · dekat alat berat · dekat kendaraan → helm getar. Orang tanpa helm → eskalasi ke petugas K3. **Semua P0, didemoin live** |
| Pola getar | **Tetap satu pola.** Gak ada pola "sistem putus" (Audit C1 ditolak, jawabannya lihat §8) |
| Model alert | Heartbeat tiap 200 ms selama di zona + `aid`, MQTT **QoS 0**. Helm berhenti sendiri kalau > 1 detik gak ada sinyal. ACK cuma dicatat |
| Alarm area per zona | **Roadmap** (Audit M5) |
| Commissioning awal shift | **Dibangun di final (P0)**: petugas pilih helm N → helm N getar → kamera baca marker N → pekerja tekan tombol. Masuk wireframe + tabel risiko (Audit C2) |
| Tombol belakang | **Tekan 1× = "saya OK" / ACK · tahan 3 detik = SOS.** Gak ada LED, gak ada saklar. Power off = cabut pack |
| Helm demo | **1 helm elektronik + 1 helm biasa bermarker.** Adegan: dua orang jalan, cuma yang masuk zona yang diberi alert |
| Biaya elektronik per helm | **±Rp240rb** (versi produk, termasuk LM66100, tanpa LED/switch) |
| Manajemen risiko | Subbab di bagian 7 |
| Wireframe | **Dibikin tim sendiri**, spec layar di §9 |
| Data lapangan | Belum tentu dapat. Proposal ditulis pakai data sekunder. Slot kutipan disiapin (§10) |

## 5. AI: deteksi bahaya konstruksi + alert personal

Ini jawaban buat pertanyaan juri yang paling mungkin: *"Ini geofencing pakai kamera doang ya?"* Jawabannya: bukan. AI-nya **melihat bahaya** (alat berat, kendaraan, area yang dibatasi cone), bukan cuma orang.

**Model:** [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120). YOLO yang di-fine-tune ke foto proyek konstruksi, lisensi AGPL-3.0. Kelas yang dipakai: `Person`, `NO-Hardhat`, `Hardhat`, `machinery`, `vehicle`, `Safety Cone`. Kelas rompi/masker **gak dipakai** (itu cek pelanggaran, bukan perlindungan).

| Aturan | Bahaya | Cara zona dibentuk | Output |
|---|---|---|---|
| **Zona gambar** | Bahaya diam: tepi lantai terbuka, bawah perancah, galian | Petugas K3 gambar poligon di dashboard | Helm getar |
| **Area cone** | Area yang dibatasi cone di lapangan | **AI** deteksi safety cone, cone yang berdekatan dikelompokin jadi area. Petugas cukup taruh cone kayak biasa | Helm getar |
| **Dekat alat berat** | Radius putar excavator / loader | **AI** deteksi `machinery`, zona = radius di sekitarnya, ikut gerak | Helm getar |
| **Dekat kendaraan** | Area mundur / lintasan truk | **AI** deteksi `vehicle`, zona = radius di sekitarnya, ikut gerak | Helm getar |
| **Tanpa helm** | Orang yang gak bisa digetarin | **AI** deteksi `NO-Hardhat` di zona | Eskalasi ke petugas K3 |

**Narasi wajib:** sistem AI CCTV K3 yang udah ada (termasuk proyek open source yang modelnya kami pakai) berhenti di **melaporkan ke manajemen** dan menyimpan gambar pelanggaran. HelpMet mengambil persepsi yang sama, lalu **menyampaikannya ke orang yang sedang terancam**, lewat getar di helmnya sendiri, tanpa menyimpan gambar. Kredit ke proyek asal ditulis jelas.

**Framing tanpa helm:** orang tanpa helm gak bisa dikasih getar, jadi petugas K3 perlu tahu supaya bisa **menolong**, bukan supaya bisa **menegur**. Gak ada gambar yang disimpan.

**Batas klaim:**
- Zona alat berat / kendaraan = radius di koordinat gambar. Gak ngeklaim estimasi 3D atau jarak dalam meter.
- Akurasi model (mAP50-95 0,48 di varian n sampai 0,67 di varian x) adalah angka validasi dari pembuatnya, bukan hasil uji kami. Proposal nulis target uji sendiri (§7.4).
- Gak ngeklaim bisa bikin pekerja **menghindar** dari benda yang udah jatuh (lihat §8).

## 6. Anggaran halaman

Total 10 halaman teks. Bobot penilaian preliminary jadi patokan alokasi.

| Bagian | Halaman | Aspek nilai yang diangkat |
|---|---|---|
| 1. Ringkasan Eksekutif | 0,75 | Semua (kesan pertama) |
| 2. Latar Belakang & Analisis Masalah | 1,5 | Pemahaman Masalah & Relevansi Tema (20%) |
| 3. Deskripsi Solusi | 1,75 | Inovasi & Kualitas Solusi (20%) |
| 4. Implementasi AI | 2 | Rancangan Implementasi AI (20%) |
| 5. Desain UX & Wireframe | 1 (+ lampiran) | Inovasi & Kualitas Solusi (20%) |
| 6. Rencana Data | 0,75 | Rancangan Implementasi AI (20%) |
| 7. Implementasi, Dampak, Keberlanjutan | 2,25 | Kelayakan Bisnis (15%) + Potensi Dampak (15%) |

## 7. Requirement per bagian

### 7.1 Ringkasan Eksekutif
- **Harus ada:** masalah (1 angka paling kuat), solusi dalam 2 kalimat, pembeda (alert personal ke helm + tanpa wajah + AI yang melihat bahaya), customer, model bisnis, dampak.
- Ditutup dengan kalimat "melindungi, bukan mengawasi".
- **Jangan:** detail teknis (YOLO, MQTT) di sini.

### 7.2 Latar Belakang & Analisis Masalah
- **Dibuka dengan skenario pekerja konkret** (1 paragraf pendek, mis. pekerja lewat di belakang excavator yang lagi mundur karena jalan pintas ke gudang material). Kalau dapat kutipan lapangan, pakai di sini (§10).
- **Angka:** total kecelakaan kerja nasional, porsi konstruksi, penyebab (jatuh + tertimpa / tertabrak), pembanding global OSHA "Fatal Four" (termasuk *struck-by* kendaraan/alat berat). Semua angka **harus diverifikasi** ke sumber primer (§10).
- **Akar masalah (3):** bahaya yang bergerak (alat berat, kendaraan) · pengawasan manusia gak bisa skala · peringatan gak sampai ke orang yang tepat.
- **Tabel solusi yang ada vs celahnya:** rambu, mandor, CCTV biasa, AI CCTV deteksi bahaya/APD (lapor ke manajemen, simpan gambar; contoh: Construction-Hazard-Detection), tag UWB/BLE, smart helmet. Celah yang diisi: belum ada yang **melihat bahaya dan langsung memberi tahu pekerja yang bersangkutan**.
- **Relevansi subtema:** AI for Health & Wellbeing, karena mencegah cedera, bukan mengobati.

### 7.3 Deskripsi Solusi
- 3 komponen: CV server, helm HelpMet, dashboard petugas K3.
- **Alur utama** bernomor (awal shift: commissioning helm → petugas K3 aktifkan zona / pasang cone → pekerja mendekat ke zona atau alat berat → CV kenali nomor helm → hanya helm itu getar < 1 detik → berhenti setelah keluar → orang yang gak bisa diberi alert dieskalasi ke petugas K3).
- Fitur helm: getar (1 pola) · deteksi benturan/jatuh + countdown SOS 10 detik · deteksi helm dipakai · baterai hot-swap 1 shift. Tombol: 1× OK, tahan 3 detik SOS. Tanpa LED, tanpa saklar.
- **Prinsip human-centered:** pekerja yang pertama tahu · tanpa wajah, tanpa rekaman, tanpa gambar pelanggaran · gak nambah beban kerja (zona cukup dari cone) · getar karena proyek bising · cangkang helm SNI gak dibor.
- **Tabel pembeda** vs smart helmet biasa & AI CCTV K3 biasa.
- **Hapus** dari draft lama: paragraf pola getar kedua, alarm area sebagai fitur inti, zona dinamis beban crane.

### 7.4 Implementasi AI
- Domain: computer vision (deteksi objek, multi-object tracking, identifikasi berbasis marker).
- **Tabel pipeline:** deteksi (orang + bahaya, satu model) → tracking → decode ArUco → identity resolver → zone engine (zona gambar, area cone, radius alat berat/kendaraan) → alert manager.
- **Deteksi bahaya + alert personal** (§5) jadi subbab sendiri, ini hero-nya. Kredit model asal ditulis.
- **"Kenapa AI, dan di mana AI sengaja gak dipakai"**: AI buat persepsi (orang, bahaya). Identitas pakai ArUco (deterministik, tanpa biometrik), keputusan zona pakai geometri yang bisa diaudit. Langsung nyambung ke tema "kapan dan sejauh mana AI perlu dipakai".
- **Keterbatasan yang udah dihitung:** tabel jarak baca marker (kotak hitam 6 cm ±3 m, 12 cm ±5 m di 1080p; demo pakai marker atas ≥ 10 cm di ±3 m), latency < 500 ms, foot point ketutup, zona alat berat 2D.
- **Target evaluasi** (recall masuk zona ≥ 95%, salah helm ≥ 98% benar, eskalasi 100%, latency p95 ≤ 250 ms) + daftar skenario uji. Tambah: **[TBD, usulan: deteksi cone / alat berat / kendaraan recall ≥ 90% di skenario demo; orang tanpa helm di zona → eskalasi 100%]**.

### 7.5 Desain UX & Wireframe
- Tabel 3 user: pekerja, petugas K3, manajer proyek.
- **Pengalaman pekerja:** gak ada aplikasi. Awal shift: helm getar sekali, tekan tombol (commissioning). Getar = keluar dari area. Habis jatuh: tekan 1× kalau OK, diam 10 detik = SOS otomatis. Tahan 3 detik = SOS manual. Baterai habis = tukar pack di pos.
- **Pengalaman petugas K3:** commissioning helm awal shift, gambar zona atau cukup pasang cone, atur aturan alat berat/kendaraan, tangani eskalasi.
- Referensi ke wireframe di lampiran (§9). Tiap gambar dikasih caption 1 kalimat.

### 7.6 Rencana Data
- **Tabel sumber:** model pretrained Construction-Hazard-Detection (yihong1120, AGPL-3.0, dataset Roboflow, **lisensi dataset dicek**) · ArUco (tanpa data) · video evaluasi rekaman sendiri dengan persetujuan · data uji sensor (jatuh ke matras, pakai-lepas 5 orang).
- **Pengelolaan:** video dan gambar gak pernah disimpan (termasuk gambar kejadian), cuma log kejadian · nama cuma di DB dashboard · data tinggal di site · video evaluasi dihapus setelah evaluasi · prinsip UU PDP No. 27/2022 (minimisasi data, pembatasan tujuan).

### 7.7 Rancangan Implementasi, Dampak, Keberlanjutan
- **Tech stack** (tabel) + **diagram arsitektur** (gambar, dihitung halaman, jadi kecil aja).
- Prinsip: jalur alert gak lewat dashboard · full lokal · helm berhenti getar sendiri kalau sinyal hilang > 1 detik.
- **Kelayakan:** teknis, biaya per helm (±Rp240rb elektronik), pakai CCTV yang ada, daya ±10 jam per pack, batas 30 helm per site (dictionary ArUco) + solusinya.
- **Model bisnis:** customer, revenue (sewa per helm per bulan + instalasi), rumus nilai kontrak (jumlah helm × tarif × lama kontrak + instalasi), alasan sewa cocok buat kontraktor (jumlah pekerja & lama proyek udah ketahuan dari awal, helm balik dan dipakai lagi di proyek berikutnya), cost (tabel 5 komponen, termasuk refurbish antar kontrak dan lisensi AGPL model/Ultralytics), channel, value bagi pembeli. Harga **[TBD dari sesi bisnis]**.
- **Hitungan biaya hardware per helm per bulan** (batas bawah tarif): hardware (240rb + 60rb) ÷ 24 bulan ±Rp12,5rb · ganti baterai (LiPo ±300–500 siklus, 2 pack/tahun) ±Rp10rb · cadangan rusak/hilang 10%/tahun ±Rp2,5rb · **total ±Rp25rb**. Belum termasuk tenaga kerja, support, biaya per site.
- **Manajemen risiko** (tabel, §8).
- **Roadmap:** prototype (Des–Jan, eksplorasi, gak dibawa ke final) → MVP Hacking Day → pilot 1 site konstruksi (multi-kamera, kalibrasi jarak dalam meter) → produk (PCB custom, IP54, integrasi produsen helm, alarm area, ekspansi ke gudang).
- **Dampak + metrik pilot:** kejadian masuk zona per minggu (turun), waktu di zona, % helm aktif dipakai, waktu respons eskalasi. **Bukan** jumlah pelanggaran.
- **Tabel konsistensi dengan Lean Canvas.**

## 8. Manajemen risiko (isi subbab 7)

| Risiko | Dampak | Mitigasi di proposal |
|---|---|---|
| Sistem mati (CV, kamera, WiFi, baterai) dan helm diam | Pekerja ngira aman | Helm tetap **satu pola getar** (keputusan tim: kesederhanaan buat pekerja). Kompensasinya: CV kirim heartbeat kesehatan, dashboard langsung merah, helm offline kedeteksi < 15 detik, petugas K3 diberi tahu. **Ditulis terang-terangan** sebagai keterbatasan + pelatihan pekerja: "helm adalah lapisan tambahan, bukan pengganti rambu" |
| Helm yang salah yang getar (stiker, firmware, pairing gak cocok) | Orang yang terancam gak dapat alert | **Commissioning awal shift (fitur final):** petugas pilih helm N → helm N getar → kamera harus baca marker N → pekerja tekan tombol. Nomor di stiker, firmware, dan orang jadi dipastikan cocok |
| Marker gak kebaca (jarak, sudut, blur) | Orang di zona gak teridentifikasi | Marker lebih besar, crop + upscale kepala, identitas "lengket" dari tracking, orang tak dikenal di zona dieskalasi. Roadmap: kamera per zona, IMU matching |
| ID ketuker pas dua orang papasan | Alert ke orang yang salah | ByteTrack + konfirmasi ulang marker + aturan konflik |
| Alert fatigue (pekerja yang memang tugasnya di zona / dekat alat berat digetarin terus) | Pekerja cuek / lepas helm | Hysteresis, whitelist pekerja berwenang per zona (mis. operator, signalman), jadwal aktif zona |
| Orang tanpa helm di zona | Gak bisa digetarin | Deteksi tanpa helm → eskalasi ke petugas K3. Roadmap: alarm area per zona |
| Latency gak cukup buat menghindar benda jatuh | Klaim berlebihan | Diposisikan sebagai **pencegahan** (berhenti sebelum masuk area), bukan menghindar |
| Tombol kepencet pas panik | Helm mati | Power off bukan lewat tombol (cabut pack). Tahan tombol = SOS, bukan mati |
| Model salah deteksi alat berat / kendaraan / cone | Alert palsu / bahaya kelewat | Zona gambar tetap jalan sebagai lapisan dasar, threshold confidence, evaluasi per kelas di lokasi sebelum dipakai |
| Lisensi model & Ultralytics (AGPL-3.0) buat komersial | Biaya / hukum | Lisensi enterprise, atau ganti ke detector Apache-2.0 yang dilatih ulang. Masuk Cost Structure |

## 9. Spec wireframe (buat tim)

Low-fidelity, hitam-putih, cukup kotak + label. Taruh di lampiran, tiap layar 1 caption.

| # | Layar | Isi minimum |
|---|---|---|
| 1 | **Live view + zona** | Video CCTV, kotak tiap orang + nomor helm, poligon zona gambar, **area cone dan radius alat berat/kendaraan (beda gaya garis)**, orang di zona berwarna/ditandai. Panel samping: "Di zona sekarang" |
| 2 | **Editor zona gambar** | Snapshot kamera, klik titik poligon, nama zona, toggle aktif. Daftar zona |
| 3 | **Pengaturan aturan bahaya** | Toggle + parameter: area cone (on/off), dekat alat berat (radius), dekat kendaraan (radius), eskalasi tanpa helm (on/off) |
| 4 | **Feed alert + eskalasi** | Daftar kejadian (waktu, helm, zona/aturan). Banner eskalasi kritis (orang tak dikenal / tanpa helm di zona, SOS, jatuh) + tombol "Tangani" |
| 5 | **Status helm** | Kartu per helm: online/offline, baterai, dipakai/tidak, nama pekerja, status commissioning |
| 6 | **Commissioning awal shift** | Pilih helm N → "Tes getar" → centang 3 langkah: helm getar, kamera baca marker N, pekerja tekan tombol → status lulus/gagal |
| 7 | **Pengalaman pekerja (helm)** | Diagram helm: posisi pod, tombol, modul getar di dahi + tabel aksi (getar, tekan 1×, tahan 3 detik). Boleh pakai render Blender |

Wireframe **gak boleh** nampilin: foto wajah, galeri gambar pelanggaran, ranking/skor pelanggaran per pekerja, apa pun yang kesannya "rapor" pekerja.

## 10. Data & fakta

| Fakta | Angka | Sumber | Status |
|---|---|---|---|
| Kecelakaan kerja 2022 → 2023 | 298.137 → 370.747 | Kemnaker (via BPJS/Kontan) | Verifikasi ke sumber primer |
| Kecelakaan kerja 2025 | 319.224 klaim, 9.834 meninggal, 4.133 cacat | Menaker via Antara | Verifikasi |
| BPJS 2024 | ±141 ribu kasus | BPJS Ketenagakerjaan | Beda metode dengan Kemnaker. Pilih satu seri, jangan dicampur |
| Porsi konstruksi | ±32% (2018), 31,9% (2015) | Kemnaker via Republika / jurnal | Data lama, cari yang lebih baru |
| Penyebab di konstruksi | Jatuh 26%, terbentur 12%, tertimpa 9% (2015) | Kemnaker via Republika | Data lama |
| Global | Jatuh ±33–39%, tertimpa / tertabrak benda ±9–11% kematian konstruksi | OSHA / CPWR | Pakai satu tahun yang jelas. Cari porsi *struck-by vehicle/equipment* |
| Model deteksi | mAP50-95 0,48 (n) – 0,67 (x), validasi | Model card yihong1120 | Angka pembuat, bukan uji kami |

**Slot data lapangan (opsional, kalau sempat sebelum 6 Des).** Wawancara 10 menit ke pekerja / mandor / petugas K3:
1. Area mana di proyek yang paling sering bikin was-was?
2. Pernah lihat atau ngalamin hampir kena alat berat / kendaraan / benda jatuh? Ceritain.
3. Gimana biasanya pekerja tahu suatu area lagi bahaya? (cone, rambu, teriakan?)
4. Kalau ada helm yang getar pas masuk area bahaya, kepake gak? Apa yang bikin risih?
5. Gimana perasaan kalau ada kamera AI di proyek? Apa bedanya kalau kamera cuma kenal nomor helm, bukan wajah, dan gak nyimpen gambar?

Minta izin buat dikutip (boleh anonim, cukup jabatan). Satu kutipan masuk §7.2, satu lagi masuk §7.3 atau §7.5.

## 11. Yang masih terbuka

- [ ] **Nama tim + anggota** (cover)
- [ ] **Harga sewa per helm per bulan.** Sesi bisnis khusus. Model & rumus kontrak udah locked (§4), cost floor ±Rp25rb/helm/bulan (§7.7). Yang belum: angka tarif, biaya instalasi per site, **minimal lama kontrak** (usulan: 3 bulan, biar setup gak rugi di kontrak pendek), **tier diskon** jumlah helm / kontrak panjang, harga mini PC + AP (belum ada di dokumen). Harga harus sama di Lean Canvas
- [ ] **Lean Canvas (FigJam) masih pakai model jual.** Revenue Streams diganti jadi sewa per helm/bulan + instalasi. Cost Structure: angka ±Rp240rb, hapus "sensor suhu" (gak ada di BOM), ganti "kamera" jadi "mini PC + AP" (CCTV pakai yang ada), tambah refurbish antar kontrak, pack cadangan + dock, lisensi detector, akuisisi customer. UVP "proyek kecil" vs customer "menengah-besar" disamain
- [ ] **Prop demo live alat berat / kendaraan.** Model dilatih pakai foto proyek asli. Uji di Desember (eksplorasi) pakai mainan RC / miniatur excavator & truk. Kalau gak kebaca: fallback video replay, dan proposal gak janjiin demo live alat berat
- [ ] **Lisensi dataset Roboflow** model yihong1120 (aturan lomba: aset open source / public domain)
- [ ] Metrik target deteksi bahaya (usulan: recall cone / alat berat / kendaraan ≥ 90% di skenario demo)
- [ ] Kompetitor komersial spesifik yang mau disebut namanya (selain proyek yihong1120)
- [ ] Calon mitra pilot (kalau ada)
- [ ] **Early adopter.** Sengaja dikosongin dulu (2 Des), di proposal dan di sticky Early Adopters Lean Canvas. Jangan diisi sebelum tim mutusin
- [ ] Kutipan lapangan (opsional)
- [ ] Verifikasi semua angka di §10

## 12. Checklist sebelum submit

- [ ] 7 bagian guidebook ada, urutan sama
- [ ] ≤ 10 halaman teks di format final (TNR 12, 1.5, margin 1 inci)
- [ ] Kata "melindungi, bukan mengawasi" muncul di ringkasan, solusi, dan penutup. Gak ada kata "memantau pekerja" / "pelanggaran" sebagai tujuan
- [ ] AI melihat bahaya (cone, alat berat, kendaraan, tanpa helm) dijelasin, model asal dikasih kredit, pembeda (alert ke helm) jelas
- [ ] Gak ada fitur yang dijanjiin di final tapi gak ada di §4 (pola getar kedua, alarm area = roadmap; zona dinamis crane = dihapus)
- [ ] Tombol: 1× OK, tahan 3 detik SOS, di semua tempat. Gak ada LED / saklar
- [ ] Commissioning awal shift ada di alur, wireframe, dan tabel risiko
- [ ] Demo: 1 helm elektronik + 1 helm bermarker
- [ ] Biaya ±Rp240rb per helm di semua tempat
- [ ] Customer, revenue, cost, metric **sama persis** dengan Lean Canvas
- [ ] Semua angka punya sumber di daftar pustaka (termasuk model yihong1120)
- [ ] Wireframe 7 layar ada di lampiran
- [ ] Nama file `<Nama Tim>_Proposal.pdf`
