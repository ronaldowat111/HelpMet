# Web Stack — Dashboard Petugas K3

> Status: draft v1 (30 Nov 2026), hasil interview. Keputusan di bawah udah dipilih tim; yang ditandai **Usulan** masih boleh diubah.
> Terkait: [[AI Design]] (kontrak MQTT/HTTP CV), [[Hardware Design]], [[K3 Smart Helmet — Product Spec Sheet]]

## Keputusan (locked dari interview)

| Topik | Keputusan | Alasan singkat |
|---|---|---|
| User utama | Petugas K3 di **pos**, laptop/monitor | Eskalasi cukup muncul di layar + bunyi alarm |
| Deployment MVP | **Full lokal** di laptop demo, LAN sendiri | Internet venue gak bisa diandalkan; bisa demo "internet dicabut, tetap jalan" |
| Deployment produk | Lokal per site + **sync log ke cloud** (roadmap) | Realtime tetap lokal, laporan multi-site di cloud |
| Fitur P0 | Live view + zona · Gambar/edit zona · Feed alert + eskalasi · Status helm + pairing | Semua kepake di skenario demo |
| Backend | **Node.js + Express + TypeScript** | Satu bahasa sama frontend, boilerplate minim buat 24 jam |
| Frontend | **React + Vite SPA** (TypeScript) | Gak butuh SSR; build statis di-serve Express |
| Realtime | **Lewat backend**: MQTT → Express → Socket.IO → browser | Browser gak pegang akses broker, gak bisa publish ke helm |
| Database | **SQLite (MVP) → PostgreSQL (produk)** lewat Prisma | Skema sama, tinggal ganti provider |
| Auth | **Login 1 akun** (petugas K3) | Role masuk roadmap |
| Live view | **MJPEG beranotasi dari CV, di-proxy Express** | CV udah gambar overlay; stream tetap di balik login |
| Sumber kebenaran zona | **DB backend → MQTT retained** `site/config/zones` | Ada histori perubahan; CV restart langsung dapat config terakhir |
| Packaging | **Docker Compose** (Mosquitto + backend), **CV native** | Satu perintah buat nyalain; CV gampang akses webcam/GPU |

## Tech stack

| Layer | Pilihan | Catatan |
|---|---|---|
| Frontend | React 18, Vite, TypeScript | SPA, build ke `dist/`, di-serve Express |
| UI | Tailwind CSS + shadcn/ui | **Usulan.** Komponen siap pakai (table, dialog, badge, toast) |
| Data fetching | TanStack Query | Cache + refetch REST |
| Realtime client | socket.io-client | Auto-reconnect |
| Editor zona | `<canvas>` di atas snapshot frame | **Usulan.** Klik titik poligon, drag vertex. Kalau ribet, pakai react-konva |
| Backend | Node 20 LTS, Express, TypeScript | Struktur: `routes/ services/ mqtt/ ws/ db/` |
| Validasi | zod | Validasi payload MQTT masuk + body REST |
| Realtime server | Socket.IO | Room per halaman (`live`, `helmets`) |
| MQTT client | mqtt.js | Subscribe + publish config zona |
| ORM / DB | Prisma + SQLite | `provider = "postgresql"` buat produk |
| Auth | express-session + bcrypt | Cookie httpOnly, akun di-seed dari env |
| Broker | Eclipse Mosquitto 2 | Password + ACL per user (backend, cv, tiap helm) |
| Runtime | Docker Compose | `mosquitto`, `backend` (+ volume DB). CV jalan native |

## Arsitektur

```
                         LAN site (router sendiri, tanpa internet)
┌───────────────────────────────────────────────────────────────────────────────┐
│                                                                               │
│  Helm ESP32-C3 ×N ──WiFi──► Mosquitto ◄──────────── CV server (Python, native)│
│     helm/{id}/event,status,      ▲   │   site/cv/event, tracks, health        │
│     telemetry                    │   │   ▲ helm/{id}/alert                    │
│                                  │   │   │ site/config/zones (retained)       │
│                                  │   ▼   │                                    │
│                        ┌─────────────────────────────┐   /stream (MJPEG)      │
│                        │ Backend Express (Docker)    │◄── /snapshot.jpg ──── CV│
│                        │  mqtt ingest → validasi zod │                        │
│                        │  → SQLite (Prisma)          │                        │
│                        │  → Socket.IO push           │                        │
│                        │  REST /api/*, proxy stream  │                        │
│                        │  serve SPA (dist/)          │                        │
│                        └──────────────┬──────────────┘                        │
│                                       │ HTTP + WebSocket                      │
│                                       ▼                                       │
│                          Browser di pos K3 (React SPA)                        │
└───────────────────────────────────────────────────────────────────────────────┘
                  ┊ roadmap: outbox → HTTPS → Cloud API + Postgres (multi-site)
```

