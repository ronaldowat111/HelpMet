# Draft Proposal — HelpMet

> Status: **mirror dari Google Doc tim** (tab "Proposal"), diambil 2 Des 2026: https://docs.google.com/document/d/1c23DG3z3QRIznVx-yWSPJkHej0xKhiIitosAYmHn18I/edit?tab=t.0
> Sumber utama sekarang Google Doc. Bagian yang kosong memang belum ditulis, diisi satu per satu.
> Spec isi proposal tetap [[PRD Proposal]].

---

## Cover

**HelpMet: Sistem Alert Zona Bahaya via Helmet Pekerja Konstruksi Berbasis Computer Vision**

[gambar]

**Disusun oleh:**
**Calon Wapres**
Arya Sheva Satyatama - 2902654556
Aaron Hartono - 2902591220
Benard Dimitri Tasidjawa - 2902732406
Edric Fortino Thenando - 2902607591
Theodorus Tjandraatmadja - 2902614325

**Daftar Isi**

[Daftar isi]

---

## A. Ringkasan Eksekutif

Sepanjang 2025 tercatat 319.224 klaim kecelakaan kerja di Indonesia, 9.834 di antaranya berujung kematian. Sektor konstruksi menyumbang porsi terbesar, dan dua penyebab utamanya adalah jatuh dari ketinggian serta tertimpa benda. Banyak kejadian ini berawal dari hal sederhana: pekerja berdiri atau lewat di bawah area yang sedang berbahaya, misalnya di bawah beban crane, di bawah perancah yang sedang dikerjakan, atau di tepi lantai yang belum berpagar. Rambu, garis pembatas, dan teguran mandor tidak bisa mengawasi semua titik sepanjang shift 8-10 jam.

HelpMet adalah sistem pencegahan yang terdiri dari dua bagian. CCTV yang sudah ada di lokasi proyek dijalankan bersama model computer vision yang mendeteksi setiap orang, mengenali nomor helmnya lewat marker ArUco, dan memeriksa apakah ia sedang berada di zona bahaya. Begitu itu terjadi, sistem mengirim sinyal ke helm pekerja tersebut, dan hanya helm itu, yang langsung bergetar dalam waktu kurang dari satu detik dan berhenti setelah pekerja keluar dari zona. Helm juga mendeteksi benturan atau jatuh, serta mendeteksi apakah helm sedang dipakai, sehingga petugas K3 tahu pekerja mana yang sedang tidak bisa dijangkau alert.

Pendekatan kami berpusat pada pekerja. Orang pertama yang tahu ada bahaya adalah pekerja itu sendiri, bukan atasannya. Sistem tidak memakai pengenalan wajah, tidak merekam video, dan hanya mengenal nomor helm. Seluruh sistem berjalan lokal di lokasi proyek tanpa internet. Biaya elektronik tambahan per helm diperkirakan sekitar Rp236 ribu, dan CCTV yang sudah terpasang bisa dipakai ulang. Model bisnis yang kami usulkan adalah langganan per helm per bulan untuk kontraktor menengah dan besar.

## B. Latar Belakang dan Analisis Masalah

Sepanjang 2025, BPJS Ketenagakerjaan mencatat 319.224 klaim kecelakaan kerja di Indonesia, dengan 9.834 kasus berujung kematian dan 4.133 kasus cacat fungsi atau cacat total (Antara, 2026). Hampir 14 ribu kasus dalam setahun berakhir dengan kematian atau cacat, dan jumlah klaim setara kurang lebih 875 per hari. Sekitar 28% klaim, lebih dari 87 ribu kasus, terjadi di lalu lintas (BPJS Ketenagakerjaan, 2026), sehingga masih ada lebih dari 230 ribu klaim di luar lalu lintas. Total klaim memang turun dari 462.241 kasus pada 2024 (Kontan, 2025), tetapi penurunan itu tidak mengubah fakta bahwa hampir sepuluh ribu pekerja meninggal dalam satu tahun.

