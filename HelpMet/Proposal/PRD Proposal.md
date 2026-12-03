# PRD Proposal — HelpMet

> Status: v3 (2 Des 2026), hasil wawancara + sesi sinkronisasi dengan Tam. Ini spec buat **dokumen proposal**, bukan produk.
> **v3 (2 Des, resolve Audit 02):** yang disewain = helm lengkap milik HelpMet · kamera zona khusus (CCTV yang ada opsional) · log dipseudonimkan setelah shift, nama cuma di eskalasi · alat berat/kendaraan didemoin lewat video replay · getar 3 detik saat masuk + 1 detik tiap 10 detik · orang di kabin diabaikan, whitelist dihapus · commissioning pas helm masuk site, harian cukup self-test · pairing nama opsional · data dibuka pakai *struck-by*. **Draft Proposal (3 Des):** C + D udah ngikutin v3. A + B masih versi lama (crane, "CCTV yang ada", Rp236rb, "langganan", buka pakai jatuh), lihat [[Audit 03 - Sinkronisasi PRD]] S1. E, F, G belum ditulis.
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
| 6. Data | Video dan gambar gak pernah disimpan, **termasuk gambar kejadian**. Cuma log kejadian (nomor helm, zona, waktu). **Nama cuma muncul di eskalasi aktif** (orang yang perlu ditolong sekarang). Setelah shift selesai, log **dipseudonimkan** (sambungan nomor helm ↔ nama diputus), jadi gak bisa dijadiin rapor per pekerja. Sejalan dengan UU PDP |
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
| Yang disewain | **Helm lengkap milik HelpMet** (Audit 02 C3): helm SNI (dipasok produsen helm) + pod + marker, dirakit HelpMet tanpa bor cangkang, satu nomor helm = satu aset. Sertifikasi helm + pod bareng produsen pemasok, roadmap Produk (Audit 02 N10). Gak ada yang ditempel ke helm customer. Balik dan di-refurbish antar kontrak |
| Aturan pakai di site | Semua orang yang masuk area kerja (termasuk pekerja subkon / mandor borongan) pakai **helm site HelpMet**, dibagi di gerbang. Helm pribadi gak dipakai di area kerja (Audit 02 M11) |
| Kamera | **Kamera zona khusus** (Audit 02 C1): kamera murah ±Rp300–600rb, dipasang 3–4 m ngadep area bahaya, masuk biaya per site. CCTV yang udah ada **opsional** buat cakupan luas (cuma eskalasi tanpa identitas, karena marker gak kebaca dari 6–10 m) |
| Cost structure | Dipisah dua (Audit 02 M10). **Per helm:** aset diamortisasi (elektronik ±Rp240rb + pack cadangan ±Rp60rb + helm SNI ±Rp100rb, ±24 bulan) · ganti baterai · cadangan rusak/hilang · refurbish antar kontrak. **Per site (one-off, ditutup biaya instalasi):** mini PC (±Rp3–6 jt) · AP / mesh · kamera zona · dock charger · instalasi + tarik. **Lainnya:** perawatan & support · lisensi detector komersial · pengembangan + demo/pilot. Batas bawah biaya per helm **±Rp30rb/helm/bulan** (lihat §7.7) |
| Deteksi bahaya (AI) | **Model open source Construction-Hazard-Detection (yihong1120)**, satu model buat semua: orang, alat berat, kendaraan, safety cone, orang tanpa helm. Gak ada training. Lihat §5 |
| Pembeda | Deteksi bahayanya mirip sistem AI CCTV K3 yang udah ada. **Kontribusi HelpMet: alert dikirim langsung ke helm pekerja yang bersangkutan** (identitas ArUco, tanpa wajah), bukan ke manajemen |
| Zona dinamis crane / beban gantung | **Dihapus**, gak masuk final maupun roadmap |
| Aturan bahaya di final | Zona digambar petugas K3 · area dari safety cone · dekat alat berat · dekat kendaraan → helm getar. Orang tanpa helm → eskalasi ke petugas K3. Semua P0. **Demo (Audit 02 M8): live** = zona gambar + area cone + tanpa helm + commissioning · **video replay** = alat berat + kendaraan (rekaman proyek asli, dengan izin) |
| Pola getar | **Tetap satu pola:** getar **3 detik saat masuk zona**, lalu **1 detik tiap 10 detik** selama masih di zona (Audit 02 M1, biar gak getar seharian). Gak ada pola "sistem putus" (Audit 01 C1 ditolak, jawabannya lihat §8) |
| Model alert | Heartbeat tiap 200 ms selama di zona + `aid`, MQTT **QoS 0**. Helm yang jalanin pola getar. Helm anggap udah keluar zona kalau **> 3 detik** gak ada heartbeat (Audit 02 N8, motor gak nyala terus jadi timeout gak perlu ketat). ACK cuma dicatat |
| Alert fatigue | Orang yang kotaknya sebagian besar di dalam kotak alat berat / kendaraan = **operator di kabin**, diabaikan (gak digetarin, gak kena `no_helmet`). **Whitelist `authorized_ids` dihapus** dari desain. Metrik pilot: alert per pekerja per jam (Audit 02 M1) |
| Skala | Demo: 1 helm elektronik + 1 helm bermarker. Sistem MVP: `DICT_4X4_50` (30 helm). Skala: `DICT_4X4_250`, **ukuran marker sama**, risiko salah baca (jarak Hamming lebih kecil) ditahan voting identitas ≥ 2 bacaan + commissioning (Audit 02 C4) |
| Alarm area per zona | **Roadmap** (Audit M5) |
| Commissioning | **Dibangun di final (P0)**: petugas pilih helm N → helm N getar → kamera baca marker N → pekerja tekan tombol. Dijalanin **pas helm masuk site / habis servis**, bukan tiap shift (helm ↔ marker dipasang di pabrik, gak bisa ketuker). **Harian cukup self-test:** helm nyala → getar sekali → pekerja tekan tombol, tanpa antre di depan kamera (Audit 02 M5). Masuk wireframe + tabel risiko |
| Pairing helm ↔ nama | **Opsional.** Alert cukup pakai nomor helm. Kalau dipairing, nama muncul di eskalasi; kalau enggak, eskalasi nampilin "Helm #N". Demo pakai pairing (di-seed) |
| Tombol belakang | **Tekan 1× = "saya OK" / ACK · tahan 3 detik = SOS.** Gak ada LED, gak ada saklar. Power off = cabut pack |
| Helm demo | **1 helm elektronik + 1 helm biasa bermarker.** Adegan: dua orang jalan, cuma yang masuk zona yang diberi alert |
| Biaya per helm | Elektronik **±Rp240rb** (versi produk, termasuk LM66100, tanpa LED/switch) + helm SNI ±Rp100rb |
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
| **Dekat alat berat** | Radius putar excavator / loader | **AI** deteksi `machinery`, zona = radius dari **sisi terpanjang kotak**, dihaluskan median beberapa detik (biar gak "napas" waktu lengan dijulurin), ikut gerak | Helm getar |
| **Dekat kendaraan** | Area mundur / lintasan truk | **AI** deteksi `vehicle`, zona = radius dengan cara yang sama, ikut gerak | Helm getar |
| **Tanpa helm** | Orang yang gak bisa digetarin | **AI** deteksi `NO-Hardhat` di zona | Eskalasi ke petugas K3 |

