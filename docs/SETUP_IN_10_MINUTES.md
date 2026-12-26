# Setup Your GitHub Profile in 10 Minutes

Welcome! If you've never set up a special GitHub profile before—or if `git` commands still feel unfamiliar—this guide walks you through **every single click and command** with zero guesswork.

By the end, visiting **[github.com/subish345](https://github.com/subish345)** will display your custom animated hero banner, featured projects, tech stack, and expandable **Arcade Mode** stats & contribution snake.

---

## Before You Start: Why `subish345` (No Dots)?

GitHub usernames **cannot contain dots** (`.`): only letters, numbers, and single hyphens (`-`). Even though you wrote `SUBISH.S.P` and your portfolio shows `S.P. Subish`, your real GitHub handle is **`subish345`**.

- Your **username** (in URLs): `subish345`
- Your **display name** (shown in bold on your profile): `S.P. Subish` (you'll polish this in [GITHUB_SETTINGS_CHECKLIST.md](./GITHUB_SETTINGS_CHECKLIST.md))

---

## Step 1: Create the Special `subish345/subish345` Repository *(2 minutes)*

A **repository** (or "repo") is just a project folder stored on GitHub. When you create a **public** repo with the **exact same name as your username**, GitHub treats its `README.md` file as your profile's front page!

1. Log in to GitHub as **`subish345`**.
2. Click the **`+`** icon in the top-right corner → **New repository**.
3. Under **Repository name**, type exactly:
   ```text
   subish345
   ```
   > You should see a green box saying: *"subish345/subish345 is a special ✨ repository that you can use to add a README.md to your GitHub profile."*
4. Select **Public** *(important: Private repos do NOT show on your profile!).*
5. **Leave everything unchecked** under initialization (`Add a README file`, `.gitignore`, `license`). Leaving the repo empty avoids conflicts when we upload this folder in Step 3.
6. Click **Create repository**.

Keep that browser tab open—you'll see your repo URL: `https://github.com/subish345/subish345`.

---

## Step 2: Pick & Upload Your Avatar *(1 minute)*

Your avatar is the circular profile picture shown beside your name on GitHub. Pick whichever style fits your goal best:

| Option | File / Source | Best For |
| --- | --- | --- |
| **Real Photo + Neon Ring (Dark)** *(Recommended)* | `assets/avatar-photo-framed-dark.png` | Highest recruiter trust *plus* a subtle Electric Cyan→Violet ring matching your Dark theme |
| **Real Photo + Ring (Light)** | `assets/avatar-photo-framed-light.png` | Same real portrait framed with a crisp `#0891B2`→`#7C3AED` ring on a `#FFFFFF` edge |
| **Real Photo (Clean Original)** | `assets/avatar-photo-raw.jpg` | Natural portrait with no border ring (matches LinkedIn & your portfolio directly) |
| **Pixel Cyber Mascot** | `assets/avatar-pixel-cyber.png` | Friendly, memorable developer identity matching the Dark cyan/violet banner |
| **SPS Monogram (Dark)** | `assets/avatar-monogram-dark.png` | Clean, minimal tech brand (`SPS` + `>_` terminal cue) on dark slate |
| **SPS Monogram (Light)** | `assets/avatar-monogram-light.png` | Same minimal brand if you prefer a bright white circle |

> Note: GitHub requires **PNG, JPG, or GIF** for profile pictures (not `.svg`). All 6 options above are ready to upload directly! *(See [REAL_PHOTO_GUIDE.md](./REAL_PHOTO_GUIDE.md) for framing & lighting tips.)*

**How to upload it:**
1. Open **[github.com/settings/profile](https://github.com/settings/profile)**.
2. Next to **Profile picture**, click **Edit** → **Upload a photo…**.
3. Select your chosen file from `github-profile/assets/` (for example, `avatar-photo-framed-dark.png`).
4. Adjust the circle crop so the center stays balanced → click **Set new profile picture**.

> **Optional privacy note:** If you don't want your photo files stored inside the public `subish345/subish345` repo (since GitHub already hosts your avatar separately once uploaded), you can add `assets/avatar-photo-*` to `.gitignore` before Step 3!

---

## Step 3: Push This Folder to GitHub *(3 minutes)*

**Git** is the tool that tracks files and uploads ("pushes") them to GitHub. First, decide whether to include the local preview helper (`preview.html`):

- **Simple option (totally fine!):** Upload everything in this folder. Only `README.md` renders on your profile page—`docs/`, `templates/`, and `preview.html` sit quietly inside the repo.
- **Extra-clean option (recommended):** Tell Git to skip `preview.html` so visitors browsing the `subish345/subish345` repo see only clean profile files, assets, workflows, and docs. Just create a `.gitignore` file (shown below) before committing!

Open a terminal inside your `github-profile` folder and run these commands one block at a time:

```bash
cd /home/subish-loq/Developement/github-profile

# Optional: hide the local-only preview page from the public repo
echo "preview.html" > .gitignore

# Start Git in this folder using "main" as the default branch
git init -b main

# Stage all files (respecting .gitignore) and save a snapshot ("commit")
git add .
git commit -m "feat: set up GitHub profile README, assets, and workflows"

# Link this folder to your special GitHub repo and upload ("push")
git remote add origin https://github.com/subish345/subish345.git
git push -u origin main
```

> **What if you also want to hide `docs/` and `templates/` from the public repo?**
> You can list them on separate lines inside `.gitignore`:
> ```text
> preview.html
> docs/
> templates/
> ```
> Or push them to a separate branch (`git checkout -b setup-guides`) later. Don't worry—leaving `docs/` and `templates/` on `main` does **not** clutter your actual profile page, and having your setup notes backed up online is handy!

> **Asked for a username/password on `git push`?**
> GitHub no longer accepts your normal account password in the terminal. The easiest beginner fix is installing/using GitHub CLI (`gh auth login`), which opens your browser to sign in safely. Alternatively, create a **Personal Access Token (classic)** under *Settings → Developer settings → Personal access tokens* with the `repo` and `workflow` checkboxes ticked, and paste that token when Git asks for a password.

---

## Step 4: Turn On GitHub Actions Write Permissions *(1 minute)*

**GitHub Actions** are tiny automated robots that run inside your repo on a schedule. Ours run two jobs:
- `snake.yml` → redraws your animated contribution snake (`github-snake-dark.svg` & `github-snake-light.svg`)
- `stats.yml` → refreshes your live stats, languages, streak, activity, and quote SVGs

By default, GitHub gives those robots **read-only** access—so they can't save the newly drawn SVG images back into your repo unless you turn on write permission!

1. Open **[github.com/subish345/subish345/settings/actions](https://github.com/subish345/subish345/settings/actions)**.
2. Scroll down to **Workflow permissions**.
3. Select **Read and write permissions**.
4. Click **Save**.

---

## Step 5: Run Both Workflows Once Manually *(2 minutes)*

Normally they run automatically every day, so let's trigger them once right now so your live snake and fresh stats appear immediately (replacing the initial Day-1 preview snake).

1. Go to **[github.com/subish345/subish345/actions](https://github.com/subish345/subish345/actions)**.
2. If GitHub shows a green button saying **"I understand my workflows, go ahead and enable them"**, click it.
3. On the left sidebar, click the **Snake** workflow (`snake.yml`).
4. Click **Run workflow** (gray dropdown button on the right) → make sure branch is `main` → click the green **Run workflow** button.
5. Now click the **Stats** workflow (`stats.yml`) on the left → click **Run workflow** → green **Run workflow** button.
6. Refresh the page after ~30–60 seconds. Wait for both runs to show a **green checkmark (✅)**.

---

## Step 6: Check Your Live Profile! *(1 minute)*

1. Visit **[github.com/subish345](https://github.com/subish345)**.
2. Press **`Ctrl + Shift + R`** (or `Cmd + Shift + R` on Mac) to bypass browser caching and load the newest SVGs.
3. Check:
   - Your hero banner appears cleanly at the top (try switching GitHub between **Dark** and **Light** theme under *Settings → Appearance*!).
   - Your 6 featured projects and grouped tech stack look crisp.
   - Click **`🎮 Open Arcade Mode`** to verify your stats, languages, streak, activity, quote, trophies, and freshly generated snake all load cleanly.

🎉 **You're live!** Next, spend 5 minutes polishing your profile fields, pins, and repo descriptions:
- [GITHUB_SETTINGS_CHECKLIST.md](./GITHUB_SETTINGS_CHECKLIST.md) — bio, links, status, achievements
- [PINNED_REPOS_BLUEPRINT.md](./PINNED_REPOS_BLUEPRINT.md) — pin & reorder your top 6 repos + social previews
- [../templates/REPO_METADATA_CHEATSHEET.md](../templates/REPO_METADATA_CHEATSHEET.md) — copy-paste descriptions & tags for all 15 repos

---

## Troubleshooting Common Beginner Errors

| Problem | Why It Happens | Quick Fix |
| --- | --- | --- |
| **`github.com/subish345/subish345` shows 404** | The repo hasn't been created yet, has a typo, or is set to **Private**. | Re-check Step 1: exact spelling `subish345`, visibility **Public**. |
| **Profile shows `SUBISH.S.P` error when naming the repo** | GitHub usernames cannot contain dots (`.`). | Always use `subish345` (no dots) for the repo name; put `S.P. Subish` in your **Name** setting instead. |
| **Workflow fails with `403` / `Permission denied to github-actions[bot]`** | Workflow write permissions are still read-only. | Open *Settings → Actions → General → Workflow permissions*, pick **Read and write permissions**, click **Save**, then re-run the failed workflow. |
| **`git push` says `rejected` / `fetch first`** | You accidentally checked *"Add a README file"* when creating the repo on GitHub. | Pull first: `git pull origin main --allow-unrelated-histories --rebase` (resolve any conflict by keeping your local `README.md`), then run `git push -u origin main`. |
| **Old preview snake still appears after `snake.yml` passes** | Browser or GitHub image cache is holding the older file. | Wait 1–2 minutes and hard-refresh with `Ctrl + Shift + R`. Double-check that `assets/generated/github-snake-dark.svg` got a new commit timestamp in your repo. |
| **Broken image icon inside `README.md`** | A file wasn't pushed or a filename doesn't match case-sensitively (Linux/GitHub care about `Upper` vs `lower` case!). | Run `git status` and `git push` to ensure every file inside `assets/` and `assets/generated/` was uploaded. |
| **Workflows disappear or don't run daily** | GitHub pauses scheduled workflows automatically if a repo has no human activity for 60 days. | Open the **Actions** tab and click **Enable workflow**, then trigger it manually. |
| **`Profile Views` counter stays blank or slow** | External badge service (`komarev.com`) is occasionally slow or cached by GitHub's image proxy (`camo`). | Totally normal—no action needed. It catches up on its own! |