Konstruksi termasuk sektor paling berisiko, dan bahayanya sering datang dari atas kepala pekerja. Data Biro Statistik Tenaga Kerja Amerika Serikat (BLS) mencatat 1.034 kematian di industri konstruksi swasta pada 2024; 389 di antaranya karena jatuh, terpeleset, atau tersandung, dan 95,9% dari kasus itu adalah jatuh ke level lebih rendah. Konstruksi menyumbang 48,8% dari seluruh kematian jenis ini di industri swasta (BLS, 2026). Selain jatuh, ada tertimpa dan terbentur benda. Empat bahaya utama konstruksi, yaitu jatuh, struck-by, tersengat listrik, dan terjepit, menyebabkan 65% cedera fatal pada 2011–2021 dan 40% cedera nonfatal pada 2011–2020, dan struck-by mencakup 53,1% dari cedera nonfatal kelompok itu (Harris dkk., 2023). Untuk Indonesia, kami tidak menemukan rincian penyebab per sektor pada rilis terbaru. Rujukan terbuka terakhir, data Kemnaker 2015, mencatat pekerja konstruksi menyumbang 31,9% dari total kecelakaan, dengan jatuh dari ketinggian 26% dan terbentur 12% (Suara.com, 2015).

Pengawasan tidak mampu mengejar skala ini. Rasio pengawas ketenagakerjaan terhadap perusahaan sekitar 1:3.800, dan dari 1.366 pengawas aktif hanya 268 yang berstatus spesialis K3. Menaker menyebut pengawasan masih didominasi pendekatan konvensional, belum sepenuhnya berbasis risiko, dan belum didukung teknologi digital (BCA Sekuritas/Antara, 2026). Pengawasan di dalam proyek jatuh ke petugas K3 atau mandor, yang harus memantau banyak titik sekaligus sambil mengatur pekerjaan.

Perlindungan di lapangan masih bertumpu pada rambu, pita pembatas, peluit, dan teguran mandor. Semuanya statis, sedangkan zona berbahaya berpindah sepanjang hari: area di bawah crane hanya berbahaya saat ada pengangkatan, dan area di bawah perancah hanya saat ada pekerjaan di atasnya. Peringatan lisan juga tenggelam di kebisingan. Studi NIOSH atas audiogram 26.653 pekerja konstruksi menemukan gangguan pendengaran pada 23% pekerja yang terpapar bising, di atas rata-rata 20% semua industri, dan menggarisbawahi bahwa sumber isyarat peringatan harus mudah dikenali di lokasi yang tampilannya berubah setiap hari (Masterson & Themann, 2025). Pekerja yang berdiri di bawah beban gantung tidak melihat bahayanya, tidak mendengar teriakan, dan tidak tahu peringatan itu ditujukan kepadanya. Pengguna utama HelpMet adalah pekerja lapangan, sedangkan petugas K3 atau mandor memakai dashboard, dan kontraktor konstruksi menengah-besar menjadi pembeli

## C. Deskripsi Solusi

> *Draft Claude (2 Des), ikut [[PRD Proposal]] v3 §7.3. Target 1,75 halaman, ±800 kata termasuk tabel. Kalau kepanjangan, potong C.4 dulu (detail helm bisa pindah ke lampiran Render Helm dan Pod). Cara AI membentuk zona sengaja gak ditulis di sini, masuk ke D.*

HelpMet memindahkan peringatan bahaya dari papan rambu ke kepala pekerja. Kamera dan AI melihat bahaya di lokasi proyek, lalu hanya helm pekerja yang sedang terancam yang bergetar. Pekerja tidak perlu membuka aplikasi atau menekan apa pun untuk mendapat perlindungan.

### C.1 Komponen Sistem

1. **Kamera zona dan server computer vision.** Kamera dipasang pada ketinggian 3–4 m menghadap area berbahaya dan terhubung ke satu mini PC di lokasi. Model AI di mini PC mengenali orang, alat berat, kendaraan, safety cone, dan orang tanpa helm, membaca nomor helm, lalu menentukan siapa yang sedang berada di area berbahaya.
2. **Helm HelpMet.** Helm proyek ber-SNI dari produsen pemasok yang dirakit lengkap oleh HelpMet: pod elektronik kecil di bagian belakang, modul getar di sweatband dahi, dan marker nomor helm di bagian atas. Satu nomor helm adalah satu aset.
3. **Dashboard petugas K3** di pos K3 untuk menyiapkan helm, mengatur zona dan aturan bahaya, serta menangani eskalasi.

