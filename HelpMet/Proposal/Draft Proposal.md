# Draft Proposal — HelpMet

> Status: draft v1 (1 Des 2026). Struktur ngikutin [[Hackvidia Guidebook]] (7 bagian wajib).
> Format final: A4, Times New Roman 12, spasi 1.5, margin 1 inci, **maks 10 halaman teks** (cover + lampiran wireframe gak dihitung). File: `<Nama Tim>_Proposal.pdf`.
> Draft ini ±3.500 kata, kira-kira 9–10 halaman di format final. Kalau nambah konten, ada yang harus dipotong.
> Tanda **[TANYA]** = butuh jawaban tim. Tanda **[VERIFIKASI]** = angka dari sumber sekunder, cek ke sumber asli sebelum submit.
> Sumber: [[Ide dan Keputusan]], [[Hardware Design]], [[AI Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Audit 01 - Arsitektur Sistem]]

---

## Cover (tidak dihitung halaman)

- Judul: **HelpMet: Helm Proyek Pintar Berbasis Computer Vision untuk Mencegah Pekerja Masuk Zona Bahaya**
- Subtema: AI for Health & Wellbeing
- Nama tim: **[TANYA]**
- Anggota + NIM + jurusan + universitas: **[TANYA]**
- Hackvidia, Arkavidia 11.0 — HMIF ITB, 2026

---

## 1. Ringkasan Eksekutif

Sepanjang 2025 tercatat 319.224 klaim kecelakaan kerja di Indonesia, 9.834 di antaranya berujung kematian. Sektor konstruksi menyumbang porsi terbesar, dan dua penyebab utamanya adalah jatuh dari ketinggian serta tertimpa benda. Banyak kejadian ini berawal dari hal sederhana: pekerja berdiri atau lewat di bawah area yang sedang berbahaya, misalnya di bawah beban crane, di bawah perancah yang sedang dikerjakan, atau di tepi lantai yang belum berpagar. Rambu, garis pembatas, dan teguran mandor tidak bisa mengawasi semua titik sepanjang shift 8–10 jam.

HelpMet adalah sistem pencegahan yang terdiri dari dua bagian. CCTV yang sudah ada di lokasi proyek dijalankan bersama model computer vision yang mendeteksi setiap orang, mengenali nomor helmnya lewat marker ArUco, dan memeriksa apakah ia sedang berada di zona bahaya. Begitu itu terjadi, sistem mengirim sinyal ke helm pekerja tersebut, dan **hanya helm itu**, yang langsung bergetar dalam waktu kurang dari satu detik dan berhenti setelah pekerja keluar dari zona. Helm juga mendeteksi benturan atau jatuh, serta mendeteksi apakah helm sedang dipakai, sehingga petugas K3 tahu pekerja mana yang sedang tidak bisa dijangkau alert.

Pendekatan kami berpusat pada pekerja. Orang pertama yang tahu ada bahaya adalah pekerja itu sendiri, bukan atasannya. Sistem tidak memakai pengenalan wajah, tidak merekam video, dan hanya mengenal nomor helm. Seluruh sistem berjalan lokal di lokasi proyek tanpa internet. Biaya elektronik tambahan per helm diperkirakan sekitar Rp240 ribu, dan CCTV yang sudah terpasang bisa dipakai ulang. Model bisnis yang kami usulkan adalah sewa per helm per bulan untuk kontraktor menengah dan besar, dengan nilai kontrak mengikuti jumlah helm dan lama proyek.

---

## 2. Latar Belakang dan Analisis Masalah

### 2.1 Skala masalah

