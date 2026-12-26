# Pinned Repositories Blueprint (Top 6 Slots)

GitHub lets you **pin up to 6 repositories** directly below your profile README. Because recruiters often spend less than 30 seconds scanning a profile, those 6 cards should tell a sharp, well-rounded story: *strongest flagship builds on top, diverse engineering fundamentals below.*

---

## 1. Recommended 6 Pinned Slots (Matching Your Portfolio)

| Slot | Repo | Display Title | Core Stack | Why Recruiters Care |
| :---: | --- | --- | --- | --- |
| **1** | [`Astra`](https://github.com/subish345/Astra) | **Astra (ORBITA)** | Python · MediaPipe · ONNX · PySide6 · SQLite | **Top flagship.** Offline edge-AI ground demo for microgravity protocol checks (`SIH26174` · Team Zetta Warriors) with audit trail & tags (`v1.1.0`, `v1.0.0-RC1-frozen`). *(Note: repo docs report P50 9.2 ms latency & 247/247 tests; ground demo, not flight-qualified.)* |
| **2** | [`smartmart-pos`](https://github.com/subish345/smartmart-pos) | **SmartMart POS** | React 19 · TypeScript · Tailwind v4 · Supabase · Tauri 2 | **Full-stack product proof.** Multi-branch Indian retail POS & inventory app with PostgreSQL RLS tenant isolation, CGST/SGST/IGST billing, 80mm thermal & A4 invoices, and demo mode. |
| **3** | [`security_vision_ai`](https://github.com/subish345/security_vision_ai) | **Pramman** | Python · Rust (PyO3) · YOLO11s · ByteTrack · FastAPI | **Performance engineering proof.** Moves per-frame geometry/state logic into compiled Rust while running CUDA FP16 vision pipelines. *(Repo README self-reports ~0.018 ms/frame / ~85× speedup vs Python.)* |
| **4** | [`customer_churning_project`](https://github.com/subish345/customer_churning_project) | **ChurnSight** | Python · Streamlit · XGBoost · SHAP · Plotly | **Explainable ML proof.** 6-page interactive telco churn app comparing 5 classifiers with SHAP waterfall explanations instead of black-box predictions. |
| **5** | [`insurance_policy_management_system`](https://github.com/subish345/insurance_policy_management_system) | **OmniShield** | Core Java · JDBC · MariaDB · Docker / Podman | **Core CS & backend fundamentals.** 3-tier containerized system built with zero backend frameworks (JDK `HttpServer` + raw SQL/JDBC + Compose packaging). |
| **6** | [`whatsapp_message_notifier`](https://github.com/subish345/whatsapp_message_notifier) | **WhatsApp Message Notifier** | Python · EasyOCR · Whisper · pandas · NumPy | **Multimodal AI & safety proof.** Routes text, screenshots, and voice notes into `notify`/`digest`/`mute` with 5-layer heuristic scam & prompt-injection checks. |

### Ordering Rationale
- **Row 1 (Slots 1–3) = Your "Wow" Trio:** Offline Edge AI + Real-World Full-Stack SaaS + Python→Rust Systems Speed. Immediately signals you build serious, practical software—not just toy tutorials.
- **Row 2 (Slots 4–6) = Engineering Breadth:** Applied ML interpretability + Core Java/SQL/Docker + Multimodal AI safety guardrails.

### How to Pin & Reorder on GitHub
1. Visit **[github.com/subish345](https://github.com/subish345)**.
2. Above the repository list, click **Customize your pins**.
3. Check the 6 repositories listed above (search if needed).
4. Drag the **`⋮⋮`** handle on the left of each repo name to put them in the exact order `1 → 6`.
5. Click **Save pins**.

---

## 2. Optional Swap: `NovaShare` (`v0.1.1`) or `nova-rust` (`v0.4.2`)?

You have two newer public Rust repositories that are **not** in your portfolio's top 6 yet—and both already have real GitHub Releases!

| Candidate Repo | Latest Release | Stack | Trade-off |
| --- | --- | --- | --- |
| [`NovaShare`](https://github.com/subish345/NovaShare) | **`v0.1.1`** *(Dec 2026)* | Rust · Tauri 2 · Kotlin (Linux, Windows, Android) | Cross-platform local-network file sharing MVP—awesome **original** systems + desktop/Android build! |
| [`nova-rust`](https://github.com/subish345/nova-rust) | **`v0.4.2`** *(Dec 2026)* | Rust (Android, Linux, Windows, macOS, GPL-3.0) | Actively shipped cross-platform music player with offline playlists & Listen Together—shows real release discipline! |
| [`nova`](https://github.com/subish345/nova) | Kotlin/KMP *(Dec 2026)* | Kotlin · KMP · Go (GPL-3.0) | Fork/derivative of Niko Music—keep unpinned so recruiters always see your *original* builds first. |

**Should you swap them in?**
- **Applying for AI / ML / Full-Stack internships?** Keep the default 6 above (`Astra` through `whatsapp_message_notifier`) so your portfolio and GitHub match 1-to-1.
- **Applying for Rust / Systems / Desktop / Cross-Platform roles?** Swap **`NovaShare`** into Slot 5 (replacing `insurance_policy_management_system`) and/or **`nova-rust`** into Slot 6 (replacing `whatsapp_message_notifier`). Then add them to your portfolio site too so both stay in sync!

---

## 3. Important Notes About `PauseLatch` & Monogram Choice

### `PauseLatch` (Private Source)
- Your main source repository `subish345/PauseLatch` is **private** (returns `404` to visitors).
- **`subish345/PauseLatch-Releases`** is public, currently **README-only** with **0 published APK releases**.
- **Recommendation:** Do **not** pin `PauseLatch-Releases` right now. Wait until you upload a working `.apk` release (and keep it linked gently inside your portfolio rather than occupying a precious pinned slot!).

### `SPS` vs `SSP` Monogram
- **`SPS`** (used in `assets/avatar-monogram-dark.svg/png` & `light.svg/png`) matches **`S.P. Subish`** (your portfolio) and **`S P SUBISH`** (your live GitHub profile).
- **`SSP`** matches **`SUBISH.S.P`** (the order you typed in your prompt).
- **Recommendation:** Stick with **`SPS` + `S.P. Subish`** across GitHub, LinkedIn, and your resume so recruiters never wonder if two different profiles belong to the same person. (If you ever strongly prefer `SUBISH.S.P` everywhere, update your portfolio + GitHub Name together and tweak the 3 letters in the monogram SVG.)

---

## 4. Export & Upload Social Preview Images (1280×640)

Whenever someone pastes a GitHub repo link on LinkedIn, Discord, WhatsApp, or X, GitHub displays that repo's **Social preview** card. Right now, none of your repos have one—so let's fix that using **`assets/repo-social-preview-template.svg`**!

> **Important:** GitHub only accepts **PNG, JPG, or GIF** (under **1 MB**, ideal size **`1280×640`**) for Social previews—it does **not** accept `.svg` uploads directly.

### Step A: Customize Text for a Repo
1. Make a temporary copy of `assets/repo-social-preview-template.svg` (keep the original template clean!).
2. Open the copy in any text editor (VS Code, Notepad, etc.) and replace the placeholder `<text>` lines:
   - `PROJECT NAME`
   - `One-line recruiter summary`
   - `TECH STACK BADGES`
   - `github.com/subish345/<repo>`

Quick copy-paste text for your 6 pinned repos:

| Repo | Title | One-Line Summary | Tech Line |
| --- | --- | --- | --- |
| `Astra` | `ASTRA (ORBITA)` | `Offline edge-AI ground demo for microgravity protocol checks` | `Python · MediaPipe · ONNX · PySide6 · SQLite` |
| `smartmart-pos` | `SmartMart POS` | `Multi-branch Indian retail POS & GST billing for web & desktop` | `React 19 · TypeScript · Supabase · Tauri 2` |
| `security_vision_ai` | `Pramman` | `Hybrid Python + Rust video compliance & PPE monitoring` | `Python · Rust (PyO3) · YOLO11s · ByteTrack · FastAPI` |
| `customer_churning_project` | `ChurnSight` | `6-page explainable telco customer churn ML dashboard` | `Python · Streamlit · XGBoost · SHAP · Plotly` |
| `insurance_policy_management_system` | `OmniShield` | `Containerized 3-tier insurance app with zero backend frameworks` | `Core Java · JDBC · MariaDB · Docker / Podman` |
| `whatsapp_message_notifier` | `WA Message Router` | `Multimodal message router with 5-layer heuristic guardrails` | `Python · EasyOCR · Whisper · pandas · NumPy` |

### Step B: Export SVG → 1280×640 PNG
Pick whichever tool you already have installed on Linux:

- **Option 1 — `rsvg-convert` (fast CLI):**
  ```bash
  rsvg-convert -w 1280 -h 640 astra-preview.svg -o astra-preview.png
  ```
- **Option 2 — Inkscape (CLI or GUI):**
  ```bash
  inkscape astra-preview.svg --export-type=png --export-width=1280 --export-height=640 --export-filename=astra-preview.png
  ```
  *(Or open in Inkscape → `File → Export…` → Width `1280`, Height `640` → Export PNG.)*
- **Option 3 — No CLI tools? Use a browser / Photopea / Figma:**
  Open the SVG in Chrome/Firefox or [photopea.com](https://www.photopea.com/), set canvas to `1280 × 640`, and export as PNG.

Verify the file is **< 1 MB** (it should easily be ~50–180 KB).

### Step C: Upload to Each GitHub Repo
1. Open the repo (e.g., **[github.com/subish345/Astra](https://github.com/subish345/Astra)**).
2. Click the **Settings** tab.
3. Under **General**, scroll to **Social preview**.
4. Click **Edit** → **Upload an image…** → choose your `1280×640` PNG.
5. Repeat for the other 5 pinned repos (takes ~1 minute per repo!).

*(Tip: Don't commit the temporary `.png` previews inside your `github-profile` repo unless you want to keep backups in a separate folder.)*
