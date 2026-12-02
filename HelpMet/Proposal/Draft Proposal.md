# Draft Proposal — HelpMet

> Status: **draft v2 (2 Des 2026)**, ditulis ulang ngikutin [[PRD Proposal]] v2. Kalau draft ini beda sama PRD, yang benar PRD.
> Format final: A4, Times New Roman 12, spasi 1.5, margin 1 inci, **maks 10 halaman teks** (cover + lampiran wireframe gak dihitung). File: `<Nama Tim>_Proposal.pdf`.
> Anggaran halaman ikut [[PRD Proposal]] §6. Draft ini ±3.800 kata, cek ulang panjangnya di format final.
> Tanda **[TANYA]** = butuh keputusan tim. Tanda **[VERIFIKASI]** = angka dari sumber sekunder, cek ke sumber asli sebelum submit. Tanda **[TBD]** = nunggu sesi bisnis.
> Sumber: [[PRD Proposal]], [[PRD Produk]], [[AI Design]], [[Web Stack]], [[Hardware Design]], [[K3 Smart Helmet — Product Spec Sheet]], [[Audit 01 - Arsitektur Sistem]], [[Audit 02 - Produk, Bisnis & Konsistensi]]
> **Belum diputusin, ngaruh ke teks** (Audit 02): kamera yang dipakai (CCTV yang ada vs kamera zona, C1) · yang disewain kit atau helm lengkap (C3) · pseudonimisasi log (C5). Teks di bawah masih pakai keputusan locked, bagian yang kena ditandai [TANYA].

---

## Cover (tidak dihitung halaman)

- Judul: **HelpMet: AI yang Melihat Bahaya di Proyek Konstruksi dan Langsung Memberi Tahu Pekerja yang Terancam**
- Subtema: AI for Health & Wellbeing
- Nama tim: **[TANYA]**
- Anggota + NIM + jurusan + universitas: **[TANYA]**
- Hackvidia, Arkavidia 11.0 — HMIF ITB, 2026

---

## 1. Ringkasan Eksekutif

Sepanjang 2025 tercatat 319.224 klaim kecelakaan kerja di Indonesia, 9.834 di antaranya berujung kematian **[VERIFIKASI]**. Konstruksi menyumbang porsi terbesar, dan banyak kejadiannya berawal dari hal sederhana: pekerja berada di tempat yang salah pada saat yang salah, misalnya di belakang excavator yang sedang mundur, di jalur truk material, atau di tepi galian. Rambu dan teguran mandor tidak bisa menjangkau semua titik sepanjang shift.

HelpMet adalah sistem pencegahan yang **melihat bahaya dan memberi tahu orang yang sedang terancam**. Kamera di lokasi proyek dijalankan bersama model AI yang mengenali orang, alat berat, kendaraan, dan area yang dibatasi safety cone. Begitu seorang pekerja masuk ke area berbahaya, **hanya helm pekerja itu** yang bergetar dalam waktu kurang dari satu detik, dan berhenti setelah ia keluar. Orang yang tidak bisa diberi getaran, misalnya yang tidak memakai helm, diteruskan ke petugas K3 agar bisa segera ditolong.

Yang membedakan HelpMet dari sistem AI CCTV K3 yang sudah ada: peringatan pertama selalu sampai ke pekerja, bukan ke atasan. Identitas memakai nomor helm, bukan wajah, dan tidak ada video maupun gambar yang disimpan. Model bisnisnya adalah sewa per helm per bulan untuk kontraktor konstruksi menengah–besar, dengan biaya elektronik ±Rp240 ribu per helm.

**HelpMet melindungi, bukan mengawasi.**

---

## 2. Latar Belakang dan Analisis Masalah

### 2.1 Skenario

> Pukul 10 pagi, seorang tukang memotong jalan ke gudang material lewat belakang excavator yang sedang bekerja. Operator tidak melihatnya di kaca spion, dan suara alarm mundur tenggelam di antara bunyi mesin lain. Tidak ada yang salah dengan rambu di proyek itu. Peringatannya saja yang tidak sampai ke orang yang tepat, pada detik yang tepat.

**[TANYA]** Kalau dapat kutipan lapangan (PRD Proposal §10), taruh di sini.

### 2.2 Skala masalah