- Menurut Kementerian Ketenagakerjaan, kecelakaan kerja naik dari 298.137 kasus (2022) ke 370.747 kasus (2023). Pada 2025 tercatat 319.224 klaim, dengan 9.834 kematian dan 4.133 kasus cacat. **[VERIFIKASI: angka 2025 dari pernyataan Menaker via Antara; BPJS 2024 menyebut ±141 ribu, beda metode hitung]**
- Konstruksi adalah penyumbang terbesar, sekitar 32% dari total kasus (2018). **[VERIFIKASI]**
- Di konstruksi, penyebab terbanyak adalah jatuh dari ketinggian (26%) dan terbentur atau tertimpa benda (12% dan 9%) (Kemnaker, 2015). Data BPJS Ketenagakerjaan 2005–2015 untuk level tukang mencatat tertimpa benda 28,7% dan jatuh 24,8%. **[VERIFIKASI: data lama, cari yang lebih baru kalau ada]**
- Pola yang sama terlihat secara global. OSHA mencatat jatuh (±33–39%) dan tertimpa benda (±9–11%) termasuk empat penyebab kematian terbanyak di konstruksi ("Fatal Four").

**[TANYA]** Ada data atau cerita lapangan sendiri? Misalnya wawancara singkat dengan 1–2 pekerja proyek, mandor, atau petugas K3. Satu kutipan nyata bakal jauh lebih kuat di bagian ini dan nyambung ke penilaian "Pemahaman Masalah" (20%).

### 2.2 Akar masalah

Kami memetakan kejadian "pekerja berada di bawah area berbahaya" ke tiga akar masalah:

1. **Bahaya yang berpindah-pindah.** Zona bahaya di proyek berubah sepanjang hari. Area di bawah crane hanya berbahaya saat ada pengangkatan, area di bawah perancah hanya saat ada pekerjaan di atasnya. Rambu statis tidak mengikuti perubahan ini, sehingga pekerja terbiasa mengabaikannya.
2. **Pengawasan manusia tidak bisa skala.** Satu petugas K3 atau mandor mengawasi puluhan pekerja di area yang luas. Teguran hanya terjadi kalau kebetulan terlihat.
3. **Peringatan tidak sampai ke orang yang tepat.** Alarm area (sirene, lampu) berbunyi untuk semua orang dan cepat diabaikan di proyek yang memang bising. Pekerja yang benar-benar berada di zona tidak mendapat sinyal yang personal.

### 2.3 Solusi yang sudah ada dan celahnya

| Solusi | Cara kerja | Celah |
|---|---|---|
| Rambu, garis pembatas, safety induction | Statis, mengandalkan kepatuhan | Tidak mengikuti bahaya yang berubah, mudah diabaikan |
| Pengawasan mandor / petugas K3 | Manual, teguran langsung | Tidak skala, tergantung perhatian satu orang |
| CCTV biasa | Rekaman untuk investigasi | Reaktif, baru dilihat setelah kejadian |
| Sistem CCTV + AI deteksi APD | Mendeteksi pelanggaran (tanpa helm, tanpa rompi) dan melapor ke manajemen | Fokus pada pelanggaran dan pelaporan ke atasan. Pekerja sendiri tidak diberi tahu secara real-time |
| Tag UWB / BLE (geofencing) | Tag di pekerja, anchor di area | Butuh anchor tambahan per area, hanya tahu posisi tag, tidak bisa "melihat" orang tanpa tag |
| Smart helmet komersial | Sensor di helm (jatuh, gas, lokasi) | Helm tidak tahu bahaya di sekitarnya karena tidak punya "mata" |

Celah yang kami isi: belum ada sistem yang **melihat** bahaya di lingkungan dan langsung **memberi tahu pekerja yang bersangkutan** secara personal.

**[TANYA]** Ada kompetitor spesifik yang mau disebut namanya (produk smart helmet / AI CCTV K3 di Indonesia)? Kalau ada, aku tambahin ke tabel.

---

## 3. Deskripsi Solusi

### 3.1 Gambaran umum

HelpMet terdiri dari tiga komponen yang saling terhubung lewat jaringan lokal di lokasi proyek:

1. **CV server** yang membaca feed CCTV, mendeteksi orang, mengenali nomor helm, dan memeriksa zona bahaya.
2. **Helm HelpMet**, yaitu helm proyek biasa yang ditambah pod elektronik kecil di bagian belakang dan modul getar di sweatband dahi.
3. **Dashboard petugas K3** untuk menggambar zona bahaya, menerima eskalasi, dan melihat status helm.

**Alur utama:**
1. Petugas K3 menggambar zona bahaya di atas tampilan kamera, misalnya area di bawah crane, lalu mengaktifkannya.
2. Pekerja dengan helm nomor 3 berjalan masuk ke zona tersebut.
3. CV mendeteksi orang itu, membaca marker ArUco nomor 3 di helmnya, dan melihat posisi kakinya berada di dalam zona.
4. Dalam waktu kurang dari satu detik, helm nomor 3 bergetar. Pekerja lain di sekitarnya yang tidak masuk zona tidak merasakan apa-apa.
5. Helm terus bergetar selama pekerja masih di zona dan berhenti setelah ia keluar.
6. Kalau ada orang di zona yang tidak bisa diberi alert (tidak pakai helm, marker tidak terbaca, helm mati), sistem langsung memberi tahu petugas K3. **[TANYA: alarm area (buzzer/strobo per zona) masuk desain? Audit M5 menyarankan masuk P0]**

### 3.2 Fitur helm

| Fitur | Cara kerja | Kenapa penting |
|---|---|---|
| Getar saat masuk zona bahaya | Motor getar di sweatband dahi, satu pola | Sinyal personal yang tetap terasa di proyek yang bising, tanpa layar atau suara |
| Deteksi benturan dan jatuh | Accelerometer mendeteksi pola jatuh bebas lalu benturan | Petugas K3 langsung mendapat notifikasi. Pekerja bisa menekan tombol "saya baik-baik saja" untuk membatalkan |
| Deteksi helm dipakai | Sensor IR proximity menghadap kepala | Helm yang tidak dipakai tidak bisa menyampaikan getaran, jadi dashboard harus tahu siapa yang sedang tidak terlindungi |
| Baterai hot-swap | Pack ±500 mAh bisa dilepas, di-charge di dock pos K3 | Satu pack cukup untuk satu shift. Ganti pack tidak perlu melepas helm |

### 3.3 Prinsip human-centered

- **Pekerja yang pertama tahu.** Alert pertama selalu ke helm pekerja, bukan laporan ke atasan. Sistem ini membantu pekerja menjaga dirinya, bukan alat untuk mencari kesalahan.
- **Tanpa wajah, tanpa rekaman.** CV hanya mengenal nomor helm. Hubungan nomor helm dengan nama pekerja hanya ada di database dashboard. Video diproses di memori dan tidak pernah disimpan. Yang dicatat hanya log kejadian (nomor helm, zona, waktu).
- **Tidak menambah beban kerja.** Pekerja tidak perlu melakukan apa pun. Helm cukup dipakai seperti biasa.
- **Getar, bukan suara atau layar.** Proyek konstruksi bising, dan pekerja sering memakai pelindung telinga. Getaran di dahi tetap terasa dan tidak mengganggu orang lain.
- **Fisik helm tidak diubah.** Cangkang helm ber-SNI tidak dibor. Pod ditempel dengan perekat, kabel lewat bawah tepi helm.
- **Diam tidak berarti aman.** **[TANYA: ini usulan Audit C1, belum locked]** Selain pola getar bahaya, helm punya pola getar kedua yang berbeda (misalnya dua getaran pendek) saat koneksi ke sistem terputus, supaya pekerja tidak mengira dirinya aman padahal sistem sedang mati.

### 3.4 Pembeda