Orang yang kotaknya sebagian besar di dalam kotak alat berat / kendaraan dianggap **operator di kabin** dan diabaikan.

**Narasi wajib:** sistem AI CCTV K3 yang udah ada (termasuk proyek open source yang modelnya kami pakai) berhenti di **melaporkan ke manajemen** dan menyimpan gambar pelanggaran. HelpMet mengambil persepsi yang sama, lalu **menyampaikannya ke orang yang sedang terancam**, lewat getar di helmnya sendiri, tanpa menyimpan gambar. Kredit ke proyek asal ditulis jelas.

**Framing tanpa helm:** orang tanpa helm gak bisa dikasih getar, jadi petugas K3 perlu tahu supaya bisa **menolong**, bukan supaya bisa **menegur**. Gak ada gambar yang disimpan.

**Batas klaim:**
- Zona alat berat / kendaraan = radius di koordinat gambar. Gak ngeklaim estimasi 3D atau jarak dalam meter. Dua keterbatasan ditulis jujur (Audit 02 M2): orang yang berdiri jauh di belakang mesin bisa kebaca masuk zona karena perspektif kamera miring (masuk skenario uji), dan zona kendaraan belum tahu arah gerak / mundur. Roadmap: homography + zona melebar ke arah gerak.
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
- **Angka:** total kecelakaan kerja nasional, porsi konstruksi, penyebab, pembanding global OSHA "Fatal Four". Semua angka **harus diverifikasi** ke sumber primer (§10).
- **Fokus data = *struck-by*** (Audit 02 M3): buka pakai tertabrak / tertimpa alat berat + kendaraan, karena itu yang benar-benar bisa dilihat kamera. Jatuh dari ketinggian disebut sebagai **cakupan sebagian** (galian, tepi lantai dasar, bukaan lantai yang kelihatan kamera) + respon cepat lewat deteksi jatuh di helm. Jangan buka pakai "jatuh 26%" sebagai masalah utama.
- **Akar masalah (3):** bahaya yang bergerak (alat berat, kendaraan) · pengawasan manusia gak bisa skala · peringatan gak sampai ke orang yang tepat.
- **Tabel solusi yang ada vs celahnya:** rambu, mandor, CCTV biasa, AI CCTV deteksi bahaya/APD (lapor ke manajemen, simpan gambar; contoh: Construction-Hazard-Detection), tag UWB/BLE, smart helmet. Celah yang diisi: belum ada yang **melihat bahaya dan langsung memberi tahu pekerja yang bersangkutan**.
- **Relevansi subtema:** AI for Health & Wellbeing, karena mencegah cedera, bukan mengobati.