- Kecelakaan kerja nasional naik dari 298.137 kasus (2022) ke 370.747 kasus (2023). Pada 2025 tercatat 319.224 klaim dengan 9.834 kematian dan 4.133 cacat. **[VERIFIKASI, pilih satu seri: Kemnaker. Jangan dicampur dengan BPJS 2024 ±141 ribu]**
- Konstruksi menyumbang sekitar 32% kecelakaan kerja (2018). **[VERIFIKASI, cari data lebih baru]**
- Penyebab terbanyak di konstruksi: jatuh dari ketinggian (26%), terbentur (12%), dan tertimpa benda (9%) (Kemnaker, 2015). **[VERIFIKASI]**
- Secara global, OSHA memasukkan **tertabrak** (*struck-by*) kendaraan, alat berat, dan benda ke dalam empat penyebab kematian terbanyak di konstruksi ("Fatal Four"), bersama jatuh. **[VERIFIKASI: ambil satu tahun, cari porsi struck-by vehicle/equipment]**

HelpMet menyasar bahaya yang **bisa dilihat kamera**: tertabrak alat berat dan kendaraan, masuk area yang sudah dibatasi, dan tepi galian atau bukaan lantai di area pandang kamera. Untuk jatuh dari ketinggian di luar pandang kamera, helm mempercepat respons lewat deteksi jatuh, bukan mencegahnya.

### 2.3 Akar masalah

1. **Bahaya yang bergerak.** Excavator berputar, truk mundur, area cone dipindah sepanjang hari. Rambu statis tidak mengikuti, sehingga pekerja terbiasa mengabaikannya.
2. **Pengawasan manusia tidak bisa skala.** Satu petugas K3 atau mandor menjaga puluhan pekerja di area yang luas. Teguran hanya terjadi kalau kebetulan terlihat.
3. **Peringatan tidak sampai ke orang yang tepat.** Alarm area berbunyi untuk semua orang dan cepat diabaikan di proyek yang bising. Pekerja yang benar-benar terancam tidak mendapat sinyal personal.

### 2.4 Solusi yang sudah ada dan celahnya

| Solusi | Cara kerja | Celah |
|---|---|---|
| Rambu, garis pembatas, safety induction | Statis, mengandalkan kepatuhan | Tidak mengikuti bahaya yang bergerak |
| Mandor / petugas K3 | Teguran langsung | Tidak skala, bergantung pada perhatian satu orang |
| CCTV biasa | Rekaman untuk investigasi | Reaktif, dilihat setelah kejadian |
| AI CCTV deteksi bahaya / APD (mis. proyek open source Construction-Hazard-Detection) | Mendeteksi bahaya dan pelanggaran APD, mengirim notifikasi ke manajemen, menyimpan gambar | Pekerja yang terancam tidak diberi tahu. Fokus pada pelaporan ke atasan |
| Tag UWB / BLE | Tag di pekerja, anchor per area | Butuh anchor tambahan, tidak bisa "melihat" orang tanpa tag maupun bahaya yang bergerak |
| Smart helmet komersial | Sensor di helm (jatuh, gas, lokasi) | Helm tidak tahu bahaya di sekitarnya |

**Celah yang diisi HelpMet:** belum ada sistem yang **melihat bahaya** di lingkungan lalu **langsung memberi tahu pekerja yang bersangkutan**.

**[TANYA]** Kompetitor komersial spesifik yang mau disebut namanya?

### 2.5 Relevansi subtema

AI for Health & Wellbeing: HelpMet mencegah cedera sebelum terjadi, bukan mengobati setelahnya.

---

## 3. Deskripsi Solusi

### 3.1 Gambaran umum

HelpMet terdiri dari tiga komponen yang terhubung lewat jaringan lokal di lokasi proyek:

1. **CV server** yang membaca kamera, mendeteksi orang dan bahaya, mengenali nomor helm, dan memutuskan siapa yang berada di area berbahaya.
2. **Helm HelpMet**: helm proyek ditambah pod elektronik kecil di belakang dan modul getar di sweatband dahi.
3. **Dashboard petugas K3** untuk commissioning helm, mengatur zona dan aturan bahaya, serta menangani eskalasi.