| | Smart helmet biasa | AI CCTV K3 biasa | **HelpMet** |
|---|---|---|---|
| Melihat bahaya di lingkungan | ✗ | ✓ | ✓ |
| Memberi tahu pekerja langsung | Sebagian | ✗ (ke manajemen) | ✓ (hanya ke helm yang bersangkutan) |
| Privasi | — | Sering pakai face recognition | Hanya nomor helm, tanpa rekaman |
| Pakai CCTV yang ada | — | ✓ | ✓ |
| Jalan tanpa internet | Tergantung | Sering butuh cloud | ✓ Full lokal |

---

## 4. Implementasi AI

### 4.1 Domain AI

Computer vision untuk **deteksi orang, pelacakan multi-objek, dan identifikasi berbasis marker** dari feed CCTV secara real-time.

### 4.2 Pipeline

| Tahap | Teknik | Peran |
|---|---|---|
| Deteksi orang | YOLO (pretrained COCO, kelas *person*) | Menemukan semua orang di frame |
| Pelacakan | ByteTrack | Memberi ID yang stabil ke tiap orang antar-frame, termasuk saat sempat tertutup |
| Identifikasi helm | Decode ArUco (OpenCV) di seluruh frame + crop area kepala yang diperbesar | Membaca nomor helm, termasuk marker yang jauh |
| Identity resolver | Voting per track, identitas "lengket", aturan konflik | Memastikan alert dikirim ke helm yang benar |
| Zone engine | Posisi kaki (titik bawah tengah bounding box) di dalam poligon zona, dengan hysteresis | Menentukan siapa di zona bahaya tanpa kedip-kedip di pinggir zona |
| Alert manager | Heartbeat ke helm tiap 200 ms selama di zona, eskalasi ke dashboard | Getar berhenti sendiri kalau sinyal hilang. Orang tak dikenal di zona diteruskan ke petugas K3 |

Identity resolver adalah bagian yang paling penting. Marker baru dianggap milik seseorang kalau letaknya di area kepala orang itu, sehingga helm yang dijinjing di tangan tidak dianggap sebagai pemakainya. Satu nomor helm hanya boleh menempel di satu orang. Kalau dua orang mengklaim nomor yang sama, sistem mencatatnya sebagai konflik.

### 4.3 Kenapa AI dibutuhkan

- **Tanpa CV**, zona bahaya hanya dijaga rambu dan manusia, yang tidak skala dan tidak personal.
- **Alternatif berbasis tag** (UWB / BLE) hanya tahu posisi tag dan butuh perangkat tambahan per area. CV bisa melihat semua orang, termasuk yang tidak memakai helm, dan memakai CCTV yang sudah ada.
- **Tugas yang dikerjakan AI** adalah mengawasi semua zona di setiap frame sepanjang shift dan langsung memberi tahu orang yang tepat. Ini tidak mungkin dilakukan manusia secara konsisten.
- **Di mana AI sengaja tidak dipakai.** Identitas memakai ArUco, algoritma deterministik yang tidak butuh data training dan tidak menyimpan biometrik. Keputusan masuk atau keluar zona memakai aturan geometri yang bisa diaudit. Kami memakai AI hanya di bagian yang memang butuh persepsi (melihat orang), sesuai tema "kapan dan sejauh mana AI perlu dipakai".

### 4.4 Fitur AI lanjutan

**[TANYA — penting, Audit C3]** Di desain sekarang, zona bahaya digambar manual, jadi juri bisa bilang "ini cuma geofencing pakai kamera". Perlu satu "hero" AI yang benar-benar mendeteksi bahayanya. Pilihan:
- **(a) Zona dinamis dari beban crane:** detector open-vocabulary (YOLO-World / Grounding DINO) mendeteksi hook atau beban gantung, lalu zona otomatis mengikuti di bawahnya.
- **(b) Deteksi orang tanpa helm:** model PPE (fine-tune dari dataset hard-hat open source) sebagai lapisan eskalasi.
- **(c) Risk scoring:** skor risiko dari lama berada di zona × jenis bahaya × jarak.

