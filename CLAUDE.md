# HelpMet — Hackvidia (Arkavidia 11.0)

Context for Claude Code. This folder holds the team's entry for **Hackvidia, Arkavidia 11.0** (HMIF ITB), an AI hackathon themed *Human-Centered Engineering in the AI Era*.

The Obsidian vault lives in `HelpMet/`. Reference notes are in `HelpMet/Context/`:
- `Hackvidia Guidebook.md` — competition rules, deliverables, scoring, timeline
- `Ide dan Keputusan.md` — the idea, locked decisions, and earlier candidate ideas
- `Data Skrining Pendengaran Bayi.md` — research bank from an earlier candidate idea (infant hearing screening); not the current direction

Tech design notes (explanations of the tech, not code) are in `HelpMet/Ideation/`: `Hardware Design.md`, `AI Design.md`, `Web Stack.md`.

Architecture audits live in `HelpMet/Audit/`: `Audit Index.md` lists them; each audit is `Audit NN - <scope>.md` with findings as checklists (🔴/🟠/🟡). Re-check open findings from earlier audits when doing a new one.

## Project structure
- `HelpMet/` — Obsidian vault (context + ideation notes)
- `hardware/` — helmet firmware & physical design
- `ai/` — CCTV computer vision
- `web/` — K3 officer dashboard (React + Vite / Express + Socket.IO / Prisma + SQLite, see `Web Stack.md`)

## Owner
Tam (CS student at Binus). Communicates casually in Indonesian-English mix, prefers direct, informal replies. He's the team's hardware / signal-processing person.

## The idea: K3 smart helmet (HelpMet)
- **Problem:** work safety (K3) in construction (warehousing = roadmap expansion) — workers walking into unsafe areas.
- **Subtheme:** AI for Health & Wellbeing. Framing: *protect* workers, not surveil them. No violation images are stored.
- **System:** dedicated zone cameras (3–4 m; existing CCTV optional, escalation only) + computer vision (open-source model yihong1120/Construction-Hazard-Detection) detects hazards — drawn zones, safety-cone areas, heavy machinery, vehicles — and alerts when a worker is inside one; the alert goes to that worker's smart helmet. People without a hard hat are escalated to the K3 officer. Source of truth for proposal decisions: `HelpMet/Proposal/PRD Proposal.md`; for product spec + interface contract: `HelpMet/PRD Produk.md`.
- **Worker identification:** ArUco marker (helmet number) + tracking. IMU matching left for later.
- **Helmet alert:** a single vibration pattern (3 s on zone entry, then 1 s every 10 s while still inside).
- **Business model:** rent complete HelpMet-owned helmets per helmet per month + per-site install fee.
- **Core helmet features (locked):** vibrate, impact detection, detect whether the helmet is being worn.
- **Power:** hot-swappable ~500 mAh battery pack. Supercap dropped (pack swap might reboot the helmet).
- **Form factor:** pod as small as possible; the pack forms the pod's outer layer; button pressed from the back.

## Key deadlines
- **6 Dec 2026, 23:59 WIB** — preliminary submission (Lean Canvas, Proposal, Video, Surat Orisinalitas). No extensions.
- 16 Jan 2027 — finalists announced
- 29–31 Jan 2027 — final (24h Hacking Day + pitching, offline at ITB)

## Rules that affect code
- **Final Hacking Day: the functional product must be built only during the session.** Pre-built progress isn't allowed. Anything coded before the final counts as exploration/prototyping for the proposal and must not be carried in as finished work.
- Finalists invite the committee's GitHub account to the repo at the start; checkpoints every 6h via commit history, so commit often.
- Third-party AI APIs/models are allowed; assets must be open-source or public domain. No need to train from scratch.
