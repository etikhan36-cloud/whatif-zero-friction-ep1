# WhatIf Colab T4 Studio (`colab-anim-studio`)

[![CI](https://github.com/etikhan36-cloud/whatif-zero-friction-ep1/actions/workflows/ci.yml/badge.svg)](https://github.com/etikhan36-cloud/whatif-zero-friction-ep1/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/etikhan36-cloud/whatif-zero-friction-ep1/blob/main/build_episode_ltx_animated.ipynb)

Free, end-to-end **Google Colab Tesla T4 GPU (15 GB VRAM)** pipeline and reusable Python helpers for creating character-consistent, AI-animated "What If" YouTube episodes — runnable from a phone or low-spec PC with zero paid APIs.

---

## What's Inside
- **`build_episode_ltx_animated.ipynb`** *(Recommended — Full AI Animation)*
  - **Stage A:** `SDXL` + `IP-Adapter` generates missing scene frames locked to `assets/character_sheet.jpg`
  - **Stage B:** `Lightricks/LTX-Video-0.9.5` (Image-to-Video) animates scenes into real moving clips with **Google Drive batch/resume** and a **shared persistent model cache** (`HF_HOME` / `TORCH_HOME`)
  - **Stage C:** Parallel `edge-tts` narration with word-highlighted `.ass` captions & chapter badges
  - **Stage D:** Royalty-free procedural sci-fi BGM & synced SFX normalized to `-16 LUFS`
  - **Stage E:** GPU-accelerated `h264_nvenc` MP4 assembly with seamless boomerang loops and direct download
- **`src/colab_anim_studio/`** — Zero-dependency, pure-Python reusable package & CLI (`colab-anim-check`):
  - `validate_episode()` — Validates episode JSON manifests
  - `validate_notebook()` — Checks `.ipynb` JSON structure & Python AST syntax
  - `build_ass_subtitles()` — Generates chapter badges & word-highlighted `.ass` captions
- **`build_episode.ipynb`** — Lighter SDXL + Ken Burns motion fallback
- **Episode 01 Reference Pack** — *"What If You Had Infinite IQ the Day Friction Disappeared?"*
  - `script_and_scenes.json` (21 scenes, verified physics notes), `assets/` (character sheet, thumbnail, 9 studio frames), `zero_friction_episode_pack.zip`, and `Infinite_IQ_Zero_Friction_Episode_01.mp4`

## Quick Start (Google Colab T4 GPU)
1. Click **[Open in Colab](https://colab.research.google.com/github/etikhan36-cloud/whatif-zero-friction-ep1/blob/main/build_episode_ltx_animated.ipynb)**.
2. Select **Runtime → Change runtime type → `T4 GPU`**.
3. Keep `SAVE_TO_GOOGLE_DRIVE = True` and `CACHE_MODELS_ON_DRIVE = True` so models download only once.
4. For long episodes on free T4 quota, run in batches (`BATCH_START`/`BATCH_END`: `1–7`, `8–14`, `15–21`).
5. Finish with **Runtime → Disconnect and delete runtime**.

## Known Colab Fixes Built In
- **Google Drive FUSE `.safetensors` header corruption:** Sets `HF_HUB_DISABLE_XET=1`, `SAFETENSORS_FAST_GPU=0`, and automatically falls back to `/content/hf_local_cache`.
- **`sentencepiece` / `protobuf` mismatch on Colab Python 3.13:** Pins `protobuf>=7.36.1` in Cell 1.

## Local Package & Checks (No GPU Required)
```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
colab-anim-check .
```

## Contributing & Governance
- [Contributing Guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [MIT License](LICENSE)

*Status: Early v0.1.0 open-source release (created Dec 2026). External contributors welcome — especially Colab backend adapters, niche templates, and caption/audio presets!*
