# Audit 03 — Sinkronisasi PRD

> 3 Des 2026 · 3 hari sebelum deadline preliminary.
> Scope: cek silang [[PRD Produk]] v3 + [[PRD Proposal]] v3 ke semua dokumen turunan: [[AI Design]], [[Web Stack]], [[Hardware Design]], [[Electrical Design]], [[K3 Smart Helmet — Product Spec Sheet]], [[Ide dan Keputusan]], [[Draft Proposal]], `CLAUDE.md`, plus audit sebelumnya.
> Index: [[Audit Index]]

## Verdict

Keputusan 2 Des (Audit 02) udah nyampe ke hampir semua dokumen. Yang bocor kebanyakan sisa kecil: angka lama, header versi, dan dua celah privasi di model data web. Yang paling gede: **[[Draft Proposal]] bagian A + B masih versi lama**, dan itu bagian yang pertama dibaca juri.

Semua yang bisa dibenerin di vault udah dibenerin di audit ini. Yang masih open butuh keputusan tim atau edit di Google Doc.

---

## 🔴 Critical

- [ ] **S1. Draft Proposal A + B masih ngelawan PRD v3** · *proposal* · Draft itu mirror Google Doc, jadi fix-nya di Google Doc, bukan di vault
  | Draft A / B | PRD v3 |
  |---|---|
  | "di bawah beban crane" (A), "area di bawah crane", "berdiri di bawah beban gantung" (B) | Zona crane **dihapus** |
  | "CCTV yang sudah ada di lokasi proyek", "CCTV yang sudah terpasang bisa dipakai ulang" (A) | **Kamera zona khusus** 3–4 m, CCTV yang ada opsional |
  | "±Rp236 ribu" (A) | ±Rp240rb elektronik + helm SNI ±Rp100rb |
  | "langganan per helm per bulan" (A) | **Sewa helm lengkap** per helm/bulan + biaya instalasi per site |
  | A + B dibuka pakai jatuh dari ketinggian | Data dibuka pakai *struck-by* (Audit 02 M3). Angka Harris dkk. (*struck-by* 53,1%) udah ada di B, tinggal dinaikin ke depan |
  | A gak nyebut AI yang **melihat bahaya** (cone, alat berat, kendaraan) | Pembeda wajib di Ringkasan (PRD Proposal §7.1) |
  | Paragraf terakhir B gak ada titik | — |

  Udah dicatat di [[PRD Proposal]] §11.

## 🟠 Major

- [x] **S2. Cost floor dua angka di PRD Proposal** · §4 + §7.7 bilang ±Rp30rb, §11 masih ±Rp25rb (angka sebelum helm SNI masuk aset). **Fix:** §11 → ±Rp30rb.
- [x] **S3. `Commission.workerId` bocorin nama ke log jangka panjang** · *web + privasi* · [[Web Stack]] masih nyimpen `workerId` di tabel `Commission`, padahal commissioning sekarang per helm (pas masuk site) dan nama gak boleh nyangkut di data > 1 shift (Audit 02 C5). **Fix:** `workerId` dihapus dari skema, [[PRD Produk]] §8 ditulis eksplisit "gak ada worker".
- [x] **S4. Filter log per helm** · [[PRD Produk]] §8 REST `events?…&helmetId`, [[Web Stack]] `events?…&zoneId`. Filter per helm itu jalan pintas ke "rapor per pekerja". **Fix:** PRD Produk ikut Web Stack (`zoneId`).
- [ ] **S6. Angka 2024 bentrok** · *data* · Draft B pakai **462.241** kasus 2024 (Kontan 2025), catatan lama PRD Proposal §10 **±141 ribu** (BPJS 2024). Dua-duanya gak bisa benar di seri yang sama. PRD §10 juga belum nyatet sumber yang dipakai draft B (BLS, Harris dkk., NIOSH, BCA Sekuritas). **Fix sebagian:** tabel §10 udah ditambahin semua sumber draft B + baris bentrok. Tinggal cek angka 2024 mana yang satu seri sama 319.224 (2025).
- [ ] **S8. Self-test "boot pertama hari itu" gak bisa dijalanin helm** · *firmware ↔ backend* · ESP32 gak punya RTC, LAN gak ada NTP (Audit 01 C6), jadi helm gak tahu tanggal. Ganti pack = reboot, jadi helm juga gak bisa bedain "boot pertama" vs "ganti pack siang". **Usulan:** backend (punya jam) kirim `test_buzz` `cid: "selftest"` pas helm `online` pertama hari itu. Masuk [[PRD Produk]] §15.