**Alur utama:**
1. **Awal shift, commissioning.** Petugas K3 memilih helm N di dashboard, helm N bergetar, kamera membaca marker N, dan pekerja menekan tombol. Nomor di stiker, perangkat, dan orangnya dipastikan cocok.
2. **Petugas menyiapkan area.** Petugas menggambar zona untuk bahaya diam (tepi galian, bawah perancah) atau cukup memasang safety cone seperti biasa. Zona di sekitar alat berat dan kendaraan dibentuk otomatis.
3. **Pekerja mendekat ke bahaya.** Pekerja helm nomor 3 berjalan ke belakang excavator.
4. **AI mengenali situasinya.** Kamera melihat orang, membaca nomor helm 3, dan melihat posisinya masuk zona di sekitar alat berat.
5. **Hanya helm nomor 3 yang bergetar**, dalam waktu kurang dari satu detik. Pekerja lain yang tidak masuk zona tidak merasakan apa pun.
6. **Getar berhenti** setelah pekerja keluar dari zona.
7. **Eskalasi.** Orang di zona yang tidak bisa diberi getaran (tanpa helm, marker tidak terbaca) diteruskan ke petugas K3 agar bisa ditolong.

### 3.2 Aturan bahaya

| Aturan | Bahaya | Cara zona dibentuk | Tindakan |
|---|---|---|---|
| Zona gambar | Tepi lantai terbuka, bawah perancah, galian | Petugas K3 menggambar poligon di dashboard | Helm bergetar |
| Area cone | Area yang dibatasi cone di lapangan | AI mendeteksi safety cone, cone berdekatan dikelompokkan jadi area | Helm bergetar |
| Dekat alat berat | Radius putar excavator / loader | AI mendeteksi alat berat, zona ikut bergerak | Helm bergetar |
| Dekat kendaraan | Lintasan dan area mundur truk | AI mendeteksi kendaraan, zona ikut bergerak | Helm bergetar |
| Tanpa helm | Orang yang tidak bisa digetarkan | AI mendeteksi orang tanpa helm di zona | Eskalasi ke petugas K3 |

### 3.3 Fitur helm

| Fitur | Cara kerja | Kenapa penting |
|---|---|---|
| Getar di area bahaya | Motor getar di sweatband dahi, **satu pola** | Tetap terasa di proyek yang bising, tanpa layar atau suara |
| Deteksi benturan dan jatuh | Accelerometer mendeteksi benturan, serta pola jatuh bebas lalu benturan | Petugas K3 langsung mendapat notifikasi. Setelah jatuh ada hitung mundur 10 detik sebelum SOS otomatis |
| Deteksi helm dipakai | Sensor IR proximity di dahi | Helm yang tidak dipakai tidak bisa menyampaikan getaran, jadi dashboard perlu tahu |
| Satu tombol di belakang | **Tekan 1× = "saya OK"**, **tahan 3 detik = SOS** | Tidak ada LED dan saklar. Helm hanya mati kalau pack dicabut, jadi tombol yang terpencet saat panik tidak mematikan helm |
| Baterai hot-swap | Pack ±500 mAh, di-charge di dock pos K3 | Satu pack ±10 jam, cukup satu shift |

### 3.4 Prinsip human-centered

- **Pekerja yang pertama tahu.** Alert pertama selalu ke helm pekerja, bukan laporan ke atasan.
- **Tanpa wajah, tanpa rekaman, tanpa gambar pelanggaran.** Sistem hanya mengenal nomor helm. Video diproses di memori lalu dibuang. Tidak ada foto kejadian yang disimpan. **[TANYA: Audit 02 C5, log setelah shift dipseudonimkan + laporan per zona?]**
- **Tidak menambah beban kerja.** Pekerja cukup memakai helm. Petugas cukup memasang cone seperti biasa, zona alat berat dan kendaraan terbentuk sendiri.
- **Getar, bukan suara.** Proyek bising dan banyak pekerja memakai pelindung telinga.
- **Cangkang helm ber-SNI tidak dibor.** Pod ditempel, kabel lewat bawah tepi helm.

### 3.5 Pembeda

| | Smart helmet biasa | AI CCTV K3 biasa | **HelpMet** |
|---|---|---|---|
| Melihat bahaya di lingkungan | ✗ | ✓ | ✓ |
| Memberi tahu pekerja yang terancam | ✗ | ✗ (ke manajemen) | ✓ (hanya helm yang bersangkutan) |
| Identitas | — | Sering pakai wajah | Nomor helm |
| Menyimpan gambar pelanggaran | — | Ya | Tidak |
| Jalan tanpa internet | Tergantung | Sering butuh cloud | ✓ Full lokal |

