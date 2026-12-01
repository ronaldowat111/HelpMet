# PRD Proposal — HelpMet

> Status: v1 (1 Des 2026), hasil wawancara dengan Tam. Ini spec buat **dokumen proposal**, bukan produk.
> Draft proposal ([[Draft Proposal]]) ditulis ulang ngikutin dokumen ini. Kalau draft dan PRD beda, yang benar PRD.
> Sumber: [[Hackvidia Guidebook]], [[Ide dan Keputusan]], [[AI Design]], [[Hardware Design]], [[Web Stack]], [[K3 Smart Helmet — Product Spec Sheet]], [[Audit 01 - Arsitektur Sistem]]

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
| 2. Latar belakang | Solusi yang ada fokus ke pelanggaran dan lapor ke manajemen. Pekerja gak dikasih tahu |
| 3. Solusi | Alert pertama selalu ke helm pekerja. Pekerja gak perlu ngapa-ngapain. Helm gak merekam apa pun |
| 4. AI | Identitas pakai nomor helm (ArUco), **bukan wajah**. AI cuma dipakai buat persepsi, keputusan zona pakai aturan yang bisa diaudit |
| 5. UX | Pekerja gak punya aplikasi, cuma getar + 1 tombol. Dashboard dirancang buat **menolong** (eskalasi), bukan buat cari kesalahan |
| 6. Data | Video gak pernah disimpan, cuma log kejadian. Nama pekerja cuma ada di DB dashboard. Sejalan dengan UU PDP |
| 7. Implementasi | Full lokal, data gak keluar dari site. Metrik dampak = near-miss turun, **bukan** jumlah pelanggaran yang ketangkep |

**Yang dilarang di tulisan:** kata "memantau pekerja", "mendisiplinkan", "menangkap pelanggaran", "surveillance". Ganti jadi "melindungi", "memberi tahu", "membantu petugas K3 menolong".

## 3. Pembaca & gaya

- **Penilai:** campuran akademisi + praktisi. Baca banyak proposal, jadi harus gampang di-skim.
- **Gaya:** semi-formal, bahasa baku, **berbasis cerita**. Dibuka dengan skenario pekerja yang konkret, kalimat pendek, banyak tabel. Tiap bagian dibuka dengan 1–2 kalimat yang langsung jawab "apa poinnya".
- **Kejujuran teknis jadi nilai jual.** Keterbatasan yang udah dihitung (jarak marker, latency, satu pola getar) ditulis terang-terangan beserta mitigasinya. Lebih baik juri baca di proposal daripada nemu sendiri pas Q&A.

## 4. Keputusan yang dipakai proposal (locked dari wawancara)

| Topik | Keputusan |
|---|---|
| Pesan utama | Melindungi, bukan mengawasi |
| Customer utama | **Kontraktor konstruksi menengah–besar.** Early adopter: BUMN Karya / proyek wajib SMK3. Gudang cuma disebut sebagai ekspansi di roadmap |
| Revenue | **Sewa per helm per bulan** (hardware + software + perawatan) + biaya instalasi per site. **Angka harga belum**, dibahas di sesi bisnis khusus (lihat §11) |
| Hero AI | **Zona dua lapis** (lihat §5) + deteksi orang tanpa helm sebagai pelengkap |
| Scope hero AI di final | **Versi lite**: 1 jenis objek (beban gantung) didemoin. Alat berat & truk ditulis sebagai roadmap |
| Objek bahaya yang disebut | Beban gantung crane · alat berat (excavator/loader) · truk / kendaraan proyek |
| Pola getar | **Tetap satu pola.** Gak ada pola "sistem putus" (Audit C1 ditolak, jawabannya lihat §8) |
| Alarm area per zona | **Roadmap** (Audit M5) |
| Commissioning awal shift | Masuk **tabel manajemen risiko** sebagai mitigasi salah helm (Audit C2). Gak ada layar wireframe khusus |
| Tombol belakang | **Tekan 1× = "saya OK" / ACK · tahan 3 detik = SOS.** Power off bukan lewat tombol (cabut pack = mati) |
| Helm demo | **1 helm elektronik + 1 helm biasa bermarker.** Adegan: dua orang jalan, cuma yang masuk zona yang diberi alert |
| Manajemen risiko | Subbab di bagian 7 |
| Wireframe | **Dibikin tim sendiri**, spec layar di §9 |
| Data lapangan | Belum tentu dapat. Proposal ditulis pakai data sekunder. Slot kutipan disiapin (§10) |