## 🟡 Minor

- [x] **S5. Header versi ketinggalan** · PRD Produk, AI Design, Web Stack, Hardware Design, Spec Sheet masih bilang "v2 / disinkronin ke PRD Proposal v2" padahal isinya v3. Diganti ke v3.
- [ ] **S7. Target deteksi bahaya** · Draft D.6 udah nulis "≥ 90%" sebagai target, PRD Produk §13 + AI Design §9 + PRD Proposal §11 masih "usulan / TBD". Tim lock angka ini, atau draft ditandai usulan.
- [ ] **S9. "Akhir shift" belum didefinisiin** · `Pairing` dihapus di akhir shift (pseudonimisasi), tapi gak ada pemicunya (jam di `Setting`? tombol "Tutup shift"?). Masuk [[PRD Produk]] §15.
- [x] **S10. AI Design sisa narasi lama** · §1 "baca feed CCTV", §2 "biasanya CCTV-nya udah ada di site", §5.2 "lisensi dataset dicek dulu". Diganti ke kamera zona + CC BY 4.0.
- [x] **S11. Biaya demo tiga angka** · Hardware Design ±Rp120–140rb, Electrical + PRD Produk ±Rp95–130rb. Hardware Design disamain ke ±Rp95–130rb.
- [x] **S12. Spec Sheet** · fitur inti #2 cuma nyebut `fall` (gak ada `impact`, sisa Audit 02 M6). Pack cadangan ditaruh di "infrastruktur per site", padahal PRD Proposal §4 masukin ke biaya **per helm**. Dua-duanya dibenerin.
- [x] **S13. Ide dan Keputusan** · "kasih alert kalau ada pekerja **di bawahnya**" (sisa crane) dan "Aturan di final (P0, **live**)" (sebelum M8). Dibenerin.
- [x] **S14. Roadmap belum nyebut sertifikasi** · Audit 02 N10 bilang sertifikasi helm + pod masuk roadmap Produk, PRD Proposal §7.7 belum. Ditambahin (Draft G.2 belum ditulis, ikutin pas nulis).
- [x] **S15. Tabel jarak marker** · PRD Produk §7.5 gak ada baris 4 m, padahal produk pakai kamera 3–4 m dan AI Design + Draft D.5 punya. Ditambahin.
- [x] **S16. `CLAUDE.md` ketinggalan** · web "stack not decided", sistem "CCTV". Disamain (stack web, kamera zona, pola getar, model sewa, PRD Produk sebagai sumber spec).

---

## Cek ulang temuan audit sebelumnya

| Temuan | Status 3 Des | Catatan |
|---|---|---|
| A01 N4 (30 helm) · A01 N6 (framing latency) | ✅ | Udah beres di Audit 02 tapi checkbox Audit 01 belum dicentang. Dicentang sekarang |
| A01 C5 · A02 N6 (schematic SVG/PNG rev 0.1) | Open | Export ulang dari Fusion sebelum masuk lampiran |
| A01 M2, M3, M4 | Open (docs ✅) | Nunggu breadboard |
| A01 M6 (RF venue) | Open | Channel scan pas check-in |
| A01 M7 · A02 N9 (email panitia hardware rakitan) | **Open, mendesak** | Belum ada email |
| A01 N1 (zona pixel) · N5 (BSSID) | Open | PRD Produk §15 |
| A01 N2 (panas) | Open | Belum ada kalimat di proposal. Kandidat: G.3 kelayakan, 1 kalimat "produk: ASA + ventilasi" |
| A01 N3 (primer VHB) | Open | Primer 3M 94 masih perlu |
| A01 N7 (scope web 24 jam) | Open | PRD Produk §15 |
| A02 C2 (marker di kubah) · M4 (`NO-Hardhat`) | Open | Tes Desember |
| A02 N11 (judul) | Open | Cover draft masih "Sistem Alert Zona Bahaya via Helmet…" |
| Lean Canvas masih model jual | Open | [[PRD Proposal]] §11. Samain **setelah** proposal final |

## Prioritas sebelum 6 Des

1. [ ] Tulis ulang Draft A + B di Google Doc (S1).
2. [ ] Putusin angka 2024 (S6) dan target deteksi ≥ 90% (S7).
3. [ ] Email panitia soal hardware rakitan (A01 M7).
4. [ ] Lean Canvas disamain ke proposal.

S8 dan S9 gak ngaruh ke proposal, cukup diputusin sebelum Hacking Day.
