# Ide & Keputusan — Hackvidia 11.0

## Arah sekarang: K3 smart helmet (HelpMet)
- Masalah: keselamatan kerja (K3) di konstruksi (gudang = ekspansi roadmap).
- Solusi: kamera zona + AI deteksi bahaya (zona gambar, area cone, alat berat, kendaraan), kasih alert kalau ada pekerja di dalamnya. Alert diterima lewat smart helmet milik pekerja itu.
- Subtema: **AI for Health & Wellbeing**. Framing: melindungi pekerja, bukan mengawasi/memata-matai.
- Identifikasi pekerja: nomor helm pakai **ArUco marker** + tracking. Matching IMU ditunda. (Concern awal: marker warna/visual punya blind spot.)
- Alert di helm: **satu pola getar**.
- Fitur inti helm (locked): **getar, deteksi benturan, deteksi helm sedang dipakai atau tidak**.
- Power: baterai **hot-swappable ~500 mAh**. Supercap di-drop (ganti pack bisa bikin helm reboot).
- Pod sekecil mungkin: pack jadi lapisan luar pod, tombol ditekan dari belakang.

### Keputusan sinkronisasi (1 Des 2026)
Detail di [[PRD Proposal]] v2.
- **Customer:** kontraktor konstruksi menengah–besar. Gudang = ekspansi roadmap.
- **Deteksi bahaya:** model open source [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120, AGPL-3.0), satu model. Aturan di final (P0; 2 Des: alat berat + kendaraan didemoin lewat video replay): zona gambar · area safety cone · dekat alat berat · dekat kendaraan → helm getar. Orang tanpa helm → eskalasi ke petugas K3.
- **Pembeda:** persepsinya sama kayak AI CCTV K3 yang ada. Bedanya alert dikirim ke helm pekerja yang bersangkutan, dan gak ada gambar pelanggaran yang disimpan (biar gak terkesan menghakimi).
- **Zona dinamis crane / beban gantung:** dihapus (hazard tag dan open-vocab).
- **Commissioning awal shift:** dibangun di final. (2 Des: pindah ke pas helm masuk site, lihat bawah)
- **Tombol:** tekan 1× = OK/ACK, tahan 3 detik = SOS. Gak ada LED, gak ada saklar, mati = cabut pack.
- **Model alert:** heartbeat 200 ms + `aid`, MQTT QoS 0.
- **Pola getar sistem (Audit C1):** ditolak. Alarm area = roadmap.
- **Hardware:** CAD v5, motor + sensor IR di dahi, marker atas kotak hitam ≥ 10 cm, LM66100 masuk BOM, biaya ±Rp240rb per helm.
- **Demo:** 1 helm elektronik + 1 helm biasa bermarker.

### Keputusan resolve Audit 02 (2 Des 2026)
Detail di [[PRD Proposal]] v3 dan [[Audit 02 - Produk, Bisnis & Konsistensi]].
- **Yang disewain:** helm lengkap milik HelpMet (helm SNI + pod + marker, dirakit di pabrik). Semua orang di area kerja pakai helm site, dibagi di gerbang.
- **Kamera:** kamera zona khusus 3–4 m (±Rp300–600rb), masuk biaya per site. CCTV yang ada opsional.
- **Privasi:** nama cuma muncul di eskalasi aktif, pairing nama opsional, log dipseudonimkan setelah shift.
- **Pola getar:** 3 detik saat masuk zona, 1 detik tiap 10 detik selama masih di zona. Timeout heartbeat 3 detik. Operator di kabin diabaikan. Whitelist dihapus.
- **Commissioning:** pas helm masuk site / habis servis. Harian cukup self-test di helm.
- **Demo:** live = zona gambar + cone + tanpa helm + commissioning. Video replay = alat berat + kendaraan.
- **Narasi:** data dibuka pakai *struck-by* (tertabrak alat berat / kendaraan), jatuh = cakupan sebagian.
- **Biaya:** dipisah per helm (floor ±Rp30rb/helm/bulan) vs per site (mini PC, AP, kamera zona, dock).
- **Lisensi:** dataset CC BY 4.0 (atribusi), model AGPL-3.0 → baris lisensi detector komersial di cost.

## Kandidat ide sebelumnya (arsip)
- AI preloved selling (condition report + asisten listing WhatsApp/voice)
- Asisten keuangan harian ojol → sempat mau pindah ke wristband/IoT
- AI financial trainer anak (mirip Sprout) & detektor kusta (CV), shortlist 17 Nov
- Rute cepat ambulans pakai CCTV Jakarta (di-drop karena kurang USP)
- App ala Duolingo buat pencegahan demensia (usia 40–50)
- Skrining AI 3 penyakit kulit CKG (kusta, skabies, frambusia) buat kader puskesmas
- Alat skrining pendengaran bayi berbasis OAE (lihat `Data Skrining Pendengaran Bayi.md`)
- Konsumsi painkiller/antibiotik