## 5. Hero AI: zona dua lapis

Ini jawaban buat pertanyaan juri yang paling mungkin: *"Ini geofencing pakai kamera doang ya?"*

| Lapis | Buat bahaya | Contoh | Siapa yang nentuin zona |
|---|---|---|---|
| **Zona statis** | Bahaya yang **diam** | Tepi lantai terbuka, bawah perancah, galian | Petugas K3 gambar poligon di dashboard |
| **Zona dinamis** | Bahaya yang **bergerak** | Beban gantung crane, radius putar excavator/loader, area mundur truk | **AI** deteksi objek bahaya, zona otomatis dibikin di sekitarnya dan ikut gerak |

**Narasi wajib:** di proyek, bahaya paling mematikan itu justru yang **pindah-pindah**. Petugas gak mungkin gambar ulang poligon tiap beban geser. Di situ AI dibutuhkan.

**Teknik:** detector open-vocabulary (YOLO-World / Grounding DINO) yang dikasih prompt teks ("suspended load", "excavator", "truck"). Jenis bahaya bisa ditambah **tanpa bikin dataset dan tanpa training**, sesuai aturan lomba (boleh pakai model pihak ketiga).

**Pelengkap:** deteksi orang tanpa helm (model PPE dari dataset hard-hat open source, cek lisensi). Framing-nya: orang tanpa helm gak bisa dikasih getar, jadi petugas K3 perlu tahu supaya bisa **menolong**, bukan supaya bisa **menegur**.

**Batas klaim:**
- Final cuma janjiin **beban gantung** (prop: kardus/ember yang diangkat tali). Alat berat & truk = roadmap pilot.
- Zona dinamis = lingkaran / proyeksi di bawah objek di koordinat gambar. Gak ngeklaim estimasi 3D.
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
- **Harus ada:** masalah (1 angka paling kuat), solusi dalam 2 kalimat, pembeda (alert personal + tanpa wajah + zona dinamis AI), customer, model bisnis, dampak.
- Ditutup dengan kalimat "melindungi, bukan mengawasi".
- **Jangan:** detail teknis (YOLO, MQTT) di sini.

### 7.2 Latar Belakang & Analisis Masalah
- **Dibuka dengan skenario pekerja konkret** (1 paragraf pendek, mis. pekerja lewat di bawah beban crane karena jalan pintas ke gudang material). Kalau dapat kutipan lapangan, pakai di sini (§10).
- **Angka:** total kecelakaan kerja nasional, porsi konstruksi, penyebab (jatuh + tertimpa benda), pembanding global OSHA "Fatal Four". Semua angka **harus diverifikasi** ke sumber primer (§10).
- **Akar masalah (3):** bahaya yang bergerak · pengawasan manusia gak bisa skala · peringatan gak sampai ke orang yang tepat.
- **Tabel solusi yang ada vs celahnya:** rambu, mandor, CCTV biasa, AI CCTV deteksi APD (lapor ke manajemen), tag UWB/BLE, smart helmet. Celah yang diisi: belum ada yang **melihat bahaya dan langsung memberi tahu pekerja yang bersangkutan**.
- **Relevansi subtema:** AI for Health & Wellbeing, karena mencegah cedera, bukan mengobati.