---

## 4. Implementasi AI

### 4.1 Domain

Computer vision real-time: deteksi objek (orang dan bahaya), pelacakan multi-objek, dan identifikasi berbasis marker.

### 4.2 Pipeline

| Tahap | Teknik | Peran |
|---|---|---|
| Deteksi orang + bahaya | Model open source Construction-Hazard-Detection (yihong1120, YOLO), satu model | Orang, orang tanpa helm, alat berat, kendaraan, safety cone |
| Pelacakan | ByteTrack | ID stabil antar-frame untuk orang, alat berat, kendaraan |
| Identifikasi helm | Decode marker ArUco (OpenCV), seluruh frame + crop kepala yang diperbesar | Membaca nomor helm |
| Identity resolver | Voting per track, identitas "lengket", aturan konflik | Memastikan alert sampai ke helm yang benar |
| Zone engine | Posisi kaki di dalam zona gambar, area cone, atau radius alat berat/kendaraan, dengan hysteresis | Menentukan siapa yang terancam tanpa kedip di pinggir zona |
| Alert manager | Sinyal ke helm tiap 200 ms selama di zona, eskalasi, commissioning | Getar berhenti sendiri kalau sinyal hilang lebih dari 1 detik |

### 4.3 Deteksi bahaya dan alert personal

Model Construction-Hazard-Detection dikembangkan yihong1120 dan dilatih pada foto proyek konstruksi (lisensi AGPL-3.0). Kami memakai kelas orang, helm, tanpa helm, alat berat, kendaraan, dan safety cone. Kelas rompi dan masker sengaja tidak dipakai karena itu pemeriksaan kepatuhan, bukan perlindungan. Tidak ada pelatihan model dari nol.

Sistem AI CCTV K3 yang sudah ada, termasuk proyek yang modelnya kami pakai, berhenti di **melaporkan ke manajemen** dan menyimpan gambar. HelpMet mengambil persepsi yang sama lalu **menyampaikannya ke orang yang sedang terancam**, lewat getar di helmnya sendiri, tanpa menyimpan gambar.

- **Area cone:** cone yang berdekatan (minimal 3) dikelompokkan, zonanya adalah area di antara titik bawah cone ditambah margin. Posisi dihaluskan agar zona tidak berkedip.
- **Alat berat dan kendaraan:** zona berupa elips di lantai di sekitar objek, ikut bergerak bersama objeknya.
- **Orang tanpa helm** tidak mungkin digetarkan, sehingga petugas K3 perlu tahu agar bisa **menolong**. Tidak ada gambar yang disimpan.

### 4.4 Kenapa AI, dan di mana AI sengaja tidak dipakai

- **AI untuk persepsi.** Alat berat dan kendaraan bergerak, cone dipindah. Zona yang mengikuti bahaya seperti ini tidak mungkin digambar ulang manual sepanjang hari.
- **Tag UWB/BLE** hanya tahu posisi tag. Kamera bisa melihat bahayanya dan juga orang yang tidak membawa apa pun.
- **Identitas tanpa AI.** Nomor helm dibaca lewat marker ArUco, algoritma deterministik yang tidak butuh data latih dan tidak memakai biometrik.
- **Keputusan tanpa AI.** Masuk atau keluar zona diputuskan aturan geometri yang bisa diaudit, bukan model yang tidak bisa dijelaskan.

AI dipakai tepat di bagian yang membutuhkan persepsi, sesuai pertanyaan tema: kapan dan sejauh mana AI perlu dipakai.

### 4.5 Keterbatasan yang sudah dihitung

