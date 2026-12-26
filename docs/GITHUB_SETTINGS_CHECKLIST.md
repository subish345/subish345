# GitHub Profile Settings Checklist

Your live GitHub profile currently leaves **Bio, Location, Website, Email, and Social Links blank** (and your display name shows as `S P SUBISH`). Open **[github.com/settings/profile](https://github.com/settings/profile)** and copy-paste each field below—takes about 3 minutes and immediately boosts recruiter trust!

---

## 1. Copy-Paste Profile Fields

Check each box as you update it:

- [ ] **Profile Picture:** Upload your favorite ready-to-use avatar from `assets/`:
  - **Real Photo (recommended):** `assets/avatar-photo-framed-dark.png` (cyan→violet neon ring), `assets/avatar-photo-framed-light.png` (light-mode ring), or `assets/avatar-photo-raw.jpg` (clean original).
  - **Illustrated / Brand alternatives:** `assets/avatar-pixel-cyber.png` (pixel mascot) or `assets/avatar-monogram-dark.png` (`SPS` monogram; light variant `avatar-monogram-light.png`).

- [ ] **Name:**
  ```text
  S.P. Subish
  ```
  *(Matches your portfolio and the `SPS` monogram. Prefer `SUBISH.S.P` everywhere instead? Either works—just stay consistent across GitHub, LinkedIn, and your portfolio!)*

- [ ] **Bio** *(GitHub limit: **160 characters** — pick ONE option below)*:
  - **Option A — Balanced Recruiter (recommended, 148 chars):**
    ```text
    B.E. CSE student @ SXCCE · Building offline-first AI, Rust+Python tools, full-stack web & Android apps · Open to internships, junior roles & collabs
    ```
  - **Option B — Systems & Builder Focus (118 chars):**
    ```text
    Software & Systems Engineer in training · Python, TypeScript, React, Rust & Android · Practical offline-first software
    ```
  - **Option C — Ultra-Short & Punchy (98 chars):**
    ```text
    CS student building fast, offline-first software across Web, Desktop, Android & AI · Open to roles
    ```

- [ ] **Pronouns** *(optional)*:
  Leave blank / `Don't specify` or choose what you prefer—totally optional.

- [ ] **URL (Website):**
  ```text
  https://subish345.github.io/subish-portfolio/
  ```

- [ ] **Location:**
  ```text
  Kanyakumari, Tamil Nadu, India
  ```

- [ ] **Public email:**
  ```text
  spsubish27@gmail.com
  ```
  > You must first confirm this address under **[Settings → Emails](https://github.com/settings/emails)** before it appears in the Public email dropdown. Since it is already public on your portfolio, showing it makes recruiter outreach easy. *(Keep your phone number private—do NOT add it to GitHub.)*

- [ ] **Company** *(optional)*:
  ```text
  St. Xavier's Catholic College of Engineering (SXCCE)
  ```
  *(Or leave blank if you prefer keeping it strictly in your bio/README.)*

- [ ] **Social accounts** *(up to 4 slots)*:
  - Slot 1 (LinkedIn):
    ```text
    https://www.linkedin.com/in/s-p-subish
    ```
  - Slot 2 (Portfolio or future X/Twitter):
    Leave blank until you have an X/Twitter account you actively maintain—no dead links!

- [ ] Click **Update profile** at the bottom!

---

## 2. Custom Status (Right Under Your Avatar)

Click your avatar (top right) → **Set status**:

- **Best for job hunting (recommended):**
  - Emoji: `💼` (or `🚀`)
  - Message: `Open to internships, junior dev roles & collaborations`
  - Uncheck **Busy** (keep yourself looking approachable!)
  - Clear status: `Never`
- **Alternative while shipping projects:**
  - Emoji: `⚡`
  - Message: `Building offline-first AI, Rust+Python & cross-platform apps`
- **Alternative during hackathons / exams:**
  - Emoji: `🛠️`
  - Message: `Shipping code & exploring Rust, Android & applied AI`

---

## 3. Useful Profile Visibility Toggles

Still in **[github.com/settings/profile](https://github.com/settings/profile)** → scroll down to **Contributions & activity**:

- [ ] **Include private contributions on my profile** — *Optional, recommended!* Shows green squares for active private repos (like `PauseLatch`) **without** revealing any repo names, code, or secrets.
- [ ] **Show Achievements on my profile** — Keep **checked** once you unlock badges!

*(Tip: Also check `Settings → Appearance` and view your profile in both **Dark default** and **Light default** to see your dual-mode SVGs switch smoothly.)*

---

## 4. Achievements Badges You Can Unlock Realistically

Achievements appear automatically in your left sidebar when you hit real milestones. Focus on genuine workflows—never spam empty repos just to farm badges!

| Badge | How to Unlock Naturally | Realistic Tip for You |
| --- | --- | --- |
| **Pull Shark** *(x1 = 2 PRs, x2 = 16 PRs)* | Merge pull requests ("PRs" — requests to merge a branch into `main`). | When adding a feature to `Astra`, `smartmart-pos`, or `NovaShare`, put it on a branch, open a PR, check your diff, and merge it! |
| **Quickdraw** | Close an issue or PR within **5 minutes** of opening it. | Happens naturally when you spot and fix a tiny README typo via a quick PR or close an issue right after fixing it. |
| **YOLO** | Merge a PR without a code review. | Unlocks automatically on your first self-merged PR on a solo repo. |
| **Pair Extraordinaire** | Merge a PR that includes a co-authored commit. | When coding with a teammate (e.g., SIH / Team Zetta Warriors), add `Co-authored-by: Name <email>` at the bottom of the commit message before merging the PR. |
| **Galaxy Brain** | Have your answer accepted in **GitHub Discussions** *(2 answers = first tier)*. | Help beginners in Discussions of open-source tools you genuinely use (Python, FastAPI, Tauri, Rust, Streamlit, etc.). |
| **Starstruck** | Reach **16+ stars** on one public repository. | Polish READMEs using [PROJECT_README_TEMPLATE.md](../templates/PROJECT_README_TEMPLATE.md), add 1280×640 social previews, fill in descriptions/topics, and share demos honestly on LinkedIn or relevant communities! |

> **Heads-up:** Historical badges like **Arctic Code Vault Contributor** and **Mars 2020 Helicopter Contributor** were one-time events and can no longer be earned.

---

## 5. Organization Badges Tips

When you belong to a GitHub Organization (for example, a college coding club, a hackathon team org like *Team Zetta Warriors*, or an open-source org you contribute to), its tiny logo can show up under **Organizations** on your profile:

1. Go to the org's **People** tab → find your name.
2. Switch visibility from **Private** to **Public** (org logos only appear on your profile when set to Public).
3. Only make orgs public that look professional and active!

---

## 6. Contribution Graph Hygiene Tips

Those green squares only count when GitHub can link your commits to your account!

1. **Verify your local Git email (most common missing-squares bug!):**
   ```bash
   git config --global user.email
   ```
   Make sure the email it prints is **listed and verified** under **[Settings → Emails](https://github.com/settings/emails)** (for example, `spsubish27@gmail.com` or your GitHub `noreply` email).
2. **Commit small, honest chunks as you build.** Frequent logical commits (`feat:`, `fix:`, `docs:`) tell a real engineering story—avoid giant "final upload" commits and never use fake commit-generator scripts (recruiters spot them instantly!).
3. **Keep `main` clean with branches + PRs.** Even on solo projects, opening short PRs gives you a readable history *and* unlocks Pull Shark naturally.
4. **Use clear commit messages.** A recruiter scanning your repo should understand what changed without opening every diff (e.g., `fix: handle GST rounding on thermal invoice` instead of `update`).
5. **Pin your strongest work & archive abandoned experiments.** Your profile shouldn't look cluttered—keep your best 6 projects pinned using [PINNED_REPOS_BLUEPRINT.md](./PINNED_REPOS_BLUEPRINT.md).