### 7.3 Deskripsi Solusi
- 3 komponen: CV server, helm HelpMet, dashboard petugas K3.
- **Alur utama** bernomor (petugas K3 aktifkan zona → pekerja masuk → CV kenali nomor helm → hanya helm itu getar < 1 detik → berhenti setelah keluar → orang yang gak bisa diberi alert dieskalasi ke petugas K3).
- Fitur helm: getar (1 pola) · deteksi benturan/jatuh + countdown SOS 10 detik · deteksi helm dipakai · baterai hot-swap 1 shift. Tombol: 1× OK, tahan 3 detik SOS.
- **Prinsip human-centered:** pekerja yang pertama tahu · tanpa wajah, tanpa rekaman · gak nambah beban kerja · getar karena proyek bising · cangkang helm SNI gak dibor.
- **Tabel pembeda** vs smart helmet biasa & AI CCTV K3 biasa.
- **Hapus** dari draft lama: paragraf pola getar kedua dan alarm area sebagai fitur inti.

### 7.4 Implementasi AI
- Domain: computer vision (deteksi objek, multi-object tracking, identifikasi berbasis marker, deteksi open-vocabulary).
- **Tabel pipeline:** deteksi orang → tracking → decode ArUco → identity resolver → zone engine (statis + dinamis) → alert manager.
- **Zona dua lapis** (§5) jadi subbab sendiri, ini hero-nya.
- **"Kenapa AI, dan di mana AI sengaja gak dipakai"**: identitas pakai ArUco (deterministik, tanpa biometrik), keputusan zona pakai geometri yang bisa diaudit. Langsung nyambung ke tema "kapan dan sejauh mana AI perlu dipakai".
- **Keterbatasan yang udah dihitung:** tabel jarak baca marker (6 cm hitam ±3 m, 12 cm ±5 m di 1080p), latency < 500 ms, foot point ketutup.
- **Target evaluasi** (recall ≥ 95%, salah helm ≥ 98% benar, eskalasi 100%, latency p95 ≤ 250 ms) + daftar skenario uji. Tambah metrik zona dinamis: **[TBD, usulan: deteksi beban gantung recall ≥ 90% di skenario demo]**.

### 7.5 Desain UX & Wireframe
- Tabel 3 user: pekerja, petugas K3, manajer proyek.
- **Pengalaman pekerja:** gak ada aplikasi. Getar = keluar dari area. Habis jatuh: tekan 1× kalau OK, diam 10 detik = SOS otomatis. Tahan 3 detik = SOS manual. Baterai habis = tukar pack di pos.
- **Pengalaman petugas K3:** gambar zona, lihat zona dinamis muncul sendiri, tangani eskalasi.
- Referensi ke wireframe di lampiran (§9). Tiap gambar dikasih caption 1 kalimat.

### 7.6 Rencana Data
- **Tabel sumber:** model pretrained COCO · model open-vocabulary pretrained · ArUco (tanpa data) · video evaluasi rekaman sendiri dengan persetujuan · dataset hard-hat open source (cek lisensi) · data uji sensor (jatuh ke matras, pakai-lepas 5 orang).
- **Pengelolaan:** video gak pernah disimpan, cuma log kejadian · nama cuma di DB dashboard · data tinggal di site · video evaluasi dihapus setelah evaluasi · prinsip UU PDP No. 27/2022 (minimisasi data, pembatasan tujuan).

### 7.7 Rancangan Implementasi, Dampak, Keberlanjutan
- **Tech stack** (tabel) + **diagram arsitektur** (gambar, dihitung halaman, jadi kecil aja).
- Prinsip: jalur alert gak lewat dashboard · full lokal · helm berhenti getar sendiri kalau sinyal hilang > 1 detik.
- **Kelayakan:** teknis, biaya per helm (±Rp236rb elektronik), pakai CCTV yang ada, daya ±10 jam per pack, batas 30 helm per site (dictionary ArUco) + solusinya.
- **Model bisnis:** customer, revenue (sewa per helm per bulan + instalasi), cost, channel, value bagi pembeli. Harga **[TBD dari sesi bisnis]**.
- **Manajemen risiko** (tabel, §8).
- **Roadmap:** prototype (Des–Jan, eksplorasi, gak dibawa ke final) → MVP Hacking Day → pilot 1 site konstruksi → produk (PCB custom, IP54, integrasi produsen helm, alarm area, zona dinamis alat berat & truk, ekspansi ke gudang).
- **Dampak + metrik pilot:** kejadian masuk zona per minggu (turun), waktu di zona, % helm aktif dipakai, waktu respons eskalasi. **Bukan** jumlah pelanggaran.
- **Tabel konsistensi dengan Lean Canvas.**