**Prinsip:**
- **Alert ke helm gak lewat backend.** Jalur CV → Mosquitto → helm tetap jalan walau backend/dashboard mati. Dashboard cuma observer + pengatur config.
- **Backend satu-satunya pintu browser.** Browser gak punya kredensial broker. Cuma backend yang boleh publish `site/config/*`.
- **CV gak tahu nama orang.** CV cuma kenal nomor helm. Mapping helm → nama pekerja cuma ada di DB backend. Ini nyambung ke framing *melindungi, bukan mengawasi*.

## Alur data

| Alur | Jalur | Disimpan? |
|---|---|---|
| Event CV (`zone_enter`, `unidentified_in_zone`, ...) | MQTT → backend → DB + Socket.IO `event:new` | Ya |
| Eskalasi | Subset event CV / helm (`unidentified_in_zone`, `sos`, `fall`, `helmet_off_in_zone`, `camera_down`) → Socket.IO `escalation` → bunyi + banner | Ya, + status ditangani |
| Tracks 5 Hz | MQTT `site/cv/tracks` → Socket.IO `tracks` (cuma diteruskan) | **Tidak** |
| Health CV | MQTT retained `site/cv/health` → Socket.IO `health`; backend set `stale` kalau > 3 detik gak ada | Tidak (cuma state terakhir) |
| Status helm | `helm/+/status` (LWT), `helm/+/telemetry`, `helm/+/event` → update tabel `Helmet` → Socket.IO `helmet:update` | State terakhir + event penting |
| Zona | Simpan di UI → REST → DB + `ZoneRevision` → publish retained `site/config/zones` → CV reload | Ya, dengan histori |
| Video | CV `/stream` → proxy Express `/api/stream` → `<img>` | **Tidak pernah** |

## Model data (Prisma)

```prisma
model User        { id Int @id @default(autoincrement()); username String @unique; passwordHash String }

model Worker      { id Int @id @default(autoincrement()); name String; company String?; active Boolean @default(true)
                    pairings Pairing[] }

model Helmet      { id Int @id                     // = ArUco ID / nomor helm
                    label String?; online Boolean @default(false); worn Boolean?
                    batteryV Float?; rssi Int?; lastSeenAt DateTime?
                    pairings Pairing[]; events Event[] }

model Pairing     { id Int @id @default(autoincrement()); helmetId Int; workerId Int
                    startAt DateTime @default(now()); endAt DateTime?      // aktif kalau endAt null
                    helmet Helmet @relation(fields: [helmetId], references: [id])
                    worker Worker @relation(fields: [workerId], references: [id]) }

model Zone        { id String @id; name String; type String @default("static"); active Boolean @default(true)
                    polygon Json; authorizedIds Json @default("[]"); updatedAt DateTime @updatedAt
                    revisions ZoneRevision[] }

model ZoneRevision{ id Int @id @default(autoincrement()); zoneId String; snapshot Json; changedBy String; changedAt DateTime @default(now())
                    zone Zone @relation(fields: [zoneId], references: [id]) }

model Event       { id Int @id @default(autoincrement()); ts DateTime; type String; source String  // cv | helm | system
                    helmetId Int?; zoneId String?; aid String?; severity String @default("info") // info | warn | critical
                    payload Json; handledAt DateTime?; handledBy String?
                    helmet Helmet? @relation(fields: [helmetId], references: [id])
                    @@index([ts]) @@index([type]) }
```

Catatan:
- `Json` di SQLite disimpan sebagai string oleh Prisma. Aman di MVP, native di Postgres.
- Time-to-ACK dihitung dari `Event` (`zone_enter` dan `ack` dengan `aid` yang sama), gak perlu tabel terpisah.
- Nama pekerja di event diambil dari `Pairing` yang aktif saat `ts`, jadi histori tetap benar walau helm ganti pemilik.

## Kontrak

### MQTT yang dipakai backend
| Topic | Arah | Dipakai buat |
|---|---|---|
| `site/cv/event` | CV → backend | Feed, eskalasi, log |
| `site/cv/tracks` | CV → backend | "Siapa di zona" realtime |
| `site/cv/health` (retained) | CV → backend | Banner CV/kamera mati |
| `helm/+/event` | helm → backend | `ack`, `fall`, `sos`, `helmet_on/off`, `battery_low`, `battery_swap` |
| `helm/+/status` (retained, LWT) | helm → backend | Online / offline |
| `helm/+/telemetry` | helm → backend | Baterai, RSSI |
| `site/config/zones` (retained) | backend → CV | **Baru.** Array zona aktif, format sama dengan [[AI Design]] §5.8 |