Draft sementara ditulis dengan asumsi **(a) sebagai hero + (b) sebagai pelengkap**:

> Pada tahap pengembangan berikutnya, zona tidak lagi hanya digambar manual. Detector open-vocabulary mendeteksi beban yang sedang diangkat crane, lalu sistem membuat zona bahaya di bawahnya yang bergerak mengikuti beban. Selain itu, model deteksi APD menandai orang di zona yang tidak memakai helm sehingga petugas K3 bisa segera bertindak.

### 4.5 Keterbatasan yang sudah kami hitung

- **Jarak baca marker.** Marker dengan kotak hitam 6 cm hanya terbaca andal sampai ±3 m di kamera 1080p. Marker 12 cm terbaca sampai ±5 m. Untuk CCTV di ketinggian 6–10 m, dibutuhkan kamera per zona dengan resolusi lebih tinggi atau lensa tele, atau identitas digabung dengan data IMU helm (roadmap).
- **Latency.** Target ujung ke ujung (CCTV ke helm bergetar) kurang dari 500 ms, dengan porsi CV ±120–240 ms. Angka ini cukup untuk mencegah pekerja **berjalan masuk** ke area berbahaya, tetapi tidak cukup untuk menghindari benda yang sudah jatuh. HelpMet adalah alat pencegahan, bukan alat menghindar.
- **Posisi kaki tertutup barang** bisa membuat posisi salah, dan ini ditandai sebagai confidence rendah.

### 4.6 Target evaluasi

| Metrik | Target |
|---|---|
| Kejadian masuk zona yang tertangkap | ≥ 95% |
| Alert palsu saat berjalan di pinggir zona | ≤ 1 per 10 menit |
| Alert terkirim ke helm yang benar | ≥ 98% |
| Orang tanpa marker di zona yang dieskalasi | 100% |
| Latency CV p50 / p95 | ≤ 150 / ≤ 250 ms |

Diuji lewat 9 skenario rekaman, antara lain dua orang dengan hanya satu yang masuk zona, dua orang berpapasan, marker tertutup tangan, cahaya redup, dan helm yang dijinjing.

---

## 5. Desain UX dan Wireframe

### 5.1 Pengguna

| Pengguna | Kebutuhan | Titik sentuh |
|---|---|---|
| Pekerja | Tahu saat dirinya masuk area berbahaya, tanpa repot | Helm (getar, satu tombol di belakang) |
| Petugas K3 / mandor | Mengatur zona, tahu siapa yang perlu ditolong | Dashboard di pos K3 |
| Manajer proyek | Evaluasi near-miss untuk toolbox meeting | Log dan laporan |

### 5.2 Pengalaman pekerja

Pekerja tidak membuka aplikasi apa pun. Interaksinya hanya:
- Getar = sedang di zona bahaya, keluar dari area.
- Setelah jatuh atau terbentur, tekan tombol belakang sekali = "saya baik-baik saja". Kalau tidak ditekan dalam 10 detik, SOS otomatis terkirim ke petugas K3.
- Pack baterai habis = cabut, ganti dengan pack penuh di pos K3.

**[TANYA]** Mapping tombol final? (Audit M1: "tahan 3 detik" sempat berarti power off di satu dokumen dan SOS di dokumen lain.)

### 5.3 Wireframe dashboard (low-fidelity, gambar di lampiran)

**[TANYA]** Wireframe-nya mau dibikin siapa dan pakai apa (Figma / kertas)? Aku bisa bantu bikin di Figma. Layar yang aku usulin:

1. **Live view + zona.** Video CCTV dengan kotak di tiap orang, nomor helm, dan poligon zona. Orang di dalam zona berwarna merah. Panel samping berisi daftar "siapa di zona sekarang".
2. **Editor zona.** Snapshot kamera, petugas mengklik titik-titik poligon, memberi nama zona, lalu menyalakan atau mematikan zona.
3. **Feed alert + eskalasi.** Daftar kejadian terbaru. Eskalasi kritis (orang tak dikenal di zona, SOS, jatuh) muncul sebagai banner merah dengan bunyi dan tombol "Tangani".
4. **Status helm.** Kartu per helm: online/offline, baterai, dipakai/tidak, nama pekerja yang dipasangkan.
5. **Commissioning awal shift.** **[TANYA: usulan Audit C2]** Petugas memilih helm N, helm bergetar, kamera harus membaca marker N, pekerja menekan tombol. Ini memastikan nomor di stiker, firmware, dan pekerja cocok.

---

## 6. Rencana Data

### 6.1 Sumber data

| Data | Sumber | Dipakai untuk |
|---|---|---|
| Model deteksi orang | Pretrained COCO (open source) | Deteksi orang. Tidak ada training dari nol |
| Marker ArUco | Algoritma OpenCV, deterministik | Identitas helm. Tidak butuh data |
| Video evaluasi | Rekaman sendiri di kampus / mock site, dengan persetujuan tertulis peserta | Mengukur akurasi, latency, dan tuning threshold |
| Dataset helm proyek (opsional) | Dataset open source, misalnya SHWD atau dataset hard hat di Roboflow Universe, setelah lisensinya dicek | Fine-tune deteksi orang tanpa helm |
| Data sensor helm | Uji jatuh ke matras, uji pakai-lepas dengan 5 orang | Menentukan threshold benturan dan deteksi helm dipakai |

### 6.2 Pengelolaan data

- **Video tidak pernah disimpan.** Frame diproses di memori lalu dibuang. Stream ke dashboard hanya tampilan langsung.
- **Yang disimpan hanya log kejadian:** nomor helm, zona, waktu, durasi, waktu respons. Data ini dipakai untuk statistik near-miss dan bahan toolbox meeting.
- **Pemisahan identitas.** CV hanya tahu nomor helm. Nama pekerja hanya ada di database dashboard yang dilindungi login.
- **Data lokal.** Semua data tinggal di server di lokasi proyek. Sinkronisasi ke cloud untuk laporan multi-proyek ada di roadmap dan hanya mengirim log, bukan video.
- **Video evaluasi** dihapus setelah evaluasi selesai dan tidak dipublikasikan.
- Kebijakan ini sejalan dengan prinsip UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (minimisasi data dan pembatasan tujuan).

---

## 7. Rancangan Implementasi, Dampak, dan Keberlanjutan

### 7.1 Tech stack

| Lapisan | Teknologi |
|---|---|
| Computer vision | Python, Ultralytics YOLO, ByteTrack, OpenCV ArUco |
| Komunikasi | MQTT (Eclipse Mosquitto) di jaringan lokal |
| Firmware helm | ESP32-C3, MPU6050 (benturan), VCNL4040 (helm dipakai), motor getar coin |
| Backend dashboard | Node.js, Express, TypeScript, Socket.IO, Prisma + SQLite (MVP) / PostgreSQL (produk) |
| Frontend dashboard | React, Vite, TypeScript |
| Deployment | Docker Compose di satu mini PC / laptop per lokasi |

### 7.2 Arsitektur

**[Gambar diagram arsitektur — pakai diagram dari [[Web Stack]] / spec sheet, dirapikan]**

Prinsip utama:
- **Jalur alert tidak lewat dashboard.** CV → broker → helm tetap berjalan walaupun dashboard mati.
- **Full lokal.** Broker dan CV ada di lokasi, sehingga alert tetap jalan tanpa internet.
- **Fail-safe.** Helm berhenti bergetar sendiri kalau tidak menerima sinyal lebih dari 1 detik. Kalau CV atau kamera mati, dashboard langsung menampilkan peringatan merah.

### 7.3 Kelayakan