Ketiga komponen terhubung lewat jaringan lokal di lokasi proyek dan tidak membutuhkan internet.

### C.2 Cara Kerja

1. **Helm baru masuk lokasi proyek.** Petugas K3 melakukan pengecekan awal helm satu kali: memilih helm nomor N di dashboard, helm N bergetar, kamera membaca marker N, lalu pekerja menekan tombol. Pengecekan ini memastikan getaran selalu sampai ke helm yang benar, dan hanya diulang setelah helm diservis.
2. **Awal shift.** Setiap orang yang masuk area kerja, termasuk pekerja subkontraktor, mengambil helm HelpMet di gerbang. Helm bergetar sekali saat menyala, dan pekerja menekan tombol sebagai tanda helm berfungsi.
3. **Petugas menyiapkan area.** Petugas menggambar zona untuk bahaya yang diam, atau cukup memasang safety cone seperti biasa. Zona di sekitar alat berat dan kendaraan terbentuk otomatis dan ikut bergerak.
4. **Pekerja mendekati bahaya.** Pekerja dengan helm nomor 3 memotong jalan di belakang excavator.
5. **AI mengenali situasinya.** Kamera melihat orang tersebut, membaca nomor helm 3, dan menemukan posisinya di dalam zona alat berat.
6. **Hanya helm nomor 3 yang bergetar,** kurang dari satu detik setelah ia masuk: getar 3 detik, lalu getar singkat setiap 10 detik selama masih di zona. Pekerja di sebelahnya yang tidak masuk zona tidak merasakan apa pun.
7. **Getar berhenti** begitu pekerja keluar dari zona.
8. **Eskalasi ke petugas K3** untuk kondisi yang tidak bisa ditangani lewat getaran: orang di zona tanpa helm atau dengan nomor helm yang tidak terbaca, SOS, dan jatuh. Tujuannya agar petugas bisa segera menolong.

### C.3 Bahaya yang Dikenali

| Bahaya | Contoh | Respons |
|---|---|---|
| Zona yang digambar petugas | Tepi galian, bukaan lantai, bawah perancah | Helm bergetar |
| Area yang dibatasi safety cone | Area pengecoran, jalur material | Helm bergetar |
| Dekat alat berat | Radius putar excavator dan loader | Helm bergetar |
| Dekat kendaraan | Lintasan dan area mundur truk | Helm bergetar |
| Orang tanpa helm di zona | Tamu, pekerja yang melepas helm | Eskalasi ke petugas K3 |

Operator di dalam kabin alat berat atau kendaraan tidak ikut digetarkan. Cara AI membentuk setiap zona dijelaskan pada bagian D.

### C.4 Fitur Helm

| Fitur | Cara kerja | Manfaat |
|---|---|---|
| Getar di area bahaya | Motor getar di dahi, satu pola | Tetap terasa di proyek yang bising dan saat memakai pelindung telinga |
| Deteksi benturan dan jatuh | Accelerometer mengenali benturan serta pola jatuh bebas lalu benturan | Setelah jatuh ada hitung mundur 10 detik. Tanpa respons, SOS otomatis terkirim ke petugas K3 |
| Deteksi helm dipakai | Sensor jarak di dahi | Helm yang tidak dipakai tidak bisa menyampaikan getaran, sehingga petugas perlu tahu |
| Satu tombol di belakang | Tekan sekali = "saya baik-baik saja", tahan 3 detik = SOS | Tanpa LED dan saklar. Helm hanya mati jika pack dicabut, sehingga tombol yang terpencet saat panik tidak mematikan helm |
| Baterai *hot-swap* | Pack ±500 mAh, diisi di dock pos K3 | ±10 jam per pack, cukup untuk satu shift |

### C.5 Prinsip Human-Centered

