# What If You Had Infinite IQ the Day Friction Disappeared?

**Episode 01 — 100% Google Colab Tesla T4 GPU Production Pack (No Videos Stored in GitHub)**

## Notebooks
1. **`build_episode_ltx_animated.ipynb` (Recommended — Full Real AI Animation!)**
   - **Stage A:** SDXL + IP-Adapter creates missing 12 scene frames locked to `assets/character_sheet.jpg`
   - **Stage B:** **Lightricks `LTX-Video-0.9.5` (Image-to-Video)** animates **all 21 scenes** into real moving video clips (`BATCH_START` / `BATCH_END` + Google Drive auto-resume!)
   - **Stage C:** Parallel `edge-tts` English voiceover + word-highlighted yellow/white `.ass` captions + chapter badges
   - **Stage D:** Royalty-free procedural sci-fi BGM & synced SFX (`-16 LUFS`)
   - **Stage E:** GPU-accelerated `h264_nvenc` **1080p** (or **720p**) MP4 assembly with smooth boomerang loops → **direct download to iPhone!**
2. `build_episode.ipynb` — Lighter fallback (SDXL keyframes + Ken Burns motion only).

## Easy iPhone Steps (Google Colab T4 GPU)
1. Open [Google Colab](https://colab.research.google.com/) in Safari/Chrome → **GitHub** tab → check **Include private repos** → sign in → **`etikhan36-cloud/whatif-zero-friction-ep1`** → **`build_episode_ltx_animated.ipynb`**.
2. Set **Runtime → Change runtime type → `T4 GPU`**.
3. For free T4 quota safety, keep **`SAVE_TO_GOOGLE_DRIVE = True`** and run in batches if needed:
   - Batch 1: `BATCH_START = 1`, `BATCH_END = 7`
   - Batch 2: `BATCH_START = 8`, `BATCH_END = 14`
   - Batch 3: `BATCH_START = 15`, `BATCH_END = 21`
   *(Already-completed clips on Drive are skipped automatically!)*
4. When Cell 8 finishes, your animated **`.mp4`** and **`thumbnail.jpg`** auto-download straight to your iPhone.
5. Finish with **Runtime → Disconnect and delete runtime**.