- **Teknis.** Semua komponen memakai teknologi yang sudah matang dan open source. Hitungan latency dan jarak baca marker sudah kami buat per tahap (bagian 4.5).
- **Biaya per helm.** Elektronik ±Rp240 ribu (ESP32-C3, sensor, motor, pack baterai, enclosure 3D print), belum termasuk helm. Pack cadangan ±Rp60 ribu, dock charger 4-slot ±Rp80 ribu per pos.
- **Infrastruktur.** CCTV yang sudah ada bisa dipakai. Tambahan per lokasi: satu mini PC dan access point WiFi.
- **Daya.** Konsumsi rata-rata ±37 mA dengan WiFi modem-sleep, sehingga pack 500 mAh bertahan ±10 jam, cukup untuk satu shift.
- **Batasan skala.** Dictionary ArUco yang dipakai sekarang mendukung 30 helm per lokasi. Untuk lokasi lebih besar, dipakai dictionary yang lebih besar dan WiFi mesh.

### 7.4 Model bisnis

**[Harus sama persis dengan Lean Canvas]**

- **Customer segment:** kontraktor konstruksi menengah–besar. Early adopter: kontraktor BUMN dan proyek yang wajib menerapkan SMK3. Gudang / pusat distribusi menjadi ekspansi di roadmap.
- **Revenue stream:** sewa per helm per bulan. Hardware tetap milik HelpMet; tarif sewa sudah mencakup software, perawatan, dan penggantian baterai. Ditambah biaya instalasi satu kali per lokasi.

  > **Nilai kontrak = jumlah helm × tarif per helm per bulan × lama kontrak (bulan) + biaya instalasi per lokasi**

  Model sewa cocok dengan cara kerja kontraktor: jumlah pekerja dan lama proyek sudah diketahui sejak awal, dan helm kembali ke kami setelah proyek selesai untuk dipakai di proyek berikutnya. **[TBD: angka tarif per helm per bulan, biaya instalasi, minimal lama kontrak, dan diskon untuk jumlah helm / kontrak panjang]**
- **Cost structure:**

  | Komponen | Isi | Sifat |
  |---|---|---|
  | Aset hardware | Modul helm ±Rp240 ribu + pack cadangan ±Rp60 ribu per helm, disusutkan selama umur pakai (±24 bulan) | Modal awal, diamortisasi |
  | Infrastruktur per lokasi | Mini PC + access point WiFi, dock charger 4-slot ±Rp80 ribu per pos. CCTV memakai yang sudah ada | Modal per lokasi |
  | Instalasi & penarikan | Pemasangan modul, kalibrasi zona kamera, logistik kirim-tarik, refurbish helm antar kontrak (cek sensor, ganti stiker marker) | Per kontrak |
  | Perawatan & support | Penggantian baterai yang aus, modul rusak atau hilang, support teknis selama kontrak | Rutin |
  | Lisensi & pengembangan | Lisensi detector untuk penggunaan komersial (Ultralytics AGPL, atau ganti ke detector berlisensi Apache-2.0), tim AI / firmware / dashboard, demo dan pilot ke kontraktor | Tetap |

  Perkiraan biaya hardware per helm per bulan:

  | Komponen | Hitungan | Per bulan |
  |---|---|---|
  | Hardware | (Rp240 ribu + Rp60 ribu) ÷ 24 bulan | ±Rp12.500 |
  | Penggantian baterai | LiPo ±300–500 siklus, 1 siklus per hari → 2 pack diganti tiap ±12 bulan | ±Rp10.000 |
  | Cadangan rusak / hilang | ±10% per tahun dari Rp300 ribu | ±Rp2.500 |
  | **Total** | | **±Rp25.000** |

  Angka ini adalah batas bawah tarif sewa, belum termasuk tenaga kerja, support, dan biaya per lokasi. Biaya instalasi per lokasi menutup biaya setup yang sama besarnya berapa pun lama kontraknya.