- **Pekerja yang pertama tahu.** Peringatan pertama selalu sampai ke helm pekerja, bukan ke laporan atasan.
- **Getar, bukan suara.** Sebanyak 23% pekerja konstruksi yang terpapar bising mengalami gangguan pendengaran (bagian B), dan teriakan tenggelam di kebisingan proyek. Getar di dahi tetap terasa dan jelas ditujukan kepada pemakainya.
- **Tanpa wajah dan tanpa rekaman.** Sistem hanya mengenal nomor helm. Video diproses di memori lalu dibuang, termasuk saat terjadi kejadian.
- **Nama hanya untuk menolong.** Nama pekerja hanya muncul saat eskalasi aktif. Setelah shift selesai, log dipisahkan dari nama sehingga tidak bisa dijadikan rapor per pekerja.
- **Tidak menambah beban kerja.** Pekerja cukup memakai helm. Petugas cukup memasang cone seperti biasa, dan pengecekan awal helm hanya dilakukan sekali saat helm masuk lokasi.
- **Peringatan yang tidak melelahkan.** Getar panjang hanya saat masuk zona, lalu singkat dan jarang, supaya pekerja yang tugasnya memang di dekat bahaya tidak terganggu sepanjang hari.
- **Helm tetap memenuhi standar.** Helm ber-SNI dirakit tanpa mengebor cangkang. Sertifikasi helm yang sudah terpasang pod dilakukan bersama produsen pemasok.

### C.6 Pembeda dari Solusi yang Ada

| | Smart helmet biasa | AI CCTV K3 biasa | **HelpMet** |
|---|---|---|---|
| Melihat bahaya di sekitar pekerja | ✗ | ✓ | ✓ |
| Yang diberi tahu | Petugas, setelah kejadian | Manajemen | **Pekerja yang terancam, saat itu juga** |
| Identitas | — | Sering memakai wajah | Nomor helm |
| Menyimpan gambar | — | Ya, gambar pelanggaran | Tidak sama sekali |
| Nama pekerja di laporan | — | Ya | Hanya saat eskalasi aktif |
| Butuh internet | Tergantung | Sering (cloud) | Tidak, berjalan lokal |

Deteksi bahaya dengan kamera bukan hal baru. Yang belum ada adalah sistem yang menyampaikan hasil deteksi itu langsung ke orang yang sedang terancam. HelpMet melindungi, bukan mengawasi.

## D. Implementasi AI

> *Draft Claude (3 Des), ikut [[PRD Proposal]] §7.4 + [[AI Design]]. Target 2 halaman. Sekarang ±1.050 kata, kepanjangan ±150. Kalau perlu potong: D.4 paragraf 1 dipendekin, D.6 kalimat skenario dihapus. Alur pengguna sengaja gak diulang (udah di C.2).*

### D.1 Domain dan Alasan Pemakaian AI

HelpMet memakai AI di domain computer vision, yaitu deteksi objek, pelacakan banyak objek (*multi-object tracking*), dan identifikasi berbasis marker. AI dibutuhkan karena bahaya di proyek konstruksi tidak diam. Excavator berputar, truk mundur, dan safety cone dipindah sepanjang hari, sehingga zona bahaya yang digambar sekali lalu dibiarkan akan cepat usang. Alternatif berbasis tag seperti UWB atau BLE beacon hanya mengetahui posisi tag dan membutuhkan *anchor* tambahan di setiap area. Sistem seperti itu tidak bisa melihat orang yang tidak membawa tag, sedangkan kamera melihat semua orang, termasuk yang tidak memakai helm.

Kami juga menentukan bagian yang sengaja tidak memakai AI. AI hanya dipakai untuk persepsi, yaitu mengenali orang dan bahaya di dalam gambar. Identitas pekerja dibaca dari marker ArUco yang deterministik, tanpa wajah dan tanpa data biometrik. Keputusan apakah seseorang berada di zona bahaya diambil dengan aturan geometri yang bisa diperiksa ulang. Dengan pembagian ini, bagian yang menentukan siapa yang diberi peringatan tetap bisa dijelaskan dan diaudit.

### D.2 Alur Pemrosesan

Setiap frame kamera melewati enam tahap di satu mini PC di lokasi proyek. Frame hanya diproses di memori lalu dibuang.

