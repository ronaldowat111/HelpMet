# Ide & Keputusan — Hackvidia 11.0

## Arah sekarang: K3 smart helmet (HelpMet)
- Masalah: keselamatan kerja (K3) di konstruksi / gudang.
- Solusi: CCTV deteksi area tidak aman, kasih alert kalau ada pekerja di bawahnya. Alert diterima lewat smart helmet.
- Subtema: **AI for Health & Wellbeing**. Framing: melindungi pekerja, bukan mengawasi/memata-matai.
- Identifikasi pekerja: nomor helm pakai **ArUco marker** + tracking. Matching IMU ditunda. (Concern awal: marker warna/visual punya blind spot.)
- Alert di helm: **satu pola getar**.
- Fitur inti helm (locked): **getar, deteksi benturan, deteksi helm sedang dipakai atau tidak**.
- Power: baterai **hot-swappable ~500 mAh**. Supercap di-drop (ganti pack bisa bikin helm reboot).
- Pod sekecil mungkin: pack jadi lapisan luar pod, tombol ditekan dari belakang.

### Keputusan sinkronisasi (1 Des 2026)
Detail di [[PRD Proposal]] v2.
- **Customer:** kontraktor konstruksi menengah–besar. Gudang = ekspansi roadmap.
- **Deteksi bahaya:** model open source [Construction-Hazard-Detection](https://huggingface.co/yihong1120/Construction-Hazard-Detection) (yihong1120, AGPL-3.0), satu model. Aturan di final (P0, live): zona gambar · area safety cone · dekat alat berat · dekat kendaraan → helm getar. Orang tanpa helm → eskalasi ke petugas K3.
- **Pembeda:** persepsinya sama kayak AI CCTV K3 yang ada. Bedanya alert dikirim ke helm pekerja yang bersangkutan, dan gak ada gambar pelanggaran yang disimpan (biar gak terkesan menghakimi).
- **Zona dinamis crane / beban gantung:** dihapus (hazard tag dan open-vocab).
- **Commissioning awal shift:** dibangun di final.
- **Tombol:** tekan 1× = OK/ACK, tahan 3 detik = SOS. Gak ada LED, gak ada saklar, mati = cabut pack.
- **Model alert:** heartbeat 200 ms + `aid`, MQTT QoS 0.
- **Pola getar sistem (Audit C1):** ditolak. Alarm area = roadmap.
- **Hardware:** CAD v5, motor + sensor IR di dahi, marker atas kotak hitam ≥ 10 cm, LM66100 masuk BOM, biaya ±Rp240rb per helm.
- **Demo:** 1 helm elektronik + 1 helm biasa bermarker.

## Kandidat ide sebelumnya (arsip)
- AI preloved selling (condition report + asisten listing WhatsApp/voice)
- Asisten keuangan harian ojol → sempat mau pindah ke wristband/IoT
- AI financial trainer anak (mirip Sprout) & detektor kusta (CV), shortlist 17 Nov
- Rute cepat ambulans pakai CCTV Jakarta (di-drop karena kurang USP)
- App ala Duolingo buat pencegahan demensia (usia 40–50)
- Skrining AI 3 penyakit kulit CKG (kusta, skabies, frambusia) buat kader puskesmas
- Alat skrining pendengaran bayi berbasis OAE (lihat `Data Skrining Pendengaran Bayi.md`)
- Konsumsi painkiller/antibiotik