### 7.3 Deskripsi Solusi
- 3 komponen: CV server, helm HelpMet, dashboard petugas K3.
- **Alur utama** bernomor (helm masuk site: commissioning sekali → awal shift: pekerja ambil helm site di gerbang, helm self-test getar sekali, tekan tombol → petugas K3 aktifkan zona / pasang cone → pekerja mendekat ke zona atau alat berat → kamera zona kenali nomor helm → hanya helm itu getar < 1 detik (3 detik, lalu 1 detik tiap 10 detik selama di zona) → berhenti setelah keluar → orang yang gak bisa diberi alert dieskalasi ke petugas K3).
- Fitur helm: getar (1 pola) · deteksi benturan/jatuh + countdown SOS 10 detik · deteksi helm dipakai · baterai hot-swap 1 shift. Tombol: 1× OK, tahan 3 detik SOS. Tanpa LED, tanpa saklar.
- **Prinsip human-centered:** pekerja yang pertama tahu · tanpa wajah, tanpa rekaman, tanpa gambar pelanggaran · log dipseudonimkan setelah shift · gak nambah beban kerja (zona cukup dari cone, commissioning cuma pas helm masuk site) · getar karena proyek bising · helm lengkap dirakit HelpMet, cangkang gak dibor.
- **Tabel pembeda** vs smart helmet biasa & AI CCTV K3 biasa.
- **Hapus** dari draft lama: paragraf pola getar kedua, alarm area sebagai fitur inti, zona dinamis beban crane.

