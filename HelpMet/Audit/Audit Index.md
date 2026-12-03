# Audit Index

Kumpulan audit arsitektur HelpMet (hardware → firmware → AI → web). Tiap audit satu note, nomornya urut. Temuan pakai checklist biar bisa di-track sampai beres.

**Level:** 🔴 Critical (bisa bikin sistem gagal ngelindungin / kena nilai besar) · 🟠 Major (bakal ketemu pas testing) · 🟡 Minor (polish / poin proposal)

| # | Tanggal | Scope | Temuan | Status |
|---|---|---|---|---|
| 01 | 1 Des 2026 | Arsitektur sistem end-to-end (dari dokumen desain, belum ada kode) | 6 🔴 · 7 🟠 · 7 🟡 | Open |
| 02 | 2 Des 2026 | Produk, bisnis & konsistensi antar dokumen (sudut pandang SWE + AI engineer + pemilik usaha konstruksi) | 6 🔴 · 11 🟠 · 11 🟡 | Sebagian besar beres 2 Des. Open: C2, M4 (tes Desember), N6, N11. Draft A + B dipindah ke Audit 03 S1 |
| 03 | 3 Des 2026 | Sinkronisasi PRD Produk + PRD Proposal ke semua dokumen turunan | 1 🔴 · 5 🟠 · 10 🟡 | 11 beres 3 Des. Open: S1 (Draft A + B), S6, S7, S8, S9 |

- [[Audit 01 - Arsitektur Sistem]]
- [[Audit 02 - Produk, Bisnis & Konsistensi]]
- [[Audit 03 - Sinkronisasi PRD]]

## Cara pakai
- Audit baru → bikin `Audit NN - <scope>.md`, tambah baris di tabel atas.
- Temuan yang udah beres → centang `[x]` di note audit-nya + tulis di mana fix-nya (note / commit).
- Audit berikutnya cek ulang temuan yang masih open dari audit sebelumnya.