- **Channels:** pilot langsung dengan kontraktor, kerja sama dengan konsultan K3 dan penyedia APD, pameran konstruksi.
- **Value bagi pembeli:** menurunkan near-miss dan kecelakaan, data near-miss untuk audit SMK3, biaya jauh lebih kecil dibanding satu kecelakaan berat (biaya pengobatan, proyek berhenti, reputasi).

### 7.5 Roadmap

| Tahap | Waktu | Target |
|---|---|---|
| Prototype | Des 2026 – Jan 2027 | Validasi jarak baca marker dan latency, prototype di breadboard (eksplorasi, tidak dibawa ke final) |
| MVP | Hacking Day, 29–31 Jan 2027 | 1 kamera, zona manual, alert ke helm yang benar, deteksi jatuh, deteksi helm dipakai, dashboard |
| Pilot | 2027 | 1 lokasi proyek, 10–20 helm, multi-kamera, zona dinamis dari beban crane |
| Produk | 2028 | PCB custom, enclosure IP54, integrasi dengan produsen helm, laporan K3 di cloud untuk multi-proyek |

**[TANYA]** Timeline pilot/produk realistis menurut tim? Ada calon mitra (kontraktor kenalan, proyek kampus)?

### 7.6 Dampak

- **Pekerja:** peringatan personal sebelum masuk area berbahaya, tanpa merasa diawasi.
- **Petugas K3:** pengawasan yang tadinya bergantung pada mata satu orang jadi berjalan otomatis di semua zona. Fokus bisa dipindah ke menolong orang yang butuh, bukan menegur.
- **Perusahaan:** data near-miss yang sebelumnya tidak pernah tercatat, untuk perbaikan prosedur dan toolbox meeting.

**Metrik dampak (untuk pilot):** jumlah kejadian masuk zona per minggu (harus turun seiring waktu), waktu rata-rata berada di zona, persentase helm yang aktif dipakai, waktu respons petugas terhadap eskalasi.

### 7.7 Konsistensi dengan Lean Canvas

| Lean Canvas | Bagian proposal |
|---|---|
| Problem | 2.1–2.2 |
| Customer Segments | 5.1, 7.4 |
| Unique Value Proposition | 3.4 |
| Solution | 3, 4 |
| Channels, Revenue, Cost | 7.4 |
| Key Metrics | 4.6, 7.6 |
| Unfair Advantage | 3.3, 4.3 (privasi tanpa wajah, alert personal, pakai CCTV yang ada, full lokal) |

---

## Lampiran (tidak dihitung halaman)

- Wireframe low-fidelity: 5 layar di bagian 5.3 **[belum ada]**
- Render helm dan pod (`hardware/blender/renders/`)
- Diagram arsitektur

## Daftar Pustaka (draft)

- Antara (2025). Pernyataan Menteri Ketenagakerjaan soal data kecelakaan kerja 2025. https://megapolitan.antaranews.com/berita/531057/menaker-tegaskan-bpjs-ketenagakerjaan-menjadi-penggerak-utama-k3
- BPJS Ketenagakerjaan. Kecelakaan Kerja Makin Marak dalam Lima Tahun Terakhir. https://www.bpjsketenagakerjaan.go.id/berita/28681/Kecelakaan-Kerja-Makin-Marak-dalam-Lima-Tahun-Terakhir
- Kontan. Apindo Serius Menyikapi Persoalan Kecelakaan Kerja. https://insight.kontan.co.id/news/apindo-serius-menyikapi-persoalan-kecelakaan-kerja
- Republika (2015). Angka Kecelakaan Pekerja Konstruksi 31,9 Persen. https://news.republika.co.id/berita/nqplkta/angka-kecelakaan-pekerja-konstruksi-319-persen
- OSHA. Construction eTool: Struck-By Hazards. https://www.osha.gov/etools/construction/struck-by
- UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi.