| Keterbatasan | Angka | Mitigasi |
|---|---|---|
| Jarak baca marker (1080p) | Kotak hitam 6 cm ±3 m, 12 cm ±5 m | Demo: marker atas ≥ 10 cm, kamera ±3 m, crop + upscale kepala. Lokasi nyata: kamera per zona / resolusi lebih tinggi **[TANYA: Audit 02 C1]**, roadmap IMU matching |
| Latency | Target < 500 ms ujung ke ujung, CV p95 ≤ 250 ms | Cukup untuk mencegah orang **berjalan masuk**, tidak cukup untuk menghindari benda yang sudah jatuh. HelpMet adalah alat pencegahan |
| Posisi kaki tertutup | — | Ditandai confidence rendah |
| Zona alat berat / kendaraan | Radius di koordinat gambar | Tidak mengklaim jarak dalam meter. Kalibrasi meter (homography) di roadmap |
| Akurasi model | mAP50-95 0,48 (varian n) – 0,67 (varian x) | Angka validasi pembuat model, bukan uji kami. Target uji sendiri di 4.6 |

### 4.6 Target evaluasi

| Metrik | Target |
|---|---|
| Kejadian masuk zona yang tertangkap | ≥ 95% |
| Alert palsu saat berjalan di pinggir zona | ≤ 1 per 10 menit |
| Alert ke helm yang benar | ≥ 98%, di skenario demo 0 salah helm |
| Deteksi cone / alat berat / kendaraan di skenario demo | Recall ≥ 90% **[TANYA: usulan, belum locked]** |
| Orang tanpa marker / tanpa helm di zona → eskalasi | 100% |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |

Diuji lewat 12 skenario rekaman, antara lain dua orang dengan hanya satu yang masuk zona, berpapasan, marker tertutup tangan, cahaya redup, orang tanpa helm masuk zona, helm dijinjing, cone dipindah, orang mendekati alat berat/kendaraan, dan commissioning dengan stiker tertukar.

---

## 5. Desain UX dan Wireframe

### 5.1 Pengguna

| Pengguna | Kebutuhan | Titik sentuh |
|---|---|---|
| Pekerja | Tahu saat dirinya terancam, tanpa repot | Helm: getar + satu tombol. Tanpa aplikasi |
| Petugas K3 / mandor | Menyiapkan helm dan zona, tahu siapa yang perlu ditolong | Dashboard di pos K3 |
| Manajer proyek | Data near-miss untuk evaluasi dan toolbox meeting | Log kejadian |

### 5.2 Pengalaman pekerja

Pekerja tidak membuka aplikasi apa pun:
- **Awal shift:** helm bergetar sekali, tekan tombol (commissioning).
- **Getar = sedang di area berbahaya**, keluar dari area.
- **Setelah terbentur atau jatuh:** tekan tombol sekali = "saya baik-baik saja". Kalau setelah jatuh tidak ditekan dalam 10 detik, SOS otomatis terkirim.
- **Tahan tombol 3 detik = SOS** manual.
- **Baterai habis:** cabut pack, ganti dengan pack penuh di pos K3.

### 5.3 Pengalaman petugas K3

Commissioning helm di awal shift, menggambar zona atau cukup memasang cone, mengatur aturan alat berat dan kendaraan, lalu menangani eskalasi. Dashboard dirancang untuk **menolong**, bukan mencari kesalahan: tidak ada foto wajah, galeri pelanggaran, atau peringkat pekerja.

### 5.4 Wireframe (lampiran)

1. **Live view + zona.** Video dengan kotak tiap orang dan nomor helm, zona gambar, area cone, dan radius alat berat/kendaraan dengan gaya garis berbeda. Panel "di zona sekarang".
2. **Editor zona gambar.** Snapshot kamera, klik titik poligon, nama zona, aktif/nonaktif.
3. **Pengaturan aturan bahaya.** Area cone, radius alat berat, radius kendaraan, eskalasi tanpa helm.
4. **Feed alert + eskalasi.** Daftar kejadian, banner eskalasi (orang tak dikenal / tanpa helm di zona, SOS, jatuh, benturan) dengan tombol "Tangani".
5. **Status helm.** Online/offline, baterai, dipakai/tidak, nama pekerja, status commissioning.
6. **Commissioning awal shift.** Pilih helm → tes getar → tiga centang (helm bergetar, marker terbaca, pekerja menekan tombol) → lulus/gagal.
7. **Pengalaman pekerja.** Diagram helm (pod, tombol, modul getar di dahi) + tabel aksi. Render Blender.

**[TANYA]** Wireframe dibikin siapa? (Spec layar di [[PRD Proposal]] §9.)

---

## 6. Rencana Data

### 6.1 Sumber data