| Tahap | Teknologi | Fungsi |
|---|---|---|
| 1. Deteksi | Construction-Hazard-Detection (YOLO, yihong1120) | Mengenali orang, orang tanpa helm, alat berat, kendaraan, dan safety cone dalam satu model |
| 2. Pelacakan | ByteTrack | Memberi ID yang stabil antar-frame untuk orang, alat berat, dan kendaraan |
| 3. Pembacaan marker | OpenCV ArUco | Membaca nomor helm dari marker di atas helm |
| 4. Penentuan identitas | Aturan voting | Memasangkan nomor helm dengan orang yang dilacak |
| 5. Mesin zona | Geometri poligon dan elips | Membentuk zona bahaya dan memeriksa siapa yang berada di dalamnya |
| 6. Pengelola alert | MQTT | Mengirim sinyal ke helm yang bersangkutan dan eskalasi ke dashboard |

Model deteksi yang kami pakai adalah model open source Construction-Hazard-Detection karya yihong1120 (lisensi AGPL-3.0) yang sudah dilatih dengan foto lokasi konstruksi, sehingga kami tidak perlu melatih model dari awal. Kelas untuk memeriksa kepatuhan seperti rompi dan masker sengaja tidak dipakai, karena tujuan sistem adalah melindungi pekerja, bukan menilai pelanggaran.

### D.3 Dari Deteksi Bahaya ke Peringatan Personal

Hasil deteksi diubah menjadi zona bahaya dengan cara yang berbeda untuk setiap jenis bahaya.

| Jenis zona | Cara terbentuk |
|---|---|
| Zona gambar | Poligon yang digambar petugas K3 di atas tampilan kamera |
| Area safety cone | Cone yang berdekatan (minimal tiga) dikelompokkan, lalu zona dibentuk dari garis terluar kelompok itu ditambah margin. Posisi cone dihaluskan selama satu detik agar zona tidak berkedip |
| Alat berat dan kendaraan | Elips di lantai yang berpusat di bagian bawah objek, dengan radius dari sisi terpanjang kotak deteksi. Ukurannya dihaluskan selama dua detik agar zona tidak membesar dan mengecil saat lengan excavator dijulurkan, dan posisinya ikut bergerak bersama objek |

Posisi pekerja diwakili oleh titik kakinya, yaitu titik tengah bagian bawah kotak deteksi orang. Pekerja dianggap masuk zona setelah titik kakinya berada di dalam zona selama dua frame berturut-turut, dan dianggap keluar setelah sekitar setengah detik berada di luar batas zona yang sedikit diperlebar. Jeda ini mencegah helm bergetar lalu berhenti berulang kali saat pekerja berdiri tepat di tepi zona. Orang yang sebagian besar tubuhnya berada di dalam kotak alat berat atau kendaraan dianggap operator di kabin dan tidak ikut diperiksa.

Begitu pekerja yang sudah dikenali masuk zona, sistem mengirim sinyal ke helm bernomor sama setiap 200 milidetik selama ia masih di dalam. Helm berhenti bergetar sendiri jika sinyal tidak datang lebih dari tiga detik, sehingga helm tidak terus bergetar ketika koneksi putus.

Sistem AI CCTV K3 yang sudah ada, termasuk proyek asal model yang kami pakai, berhenti pada melaporkan pelanggaran ke manajemen dan menyimpan gambarnya. HelpMet memakai persepsi yang sama, tetapi hasilnya disampaikan langsung ke orang yang sedang terancam lewat getar di helmnya, tanpa menyimpan gambar apa pun.

### D.4 Identitas Tanpa Wajah

Setiap helm membawa marker ArUco (DICT_4X4_50) di bagian atas yang berisi nomor helm. Marker dibaca dua kali per frame: sekali dari seluruh gambar, dan sekali dari potongan area kepala setiap orang yang diperbesar agar marker yang jauh tetap terbaca. Satu bacaan saja tidak cukup untuk menetapkan identitas. Nomor helm baru dipasangkan ke seseorang setelah terbaca minimal dua kali dan jauh lebih sering daripada nomor lain, lalu identitas itu tetap menempel lewat pelacakan meskipun marker sesekali tertutup. Satu nomor helm hanya boleh dimiliki satu orang pada satu waktu.

Orang di zona yang tidak bisa diberi getar, yaitu orang tanpa helm atau yang nomor helmnya tidak terbaca lebih dari satu detik, dilaporkan ke petugas K3 agar bisa segera dihampiri dan ditolong.