### 7.4 Implementasi AI
- Domain: computer vision (deteksi objek, multi-object tracking, identifikasi berbasis marker).
- **Tabel pipeline:** deteksi (orang + bahaya, satu model) → tracking → decode ArUco → identity resolver → zone engine (zona gambar, area cone, radius alat berat/kendaraan) → alert manager.
- **Deteksi bahaya + alert personal** (§5) jadi subbab sendiri, ini hero-nya. Kredit model asal ditulis.
- **"Kenapa AI, dan di mana AI sengaja gak dipakai"**: AI buat persepsi (orang, bahaya). Identitas pakai ArUco (deterministik, tanpa biometrik), keputusan zona pakai geometri yang bisa diaudit. Langsung nyambung ke tema "kapan dan sejauh mana AI perlu dipakai".
- **Keterbatasan yang udah dihitung:** tabel jarak baca marker (kotak hitam 6 cm ±3 m, 12 cm ±5 m di 1080p; demo pakai marker atas ≥ 10 cm di ±3 m) → makanya pakai **kamera zona 3–4 m**, bukan CCTV yang ada · latency < 500 ms (+ baris RTSP: kalau pakai IP cam, sub-stream + low-latency mode, diukur) · foot point ketutup · zona alat berat 2D (perspektif, arah gerak). **Ukuran / bentuk marker = hasil tes di helm asli** (Audit 02 C2, kubah helm melengkung; opsi pelat datar kecil di atas helm karena helm dirakit HelpMet).
- **Target evaluasi** (recall masuk zona ≥ 95%, salah helm ≥ 98% benar, eskalasi 100%, latency p95 ≤ 250 ms) + daftar skenario uji. Tambah: **[TBD, usulan: deteksi cone / alat berat / kendaraan recall ≥ 90% di skenario demo; orang tanpa helm di zona → eskalasi 100%]**.

### 7.5 Desain UX & Wireframe
- Tabel 3 user: pekerja, petugas K3, manajer proyek.
- **Pengalaman pekerja:** gak ada aplikasi. Awal shift: ambil helm di gerbang, helm getar sekali, tekan tombol (self-test). Getar = keluar dari area (getar panjang pas masuk, getar pendek tiap 10 detik kalau masih di dalam). Habis jatuh: tekan 1× kalau OK, diam 10 detik = SOS otomatis. Tahan 3 detik = SOS manual. Baterai habis = tukar pack di pos.
- **Pengalaman petugas K3:** commissioning helm pas helm masuk site, gambar zona atau cukup pasang cone, atur aturan alat berat/kendaraan, tangani eskalasi. Pairing nama ke helm opsional.
- Referensi ke wireframe di lampiran (§9). Tiap gambar dikasih caption 1 kalimat.

### 7.6 Rencana Data
- **Tabel sumber:** model pretrained Construction-Hazard-Detection (yihong1120, kode + bobot AGPL-3.0) · dataset Roboflow Universe "Construction-Hazard-Detection" (6,7rb gambar, **CC BY 4.0**, dicek 2 Des, wajib atribusi di daftar pustaka) · ArUco (tanpa data) · video evaluasi rekaman sendiri dengan persetujuan · data uji sensor (jatuh ke matras, pakai-lepas 5 orang).
- **Pengelolaan:** video dan gambar gak pernah disimpan (termasuk gambar kejadian), cuma log kejadian · nama cuma muncul di eskalasi aktif, pairing nama opsional · log **dipseudonimkan setelah shift** (sambungan helm ↔ nama diputus) · data tinggal di site · video evaluasi dihapus setelah evaluasi · prinsip UU PDP No. 27/2022 (minimisasi data, pembatasan tujuan).