| Data | Sumber | Dipakai untuk |
|---|---|---|
| Model deteksi | Pretrained Construction-Hazard-Detection (yihong1120, AGPL-3.0), dataset Roboflow **[VERIFIKASI: lisensi dataset]** | Deteksi orang dan bahaya. Tanpa pelatihan dari nol |
| Marker ArUco | Algoritma OpenCV, deterministik | Identitas helm. Tidak butuh data |
| Video evaluasi | Rekaman sendiri di kampus / mock site, dengan persetujuan tertulis | Mengukur akurasi, latency, dan tuning |
| Data sensor helm | Uji jatuh ke matras, uji pakai-lepas 5 orang | Threshold benturan, jatuh, dan helm dipakai |

### 6.2 Pengelolaan data

- **Video dan gambar tidak pernah disimpan**, termasuk gambar kejadian. Frame diproses di memori lalu dibuang.
- **Yang disimpan hanya log kejadian:** nomor helm, zona, jenis zona, waktu, durasi, waktu respons. Retensi 90 hari.
- **Pemisahan identitas.** CV hanya tahu nomor helm. Nama pekerja hanya ada di database dashboard yang dilindungi login.
- **Data tinggal di lokasi.** Sinkronisasi ke cloud (roadmap) hanya mengirim log.
- **Video evaluasi** dihapus setelah evaluasi selesai.
- Sejalan dengan prinsip UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi: minimisasi data dan pembatasan tujuan.

---

## 7. Rancangan Implementasi, Dampak, dan Keberlanjutan

### 7.1 Tech stack

| Lapisan | Teknologi |
|---|---|
| Computer vision | Python, Ultralytics YOLO (model yihong1120), ByteTrack, OpenCV ArUco |
| Komunikasi | MQTT (Eclipse Mosquitto) di jaringan lokal |
| Helm | ESP32-C3, MPU6050 (benturan/jatuh), VCNL4040 (helm dipakai), motor getar coin |
| Backend dashboard | Node.js, Express, TypeScript, Socket.IO, Prisma + SQLite (MVP) / PostgreSQL (produk) |
| Frontend dashboard | React, Vite, TypeScript |
| Deployment | Docker Compose di satu mini PC per lokasi, CV jalan native |

### 7.2 Arsitektur

**[Gambar diagram arsitektur, kecil. Basis: [[PRD Produk]] §5]**

- **Jalur alert tidak lewat dashboard.** Kamera → CV → broker → helm tetap berjalan walaupun dashboard mati.
- **Full lokal.** Tidak butuh internet.
- **Fail-safe.** Helm berhenti bergetar sendiri kalau sinyal hilang lebih dari 1 detik. Kamera, CV, atau helm yang mati langsung membuat dashboard merah, dan helm offline terdeteksi dalam 15 detik.

### 7.3 Kelayakan

- **Teknis.** Semua komponen open source dan matang. Latency dan jarak baca marker sudah dihitung per tahap (4.5).
- **Biaya per helm.** Elektronik ±Rp240 ribu (ESP32-C3, sensor, motor, pack baterai, enclosure 3D print), belum termasuk helm. **[TANYA: Audit 02 C3, kit vs helm lengkap]**
- **Infrastruktur per lokasi.** Mini PC + access point, dock charger. CCTV yang sudah ada dipakai ulang. **[TANYA: Audit 02 C1, kamera zona masuk biaya?]**
- **Daya.** ±10 jam per pack dengan WiFi hemat daya, cukup satu shift. Pack diganti di jam istirahat kalau shift lebih panjang.
- **Skala.** MVP mendukung 30 helm per lokasi (dictionary marker `DICT_4X4_50`). Untuk lokasi yang lebih besar dipakai dictionary yang lebih besar dengan ukuran marker yang sama, dilindungi voting identitas dan commissioning, plus WiFi mesh.

### 7.4 Model bisnis

**[Harus sama persis dengan Lean Canvas]**

- **Customer segment:** kontraktor konstruksi menengah–besar. Gudang dan pusat distribusi menjadi ekspansi di roadmap. Early adopter: **[TANYA, sengaja dikosongkan dulu]**
- **Revenue stream:** sewa per helm per bulan. Hardware tetap milik HelpMet, tarif mencakup software, perawatan, dan penggantian baterai. Ditambah biaya instalasi per lokasi.

  > **Nilai kontrak = jumlah helm × tarif per helm per bulan × lama kontrak (bulan) + biaya instalasi per lokasi**

  Sewa cocok dengan cara kerja kontraktor: jumlah pekerja dan lama proyek sudah diketahui sejak awal, dan helm kembali untuk dipakai di proyek berikutnya. **[TBD: tarif, biaya instalasi, minimal lama kontrak, diskon]**
