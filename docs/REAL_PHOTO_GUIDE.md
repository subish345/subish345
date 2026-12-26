# Real Photo Avatar Guide

A clear, friendly real headshot is often the **highest-trust choice** for recruiters, internship reviewers, and hackathon organizers—while a stylized pixel-cyber mascot or monogram stands out for indie/developer identity. This guide covers your ready-to-upload framed avatars plus lighting, framing, and subtle rim-light tips if you ever reshoot or tweak them.

---

## 1. Ready-to-Upload Photo Avatars (Prepared from Your Portrait)

You provided your square portrait directly, and we prepared **3 ready-to-upload avatar files** in `assets/` (leaving your portfolio's original `src/assets/headshot.jpg` untouched):

| File | Style | Best When |
| --- | --- | --- |
| **`assets/avatar-photo-framed-dark.png`** *(1024×1024 PNG)* | Portrait with subtle Electric Cyan `#22D3EE` → Violet `#A855F7` ring on `#0D1117` | Default recommendation — matches GitHub Dark Mode & your banner |
| **`assets/avatar-photo-framed-light.png`** *(1024×1024 PNG)* | Matching portrait with crisp `#0891B2` → `#7C3AED` ring on `#FFFFFF` | Great if you prefer GitHub Light Mode |
| **`assets/avatar-photo-raw.jpg`** *(clean original copy)* | Unframed natural square portrait | Cleanest match with LinkedIn & your portfolio |

> **Keep `README.md` clean:** You do **not** need to embed your personal photo inside `README.md` unless you want to—GitHub already displays your uploaded avatar prominently in the left sidebar next to your bio.

---

## 2. Portfolio Headshot Inspection (Reference)

Original portfolio file inspected read-only: `/home/subish-loq/Developement/subish-portfolio/src/assets/headshot.jpg`

| Property | Measured Value | GitHub Avatar Check |
| --- | --- | --- |
| **Format** | JPEG (baseline, 8-bit RGB, 3 channels) | ✅ Supported (PNG, JPG, GIF accepted) |
| **Dimensions** | **`1254 × 1254 px`** | ✅ Crisp retina resolution (GitHub recommends ≥ 500×500) |
| **Aspect ratio** | **`1.0` (1:1 square)** | ✅ Perfect square—zero stretching |
| **File size** | **`148,171 bytes` (`~145 KB`)** | ✅ Well under GitHub's 1 MB avatar limit |
| **Portfolio file modified?** | **No** | Original stays untouched inside `subish-portfolio/` |

### Visual Quality Assessment
- **Framing:** Well-centered head-and-shoulders portrait with comfortable breathing room above your hair and shoulders running cleanly to the bottom edge. Your eyes sit near the natural upper-middle focal line—already well suited for a circle!
- **Lighting & clarity:** Sharp focus on your face and eyes, soft diffused lighting with no harsh shadows, and minimal glare on your glasses.
- **Expression & outfit:** Approachable slight smile and warm yellow textured collared shirt—stands out cleanly and warmly against both GitHub **Dark (`#0D1117`)** and **Light (`#FFFFFF`)** backgrounds.
- **Background:** Smoothly blurred light grey-blue neutral backdrop—zero clutter competing with your face.

**Verdict:** Your existing `headshot.jpg` is **ready to upload directly to GitHub right now**—no reshoot required!

---

## 3. Which Avatar Should You Choose?

| Avatar Choice | Pros | Best When |
| --- | --- | --- |
| **Real Photo** (`avatar-photo-framed-dark.png` / `light.png` / `raw.jpg`) | Builds instant human trust; matches LinkedIn & your portfolio seamlessly | Actively applying for internships, junior dev roles, and freelance clients *(strongest recruiter pick!)* |
| **Pixel Cyber Mascot** (`assets/avatar-pixel-cyber.png`) | Memorable, fun, matches the cyan/violet dark banner aesthetic immediately | You prefer extra privacy or want a cohesive indie/gamer-dev brand |
| **SPS Monogram** (`assets/avatar-monogram-dark.png` / `light.png`) | Minimal, timeless, crisp even at tiny `20×20` comment icons | You want an abstract studio/brand mark with zero face photo |

> **Pro tip:** You can always switch in 10 seconds! Many students use their **real photo** during internship/placement season, matching LinkedIn + portfolio for instant recognition.

---

## 4. Circular-Crop Safe Zone & Framing Tips

GitHub crops every square avatar into a **circle**, cutting off the four outer corners (~21.5% of the image area!). Remember this if you ever retake or edit your photo:

```text
+-----------------------------------+
|  (cut)        margin       (cut)  |
|        .-''''''''''''''-.         |
|     .'   top headroom     '.      |
|    /      .---------.       \     |
|   |      (  eyes ~   )       |    |  <-- Eyes at ~38–45% from top
|   |       \ 40% H   /        |    |
|   |     shoulders inside     |    |  <-- Keep ears & glasses well inside
|    \      safe circle       /     |
|     '.                    .'      |
|        '-..............-'         |
|  (cut)                     (cut)  |
+-----------------------------------+
```

- Keep the center of your **eyes around 38–45%** from the top edge.
- Leave **at least 10–12% padding** above the top of your hair so the circle never clips your head.
- Keep your head **facing slightly angled or straight on** so your glasses and ears stay balanced inside the circle.
- Avoid putting text, logos, or badges near the corners—they get cropped away.

---

## 5. Lighting & Background Tips (If You Ever Reshoot)

- **Window light wins:** Stand facing a bright window (overcast daylight is ideal) so your face is evenly lit without harsh overhead shadows under your eyes or glasses.
- **Avoid glasses glare:** Angle your face or glasses ~10–15° away from direct windows, lamps, or bright monitors.
- **Clean, calm background:** A plain wall or blurred outdoor/indoor backdrop (`Portrait` mode on your phone works well) keeps focus on you. Watch for light poles, door frames, or bright signs cutting behind your head.
- **High contrast against Dark Slate (`#0D1117`):** Medium-to-bright shirts (like your yellow shirt in `headshot.jpg`) or a soft rim of light prevent dark hair/shoulders from disappearing into GitHub Dark Mode.

---

## 6. Optional: Subtle Electric Cyan + Violet Neon Rim-Light Guide

Want your real headshot to blend naturally with your profile banner's **Electric Cyan (`#22D3EE`) + Violet Neon (`#A855F7`)** theme *without* looking over-edited or unprofessional? Keep it **subtle**—think studio edge light, not heavy cyberpunk filter!

### Option A — Real Lights (During a Shoot)
1. Use soft white **key light** (a window or desk lamp) in front of you so your **skin tones stay natural**.
2. Place two dim colored lights (RGB desk bulbs, phone screens, or tablets) behind you and slightly to the sides—at **~15–25% brightness**:
   - **Left rim:** Electric Cyan (`#22D3EE`)
   - **Right rim:** Violet Neon (`#A855F7`)
3. Move 1–2 meters away from your background wall so it stays softly dark and blurry.

### Option B — Gentle Edit on Your Existing `headshot.jpg` (Photopea / GIMP)
No reshoot needed! Free browser tool **[photopea.com](https://www.photopea.com/)** or Linux **GIMP**:
1. Open a **copy** of `headshot.jpg` (keep the original untouched!).
2. Keep it **`1254 × 1254`** (or resize to **`1024 × 1024`**).
3. *Optional backdrop darkening:* Select the subject (`Select → Subject`), gently darken only the **background** layer toward cool slate (`#131A26`)—don't make it pure black so hair edges stay natural.
4. *Subtle rim glow:* Add a new layer above your portrait set to **`Screen`** or **`Color Dodge`** blend mode at **`15–25%` opacity**. With a large soft brush (`0%` hardness):
   - Paint a thin whisper of **Cyan (`#22D3EE`)** along the **left edge** of hair, jaw, and shoulder.
   - Paint a thin whisper of **Violet (`#A855F7`)** along the **right edge** of hair and shoulder.
5. *Optional ring border:* Add a crisp thin **`18–24 px` circular ring** right inside the crop edge with a gradient from `#22D3EE` → `#A855F7`. *(Keep it sleek—don't block your face!)*
6. **Sanity check:** Zoom out until the preview is tiny (`48×48 px`, like a GitHub commit comment). If your face looks natural and instantly recognizable, you nailed it! Export as PNG or high-quality JPG (< 1 MB).