## 8. Manajemen risiko (isi subbab 7)

| Risiko | Dampak | Mitigasi di proposal |
|---|---|---|
| Sistem mati (CV, kamera, WiFi, baterai) dan helm diam | Pekerja ngira aman | Helm tetap **satu pola getar** (keputusan tim: kesederhanaan buat pekerja). Kompensasinya: CV kirim heartbeat kesehatan, dashboard langsung merah, helm offline kedeteksi < 15 detik, petugas K3 diberi tahu. **Ditulis terang-terangan** sebagai keterbatasan + pelatihan pekerja: "helm adalah lapisan tambahan, bukan pengganti rambu" |
| Helm yang salah yang getar (stiker, firmware, pairing gak cocok) | Orang yang terancam gak dapat alert | **Commissioning awal shift:** petugas pilih helm N → helm N getar → kamera harus baca marker N → pekerja tekan tombol. Nomor di stiker, firmware, dan orang jadi dipastikan cocok |
| Marker gak kebaca (jarak, sudut, blur) | Orang di zona gak teridentifikasi | Marker lebih besar, crop + upscale kepala, identitas "lengket" dari tracking, orang tak dikenal di zona dieskalasi. Roadmap: kamera per zona, IMU matching |
| ID ketuker pas dua orang papasan | Alert ke orang yang salah | ByteTrack + konfirmasi ulang marker + aturan konflik |
| Alert fatigue (pekerja yang memang tugasnya di zona digetarin terus) | Pekerja cuek / lepas helm | Hysteresis, whitelist pekerja berwenang per zona, jadwal aktif zona |
| Orang tanpa helm di zona | Gak bisa digetarin | Deteksi tanpa helm → eskalasi ke petugas K3. Roadmap: alarm area per zona |
| Latency gak cukup buat menghindar benda jatuh | Klaim berlebihan | Diposisikan sebagai **pencegahan** (berhenti sebelum masuk area), bukan menghindar |
| Tombol kepencet pas panik | Helm mati | Power off bukan lewat tombol. Tahan tombol = SOS, bukan mati |
| Zona dinamis salah deteksi | Alert palsu / bahaya kelewat | Zona statis tetap jalan sebagai lapisan dasar, threshold confidence, evaluasi per jenis objek sebelum dipakai di site |
| Lisensi Ultralytics (AGPL) buat komersial | Biaya / hukum | Lisensi enterprise, atau ganti ke detector Apache-2.0. Masuk Cost Structure |

## 9. Spec wireframe (buat tim)

Low-fidelity, hitam-putih, cukup kotak + label. Taruh di lampiran, tiap layar 1 caption.

| # | Layar | Isi minimum |
|---|---|---|
| 1 | **Live view + zona** | Video CCTV, kotak tiap orang + nomor helm, poligon zona statis, **zona dinamis di bawah beban (beda gaya garis)**, orang di zona berwarna/ditandai. Panel samping: "Di zona sekarang" |
| 2 | **Editor zona statis** | Snapshot kamera, klik titik poligon, nama zona, toggle aktif. Daftar zona |
| 3 | **Pengaturan zona dinamis** | Daftar jenis objek bahaya (beban gantung ✓, alat berat, truk) + toggle + radius zona |
| 4 | **Feed alert + eskalasi** | Daftar kejadian (waktu, helm, zona). Banner eskalasi kritis (orang tak dikenal / tanpa helm di zona, SOS, jatuh) + tombol "Tangani" |
| 5 | **Status helm** | Kartu per helm: online/offline, baterai, dipakai/tidak, nama pekerja |
| 6 | **Pengalaman pekerja (helm)** | Diagram helm: posisi pod, tombol, modul getar di dahi + tabel aksi (getar, tekan 1×, tahan 3 detik). Boleh pakai render Blender |