### D.5 Keterbatasan yang Sudah Diperhitungkan

Risiko teknis terbesar adalah jarak baca marker. Kami menghitung perkiraan lebar marker dalam piksel pada kamera 1080p dengan sudut pandang 70°. Marker mulai sulit dibaca di bawah sekitar 30 piksel.

| Jarak kamera | Marker 6 cm | Marker 10 cm | Marker 12 cm |
|---|---|---|---|
| 3 m | ±27 px | ±46 px | ±55 px |
| 4 m | ±21 px | ±34 px | ±41 px |
| 5 m | ±16 px | ±27 px | ±33 px |
| 8 m | ±10 px | ±17 px | ±21 px |

Karena itu HelpMet memakai kamera zona khusus setinggi 3–4 m yang menghadap area bahaya, dengan marker atas minimal 10 cm. CCTV yang sudah ada (umumnya 6–10 m) tetap bisa mendeteksi orang di zona, tetapi hanya untuk eskalasi tanpa identitas. Ukuran dan bentuk final marker ditentukan dari uji di helm asli karena puncak helm melengkung.

Keterbatasan lain yang kami catat:
- **Latensi.** Estimasi 120–260 ms dari frame ditangkap sampai sinyal dikirim, dengan target di bawah 500 ms sampai helm bergetar. Kamera IP lewat RTSP bisa menambah jeda, sehingga dipakai *sub-stream* mode latensi rendah dan diukur lebih dulu.
- **Zona 2D.** Zona alat berat dan kendaraan dihitung di koordinat gambar, bukan dalam meter. Orang yang jauh di belakang mesin bisa terbaca masuk zona karena perspektif kamera, dan zona kendaraan belum mengikuti arah gerak. Keduanya masuk roadmap lewat kalibrasi bidang lantai (*homography*).
- **Kaki tertutup.** Titik kaki bisa meleset bila kaki tertutup barang, sehingga posisi tersebut ditandai kurang yakin.
- **Akurasi model.** Angka mAP50-95 0,48–0,67 (tergantung varian) adalah hasil validasi pembuat model, bukan hasil uji kami.

### D.6 Target Evaluasi

| Metrik | Target |
|---|---|
| Kejadian masuk zona yang tertangkap | ≥ 95% |
| Alert sampai ke helm yang benar | ≥ 98%, tanpa salah helm di skenario demo |
| Orang tanpa helm atau tanpa identitas di zona yang dieskalasi | 100% |
| Deteksi cone, alat berat, dan kendaraan di skenario uji | ≥ 90% |
| Alert palsu saat berjalan di tepi zona | ≤ 1 per 10 menit |
| Latensi CV (p95) | ≤ 250 ms |

Pengujian memakai video rekaman sendiri dengan persetujuan peserta, ditambah rekaman proyek asli untuk skenario alat berat dan kendaraan. Skenario mencakup dua orang yang hanya salah satunya masuk zona, dua orang berpapasan, marker tertutup, cahaya redup, orang tanpa helm, helm yang dijinjing, cone yang dipindah, dan operator di kabin. Video uji dihapus setelah evaluasi selesai.

## E. Desain UX dan Wireframe

### E.1 Pengguna

### E.2 Pekerja Konstruksi

### E.3 Wireframe Dashboard

## F. Rencana Data

### F.1 Sumber Data

### F.2 Pengelolaan Data

## G. Rancangan Implementasi, Dampak, dan Keberlanjutan

### G.1 Tech Stack dan Arsitektur

HelpMet dibangun dari tiga komponen yang terhubung lewat jaringan lokal di lokasi proyek: server computer vision, helm HelpMet, dan dashboard petugas K3. Seluruhnya memakai teknologi matang dan open source agar bisa dirakit cepat dan diaudit.

### G.2 Roadmap Development

### G.3 Analisis Kelayakan dan Skalabilitas

### G.4 Model Bisnis

### G.5 Dampak

---

## Daftar Pustaka

## Lampiran

Wireframe / Low-Fidelity Design

Render Helm dan Pod

Competitor Analysis

Diagram Arsitektur

[gambar]
Gambar 1.5 Sitemap Website
