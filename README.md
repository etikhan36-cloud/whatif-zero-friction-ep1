# What If You Had Infinite IQ the Day Friction Disappeared?

**Episode 01 — 16:9 YouTube Production Pack (~7 min, English)**

## Contents
- `build_episode.ipynb` — Google Colab **Tesla T4 GPU** notebook (parallel `edge-tts` voiceover, synced yellow/white word-highlighted captions, royalty-free procedural sci-fi BGM & SFX normalized to `-16 LUFS`, optional SDXL + IP-Adapter generation for missing 12 scenes, and GPU-accelerated `h264_nvenc` 1080p MP4 export).
- `script_and_scenes.json` — Full 21-scene script (`1,003` words), verified physics citations, YouTube description, and tags.
- `assets/` — 11 studio-quality 16:9 images (`1344×756`): character sheet, viral **`ZERO GRIP?!`** thumbnail, and 9 key hero scenes.
- `zero_friction_episode_pack.zip` — All-in-one upload pack (`7.4 MB`) for Cell 2 in Colab.
- `render_video.py` — Standalone CPU FFmpeg renderer fallback.

## Run on iPhone with Google Colab (T4 GPU)
1. Open [Google Colab](https://colab.research.google.com/) in Safari/Chrome → **GitHub** tab → check **Include private repos** → sign in → pick **`etikhan36-cloud/whatif-zero-friction-ep1`** → **`build_episode.ipynb`**.
2. Set **Runtime → Change runtime type → `T4 GPU`**.
3. Tap **Runtime → Run all**:
   - **Fastest (~2 min):** Set `GENERATE_MISSING_SCENES = False` in Cell 1.
   - **Full T4 AI visuals (~8–10 min):** Keep `GENERATE_MISSING_SCENES = True` (uses SDXL + IP-Adapter conditioned on `assets/character_sheet.jpg`).
4. In Cell 2, either:
   - Add a **Colab Secret** named `GITHUB_TOKEN` (key icon on left sidebar) for automatic cloning, **OR**
   - Download `zero_friction_episode_pack.zip` from this repo on your iPhone and upload it when Cell 2 asks.
5. Cell 7 auto-downloads **`zero_friction_episode_01_1080p.mp4`** and **`thumbnail.jpg`**.
6. Remember: **Runtime → Disconnect and delete runtime** when done!