### REST (`/api`, semua butuh session kecuali login)
| Method | Path | Fungsi |
|---|---|---|
| POST | `/auth/login`, `/auth/logout` | Session cookie |
| GET | `/me` | Cek login |
| GET | `/zones` · POST `/zones` · PUT `/zones/:id` · DELETE `/zones/:id` | CRUD zona → publish retained |
| GET | `/zones/:id/revisions` | Histori zona |
| GET | `/helmets` | Status semua helm + pekerja aktif |
| GET · POST | `/workers` | Daftar / tambah pekerja |
| POST | `/pairings` · PUT `/pairings/:id/end` | Pairing helm ↔ pekerja per shift |
| GET | `/events?from&to&type&helmetId` | Log + filter |
| POST | `/events/:id/handle` | Tandai eskalasi sudah ditangani |
| GET | `/stream` | Proxy MJPEG CV |
| GET | `/snapshot` | Proxy 1 frame JPEG buat editor zona |

### Socket.IO (server → browser)
`event:new` · `escalation` · `helmet:update` · `tracks` · `health` · `zones:update`

## Halaman

| Halaman | Isi |
|---|---|
| Login | 1 akun. Klik "Masuk" sekalian unlock audio (browser blokir autoplay suara sebelum ada interaksi) |
| **Live** (utama) | Video beranotasi · panel "di zona sekarang" (nomor helm + nama) · feed event · banner eskalasi merah + bunyi · bar health (fps, latency, kamera) |
| Zona | Snapshot kamera + canvas poligon · daftar zona (aktif/nonaktif) · histori perubahan |
| Helm & Pekerja | Kartu per helm: online, baterai, dipakai/tidak, event terakhir · pairing ke pekerja · tambah pekerja |
| Log | Tabel event + filter tanggal/tipe/helm. Export CSV (P1) |

## Non-functional

| Aspek | Target |
|---|---|
| Latency event → muncul di UI | < 1 detik (MQTT → Socket.IO lokal biasanya < 50 ms) |
| Offline | 100% jalan tanpa internet |
| Fail-safe | Dashboard/backend mati **gak ngaruh** ke alert helm. CV/helm mati → dashboard merah, bukan diam |
| Privasi | Video gak pernah disimpan. Tracks gak disimpan. Event log retensi 90 hari (configurable). Nama pekerja cuma di DB lokal |
| Keamanan | Session httpOnly, password bcrypt, Mosquitto pakai password + ACL (helm cuma boleh publish ke `helm/{id}/#` miliknya) |
| Recovery | Backend restart → state helm dibangun ulang dari pesan retained; zona dari DB → publish ulang |

## Roadmap (buat proposal)

| Fase | Isi |
|---|---|
| MVP (Hacking Day) | Semua P0 di atas, 1 site, 1 kamera, full lokal |
| Pilot | Role (petugas K3 / admin / manajer), laporan near-miss mingguan + export, notif ke HP (PWA push) |
| Multi-site | Outbox table → sync event ke Cloud API (Postgres) saat online; dashboard manajer lintas site; site box = docker compose yang sama di mini PC |
| Skala | Multi-kamera per site, heatmap near-miss, integrasi sistem HSE perusahaan / SSO |

## Rencana build Hacking Day (24 jam, web)

Kode web baru ditulis pas sesi final (aturan lomba). Sebelum itu cukup wireframe + dokumen ini.

| Checkpoint | Target commit |
|---|---|
| 0–6 jam | Scaffold Vite + Express + Prisma + compose Mosquitto. Login. MQTT ingest → DB. Socket.IO feed event mentah. Bisa jalan pakai **simulator** (script publish event palsu) sebelum CV/helm siap |
| 6–12 jam | Halaman Live: proxy stream, feed, panel "di zona", health bar. Halaman Helm: status realtime |
| 12–18 jam | Editor zona + publish retained ke CV. Pairing pekerja. Eskalasi + bunyi + tandai ditangani |
| 18–24 jam | Integrasi penuh dengan CV + helm asli, Log + filter, polish UI, latihan demo |

## Butuh koordinasi dengan AI / Hardware
- [x] CV subscribe `site/config/zones` (retained) dan reload zona dari situ. `GET/PUT /zones` di CV dihapus (udah disinkronin di [[AI Design]] §5.8, 1 Des)
- [x] CV tambah `GET /snapshot.jpg` (1 frame mentah tanpa anotasi) buat editor zona (udah di [[AI Design]] §5.8)
- [ ] Nama topic disepakati `helm/{id}/*` (lihat [[AI Design]] §13)
- [ ] Helm publish `helm/{id}/status` retained + LWT `offline`

## Keputusan terbuka
- [ ] UI kit: shadcn/ui + Tailwind (usulan) atau lainnya
- [ ] Editor zona: canvas polos atau react-konva
- [ ] Bunyi eskalasi: file audio sendiri (aset harus open source / public domain)
- [ ] Wireframe buat video preliminary: Figma atau langsung mockup HTML?