Wireframe **gak boleh** nampilin: foto wajah, ranking/skor pelanggaran per pekerja, apa pun yang kesannya "rapor" pekerja.

## 10. Data & fakta

| Fakta | Angka | Sumber | Status |
|---|---|---|---|
| Kecelakaan kerja 2022 → 2023 | 298.137 → 370.747 | Kemnaker (via BPJS/Kontan) | Verifikasi ke sumber primer |
| Kecelakaan kerja 2025 | 319.224 klaim, 9.834 meninggal, 4.133 cacat | Menaker via Antara | Verifikasi |
| BPJS 2024 | ±141 ribu kasus | BPJS Ketenagakerjaan | Beda metode dengan Kemnaker. Pilih satu seri, jangan dicampur |
| Porsi konstruksi | ±32% (2018), 31,9% (2015) | Kemnaker via Republika / jurnal | Data lama, cari yang lebih baru |
| Penyebab di konstruksi | Jatuh 26%, terbentur 12%, tertimpa 9% (2015) | Kemnaker via Republika | Data lama |
| Global | Jatuh ±33–39%, tertimpa benda ±9–11% kematian konstruksi | OSHA / CPWR | Pakai satu tahun yang jelas |

**Slot data lapangan (opsional, kalau sempat sebelum 6 Des).** Wawancara 10 menit ke pekerja / mandor / petugas K3:
1. Area mana di proyek yang paling sering bikin was-was?
2. Pernah lihat atau ngalamin hampir kena benda jatuh / alat berat? Ceritain.
3. Gimana biasanya pekerja tahu suatu area lagi bahaya?
4. Kalau ada helm yang getar pas masuk area bahaya, kepake gak? Apa yang bikin risih?
5. Gimana perasaan kalau ada kamera AI di proyek? Apa bedanya kalau kamera cuma kenal nomor helm, bukan wajah?

Minta izin buat dikutip (boleh anonim, cukup jabatan). Satu kutipan masuk §7.2, satu lagi masuk §7.3 atau §7.5.

## 11. Yang masih terbuka

- [ ] **Nama tim + anggota** (cover)
- [ ] **Harga sewa per helm per bulan.** Sesi bisnis khusus. Bahan awal: komponen biaya = hardware helm ±Rp236rb + pack cadangan ±Rp60rb (diamortisasi), mini PC + access point per site, dock charger, instalasi + kalibrasi kamera, support, lisensi detector. Harga harus sama di Lean Canvas
- [ ] Metrik target zona dinamis (usulan: recall deteksi beban gantung ≥ 90% di skenario demo)
- [ ] Kompetitor spesifik yang mau disebut namanya
- [ ] Calon mitra pilot (kalau ada)
- [ ] Kutipan lapangan (opsional)
- [ ] Verifikasi semua angka di §10

## 12. Checklist sebelum submit

- [ ] 7 bagian guidebook ada, urutan sama
- [ ] ≤ 10 halaman teks di format final (TNR 12, 1.5, margin 1 inci)
- [ ] Kata "melindungi, bukan mengawasi" muncul di ringkasan, solusi, dan penutup. Gak ada kata "memantau pekerja" / "pelanggaran" sebagai tujuan
- [ ] Zona dua lapis dijelasin, dan jelas mana yang didemoin di final vs roadmap
- [ ] Gak ada fitur yang dijanjiin di final tapi gak ada di §4 (pola getar kedua, alarm area = roadmap)
- [ ] Tombol: 1× OK, tahan 3 detik SOS, di semua tempat
- [ ] Demo: 1 helm elektronik + 1 helm bermarker
- [ ] Customer, revenue, cost, metric **sama persis** dengan Lean Canvas
- [ ] Semua angka punya sumber di daftar pustaka
- [ ] Wireframe 6 layar ada di lampiran
- [ ] Nama file `<Nama Tim>_Proposal.pdf`