### 7.7 Rancangan Implementasi, Dampak, Keberlanjutan
- **Tech stack** (tabel) + **diagram arsitektur** (gambar, dihitung halaman, jadi kecil aja).
- Prinsip: jalur alert gak lewat dashboard · full lokal · helm berhenti sendiri kalau sinyal hilang > 3 detik.
- **Kelayakan:** teknis, biaya per helm (±Rp240rb elektronik + helm SNI), kamera zona khusus (CCTV yang ada opsional), daya ±10 jam per pack, skala (MVP 30 helm `DICT_4X4_50` → `DICT_4X4_250` dengan ukuran marker sama + voting identitas + commissioning).
- **Model bisnis:** customer, revenue (sewa **helm lengkap** per helm per bulan + instalasi), rumus nilai kontrak (jumlah helm × tarif × lama kontrak + instalasi), alasan sewa cocok buat kontraktor (jumlah pekerja & lama proyek udah ketahuan dari awal, helm balik dan dipakai lagi di proyek berikutnya), aturan pakai (semua orang di area kerja pakai helm site, termasuk subkon), cost (**per helm vs per site**, termasuk refurbish antar kontrak dan baris "lisensi detector komersial: Ultralytics Enterprise atau detector Apache-2.0 latih ulang", tanpa angka), channel, value bagi pembeli. Harga **[TBD dari sesi bisnis]**.
- **Hitungan biaya per helm per bulan** (batas bawah tarif): hardware (240rb + 60rb + helm SNI 100rb) ÷ 24 bulan ±Rp16,7rb · ganti baterai (LiPo ±300–500 siklus, 2 pack/tahun) ±Rp10rb · cadangan rusak/hilang 10%/tahun dari Rp400rb ±Rp3,3rb · **total ±Rp30rb**.
- **Biaya per site** (one-off, ditutup biaya instalasi): mini PC ±Rp3–6 jt · AP / mesh (gedung beton + besi butuh lebih dari 1 AP) · kamera zona ±Rp300–600rb per zona · dock charger · tenaga pasang + tarik.
- **Manajemen risiko** (tabel, §8).
- **Roadmap:** prototype (Des–Jan, eksplorasi, gak dibawa ke final) → MVP Hacking Day → pilot 1 site konstruksi (multi-kamera, kalibrasi jarak dalam meter) → produk (PCB custom, IP54, **sertifikasi helm + pod bareng produsen helm pemasok** (Audit 02 N10), alarm area, ekspansi ke gudang).
- **Dampak + metrik pilot:** kejadian masuk zona per minggu (turun), waktu di zona, % helm aktif dipakai, waktu respons eskalasi. **Bukan** jumlah pelanggaran.
- **Tabel konsistensi dengan Lean Canvas.**

## 8. Manajemen risiko (isi subbab 7)

| Risiko | Dampak | Mitigasi di proposal |
|---|---|---|
| Sistem mati (CV, kamera, WiFi, baterai) dan helm diam | Pekerja ngira aman | Helm tetap **satu pola getar** (keputusan tim: kesederhanaan buat pekerja). Kompensasinya: CV kirim heartbeat kesehatan, dashboard langsung merah, helm offline kedeteksi < 15 detik, petugas K3 diberi tahu. **Ditulis terang-terangan** sebagai keterbatasan + pelatihan pekerja: "helm adalah lapisan tambahan, bukan pengganti rambu" |
| Helm yang salah yang getar (marker, firmware gak cocok) | Orang yang terancam gak dapat alert | Helm + marker dirakit di pabrik (satu aset). **Commissioning pas helm masuk site (fitur final):** petugas pilih helm N → helm N getar → kamera harus baca marker N → pekerja tekan tombol. Harian: self-test getar + tombol |
| Marker gak kebaca (jarak, sudut, blur, kubah helm) | Orang di zona gak teridentifikasi | Kamera zona 3–4 m, marker ukuran hasil tes di helm asli, crop + upscale kepala, identitas "lengket" dari tracking, orang tak dikenal di zona dieskalasi. Roadmap: IMU matching |
| ID ketuker pas dua orang papasan / salah baca ID di dictionary besar | Alert ke orang yang salah | ByteTrack + voting identitas ≥ 2 bacaan + aturan konflik |
| Alert fatigue (pekerja yang memang tugasnya di zona / dekat alat berat digetarin terus) | Pekerja cuek / lepas helm | Getar 3 detik saat masuk lalu 1 detik tiap 10 detik (bukan terus-terusan), operator di kabin diabaikan, hysteresis, jadwal aktif zona. Metrik pilot: alert per pekerja per jam |
| Pekerja subkon bawa helm sendiri | `unidentified_in_zone` terus, eskalasi banjir | Aturan site: semua orang di area kerja pakai helm site HelpMet, dibagi di gerbang |
| Orang tanpa helm di zona | Gak bisa digetarin | Deteksi tanpa helm → eskalasi ke petugas K3. Roadmap: alarm area per zona |
| Latency gak cukup buat menghindar benda jatuh | Klaim berlebihan | Diposisikan sebagai **pencegahan** (berhenti sebelum masuk area), bukan menghindar |
| Tombol kepencet pas panik | Helm mati | Power off bukan lewat tombol (cabut pack). Tahan tombol = SOS, bukan mati |
| Model salah deteksi alat berat / kendaraan / cone | Alert palsu / bahaya kelewat | Zona gambar tetap jalan sebagai lapisan dasar, threshold confidence, evaluasi per kelas di lokasi sebelum dipakai |
| Lisensi model & Ultralytics (AGPL-3.0) buat komersial | Biaya / hukum | Lisensi enterprise, atau ganti ke detector Apache-2.0 yang dilatih ulang. Masuk Cost Structure. Dataset CC BY 4.0, aman dipakai komersial dengan atribusi |