- **Cost structure:**

  | Komponen | Isi | Sifat |
  |---|---|---|
  | Aset hardware | Modul helm ±Rp240 ribu + pack cadangan ±Rp60 ribu, diamortisasi ±24 bulan | Modal, diamortisasi |
  | Infrastruktur per lokasi | Mini PC + access point, dock charger | Modal per lokasi |
  | Instalasi & penarikan | Pemasangan, kalibrasi zona kamera, logistik, refurbish antar kontrak | Per kontrak |
  | Perawatan & support | Ganti baterai aus, modul rusak/hilang, support teknis | Rutin |
  | Lisensi & pengembangan | Lisensi detector untuk komersial (AGPL Ultralytics + model, atau detector Apache-2.0 yang dilatih ulang), tim, demo dan pilot | Tetap |

  Batas bawah biaya hardware per helm per bulan:

  | Komponen | Hitungan | Per bulan |
  |---|---|---|
  | Hardware | (Rp240 ribu + Rp60 ribu) ÷ 24 bulan | ±Rp12.500 |
  | Penggantian baterai | LiPo ±300–500 siklus, 2 pack per tahun | ±Rp10.000 |
  | Cadangan rusak / hilang | ±10% per tahun dari Rp300 ribu | ±Rp2.500 |
  | **Total** | | **±Rp25.000** |

  Angka ini batas bawah tarif, belum termasuk tenaga kerja, support, dan biaya per lokasi.
- **Channels:** pilot langsung dengan kontraktor, kerja sama dengan konsultan K3 dan penyedia APD, pameran konstruksi.
- **Value bagi pembeli:** near-miss dan kecelakaan turun, data near-miss untuk audit SMK3, biaya jauh lebih kecil dibanding satu kecelakaan berat.

### 7.5 Manajemen risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Sistem mati (kamera, CV, WiFi, baterai) dan helm diam | Pekerja mengira aman | Helm tetap satu pola getar demi kesederhanaan. Kompensasi: dashboard merah seketika, helm offline terdeteksi < 15 detik, petugas diberi tahu. Pelatihan pekerja: **helm adalah lapisan tambahan, bukan pengganti rambu** |
| Helm yang salah bergetar (stiker / perangkat / pasangan tidak cocok) | Orang yang terancam tidak dapat alert | Commissioning awal shift: helm N bergetar, kamera membaca marker N, pekerja menekan tombol |
| Marker tidak terbaca | Orang di zona tidak teridentifikasi | Marker besar, crop + upscale, identitas lengket dari tracking, orang tak dikenal di zona dieskalasi |
| ID tertukar saat berpapasan | Alert ke orang yang salah | ByteTrack + konfirmasi ulang marker + aturan konflik |
| Alert fatigue (pekerja yang tugasnya memang di zona) | Pekerja cuek / melepas helm | Hysteresis, whitelist pekerja berwenang per zona, jadwal aktif zona |
| Orang tanpa helm di zona | Tidak bisa digetarkan | Eskalasi ke petugas K3. Roadmap: alarm area per zona |
| Model salah deteksi cone / alat berat / kendaraan | Alert palsu atau bahaya terlewat | Zona gambar tetap jalan sebagai lapisan dasar, threshold confidence, evaluasi per kelas di lokasi |
| Latency tidak cukup untuk menghindari benda jatuh | Klaim berlebihan | Diposisikan sebagai pencegahan, bukan menghindar |
| Tombol terpencet saat panik | Helm mati | Tidak ada power off di tombol. Tahan = SOS, mati = cabut pack |
| Lisensi AGPL untuk komersial | Biaya / hukum | Lisensi enterprise atau detector Apache-2.0. Masuk cost structure |

### 7.6 Roadmap