## 9. Spec wireframe (buat tim)

Low-fidelity, hitam-putih, cukup kotak + label. Taruh di lampiran, tiap layar 1 caption.

| # | Layar | Isi minimum |
|---|---|---|
| 1 | **Live view + zona** | Video kamera zona, kotak tiap orang + nomor helm, poligon zona gambar, **area cone dan radius alat berat/kendaraan (beda gaya garis)**, orang di zona berwarna/ditandai. Panel samping: "Di zona sekarang" (**nomor helm**, bukan nama) |
| 2 | **Editor zona gambar** | Snapshot kamera, klik titik poligon, nama zona, toggle aktif. Daftar zona |
| 3 | **Pengaturan aturan bahaya** | Toggle + parameter: area cone (on/off), dekat alat berat (radius), dekat kendaraan (radius), eskalasi tanpa helm (on/off) |
| 4 | **Feed alert + eskalasi** | Daftar kejadian (waktu, helm, zona/aturan). Banner eskalasi kritis (orang tak dikenal / tanpa helm di zona, SOS, jatuh) + tombol "Tangani" |
| 5 | **Status helm** | Kartu per helm: online/offline, baterai, dipakai/tidak, self-test hari ini, status commissioning, nama pekerja (opsional) |
| 6 | **Commissioning helm** | Dijalanin pas helm masuk site. Pilih helm N → "Tes getar" → centang 3 langkah: helm getar, kamera baca marker N, pekerja tekan tombol → status lulus/gagal |
| 7 | **Pengalaman pekerja (helm)** | Diagram helm: posisi pod, tombol, modul getar di dahi + tabel aksi (getar, tekan 1×, tahan 3 detik). Boleh pakai render Blender |

Wireframe **gak boleh** nampilin: foto wajah, galeri gambar pelanggaran, ranking/skor pelanggaran per pekerja, apa pun yang kesannya "rapor" pekerja.

## 10. Data & fakta