| Tahap | Waktu | Target |
|---|---|---|
| Prototype | Des 2026 – Jan 2027 | Validasi jarak baca marker, latency, daya, dan deteksi prop (eksplorasi, tidak dibawa ke final) |
| MVP | Hacking Day, 29–31 Jan 2027 | 1 kamera, zona gambar + area cone + radius alat berat/kendaraan, eskalasi tanpa helm, commissioning, deteksi jatuh, deteksi helm dipakai, dashboard. Demo: 1 helm elektronik + 1 helm bermarker **[TANYA: Audit 02 M8, alat berat/kendaraan live atau video replay?]** |
| Pilot | 2027 | 1 lokasi konstruksi, multi-kamera, kalibrasi jarak dalam meter |
| Produk | 2028 | PCB custom, IP54, integrasi produsen helm, alarm area per zona, ekspansi ke gudang |

**[TANYA]** Calon mitra pilot?

### 7.7 Dampak

- **Pekerja:** peringatan personal sebelum masuk area berbahaya, tanpa merasa diawasi.
- **Petugas K3:** penjagaan yang tadinya bergantung pada mata satu orang berjalan otomatis di semua zona. Fokusnya pindah ke menolong.
- **Perusahaan:** data near-miss yang sebelumnya tidak pernah tercatat, untuk perbaikan prosedur dan toolbox meeting.

**Metrik pilot:** kejadian masuk zona per minggu (harus turun), waktu rata-rata di zona, persentase helm aktif dipakai, waktu respons eskalasi. **Bukan** jumlah pelanggaran.

### 7.8 Konsistensi dengan Lean Canvas

| Lean Canvas | Isi | Bagian proposal |
|---|---|---|
| Problem | Bahaya bergerak, pengawasan tidak skala, peringatan tidak sampai ke orang yang tepat | 2.3 |
| Customer Segments | Kontraktor konstruksi menengah–besar | 7.4 |
| Unique Value Proposition | AI melihat bahaya, hanya pekerja yang terancam yang diberi tahu, tanpa wajah dan tanpa gambar | 3.5 |
| Solution | Kamera + AI deteksi bahaya, helm bergetar, dashboard K3 | 3, 4 |
| Channels | Pilot langsung, konsultan K3, penyedia APD, pameran | 7.4 |
| Revenue Streams | Sewa per helm per bulan + instalasi | 7.4 |
| Cost Structure | Hardware, infrastruktur per lokasi, instalasi & refurbish, perawatan, lisensi & pengembangan | 7.4 |
| Key Metrics | Kejadian masuk zona per minggu, waktu di zona, % helm dipakai, waktu respons eskalasi | 7.7 |
| Unfair Advantage | Alert personal ke helm, identitas tanpa wajah, full lokal | 3.4, 4.4 |

---

## Penutup

HelpMet tidak dibuat untuk mencari siapa yang salah. HelpMet dibuat supaya pekerja yang sedang terancam menjadi orang pertama yang tahu. **Melindungi, bukan mengawasi.**

---

## Lampiran (tidak dihitung halaman)

- Wireframe low-fidelity, 7 layar (5.4) **[belum ada]**
- Render helm dan pod (`hardware/blender/renders/`)
- Diagram arsitektur

## Daftar Pustaka (draft)

- Antara (2025). Pernyataan Menteri Ketenagakerjaan soal data kecelakaan kerja 2025. https://megapolitan.antaranews.com/berita/531057/menaker-tegaskan-bpjs-ketenagakerjaan-menjadi-penggerak-utama-k3
- BPJS Ketenagakerjaan. Kecelakaan Kerja Makin Marak dalam Lima Tahun Terakhir. https://www.bpjsketenagakerjaan.go.id/berita/28681/Kecelakaan-Kerja-Makin-Marak-dalam-Lima-Tahun-Terakhir
- Kontan. Apindo Serius Menyikapi Persoalan Kecelakaan Kerja. https://insight.kontan.co.id/news/apindo-serius-menyikapi-persoalan-kecelakaan-kerja
- Republika (2015). Angka Kecelakaan Pekerja Konstruksi 31,9 Persen. https://news.republika.co.id/berita/nqplkta/angka-kecelakaan-pekerja-konstruksi-319-persen
- OSHA. Construction eTool: Struck-By Hazards. https://www.osha.gov/etools/construction/struck-by
- yihong1120. Construction-Hazard-Detection (model, AGPL-3.0). https://huggingface.co/yihong1120/Construction-Hazard-Detection
- UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi.