| Fakta | Angka | Sumber | Status |
|---|---|---|---|
| Kecelakaan kerja 2022 → 2023 | 298.137 → 370.747 | Kemnaker (via BPJS/Kontan) | Verifikasi ke sumber primer |
| Kecelakaan kerja 2025 | 319.224 klaim, 9.834 meninggal, 4.133 cacat · ±28% lalu lintas | Draft B: BPJS Ketenagakerjaan via Antara (2026) | **Dipakai di draft B.** Verifikasi |
| Kecelakaan kerja 2024 | **462.241** (draft B, Kontan 2025) vs **±141 ribu** (catatan lama, BPJS) | Kontan / BPJS | ⚠️ **Bentrok** (Audit 03 S6). Cek angka mana yang satu seri sama 319.224 sebelum dipakai |
| Konstruksi AS 2024 | 1.034 kematian, 389 jatuh (95,9% ke level lebih rendah), 48,8% kematian jatuh industri swasta | BLS (2026) | **Dipakai di draft B** |
| Fatal Four | 65% cedera fatal 2011–2021, *struck-by* 53,1% cedera nonfatal kelompok itu | Harris dkk. (2023) | **Dipakai di draft B.** Ini angka *struck-by* yang dicari (Audit 02 M3) |
| Gangguan dengar pekerja konstruksi | 23% (vs 20% semua industri), 26.653 audiogram | NIOSH, Masterson & Themann (2025) | **Dipakai di draft B + C.5** |
| Rasio pengawas | 1:3.800, 268 spesialis K3 dari 1.366 | BCA Sekuritas / Antara (2026) | **Dipakai di draft B** |
| Porsi konstruksi | ±32% (2018), 31,9% (2015) | Kemnaker via Republika / jurnal | Data lama, cari yang lebih baru |
| Penyebab di konstruksi | Jatuh 26%, terbentur 12%, tertimpa 9% (2015) | Kemnaker via Republika (draft B: via Suara.com) | Data lama, disebut di draft B sebagai rujukan terakhir |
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
- [ ] **Harga sewa per helm per bulan.** Sesi bisnis khusus. Model & rumus kontrak udah locked (§4), cost floor ±Rp30rb/helm/bulan (§7.7). Yang belum: angka tarif, biaya instalasi per site, **minimal lama kontrak** (usulan: 3 bulan, biar setup gak rugi di kontrak pendek), **tier diskon** jumlah helm / kontrak panjang, harga mini PC + AP (belum ada di dokumen). Harga harus sama di Lean Canvas
- [ ] **Lean Canvas (FigJam) masih pakai model jual.** Revenue Streams diganti jadi sewa helm lengkap per helm/bulan + instalasi. Cost Structure: per helm (±Rp240rb elektronik + helm SNI) vs per site (mini PC, AP/mesh, **kamera zona**, dock), hapus "sensor suhu" (gak ada di BOM), tambah refurbish antar kontrak, pack cadangan, lisensi detector, akuisisi customer. UVP "proyek kecil" vs customer "menengah-besar" disamain
- [x] **Prop demo live alat berat / kendaraan.** Diputusin 2 Des (Audit 02 M8): alat berat + kendaraan = video replay di proposal. Tes prop RC di Desember tetap boleh, tapi proposal gak janjiin live
- [x] **Lisensi dataset Roboflow.** Dicek 2 Des: CC BY 4.0 (universe.roboflow.com/object-detection-qn97p/construction-hazard-detection). Atribusi masuk daftar pustaka
- [x] **N10 SNI** (Audit 02): helm SNI dari produsen pemasok, dirakit HelpMet tanpa bor cangkang, sertifikasi helm + pod bareng produsen itu (roadmap Produk). 2 Des
- [ ] **N11 judul** (Audit 02): dibahas di sesi proposal
- [ ] Metrik target deteksi bahaya (usulan: recall cone / alat berat / kendaraan ≥ 90% di skenario demo). **Draft D.6 udah nulis ≥ 90% sebagai target**: lock, atau tandai usulan di draft (Audit 03 S7)
- [ ] **Draft A + B disamain ke v3 di Google Doc** (Audit 03 S1): hapus crane / beban gantung, ganti "CCTV yang ada" → kamera zona, Rp236rb → ±Rp240rb + helm SNI, "langganan" → sewa helm lengkap, buka data pakai *struck-by*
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
- [ ] Commissioning (pas helm masuk site) + self-test harian ada di alur, wireframe, dan tabel risiko
- [ ] Demo: 1 helm elektronik + 1 helm bermarker. Alat berat/kendaraan = video replay
- [ ] Biaya ±Rp240rb elektronik + helm SNI per helm di semua tempat. Gak ada kalimat "pakai CCTV yang ada" sebagai kamera utama
- [ ] Gak ada nama pekerja di laporan/log jangka panjang (cuma di eskalasi aktif)
- [ ] Customer, revenue, cost, metric **sama persis** dengan Lean Canvas
- [ ] Semua angka punya sumber di daftar pustaka (termasuk model yihong1120)
- [ ] Wireframe 7 layar ada di lampiran
- [ ] Nama file `<Nama Tim>_Proposal.pdf`
