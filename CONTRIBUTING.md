# Contributing to WhatIf Colab T4 Studio

Thanks for helping make free, GPU-friendly animated storytelling accessible to solo creators!

## Ways to Contribute
- **Bug fixes & Colab reliability:** Report or fix PyTorch / Diffusers / `sentencepiece` / `protobuf` / Google Drive FUSE issues encountered on Google Colab T4 runtimes.
- **Notebook improvements:** Add optional model adapters (e.g., distilled LTX variants, Wan/AnimateDiff backends, local GPU TTS engines like Kokoro).
- **Reusable Python library (`src/colab_anim_studio`):** Improve episode schema validation, ASS caption styling, audio ducking presets, or FFmpeg filter builders.
- **Documentation & templates:** Improve mobile/desktop setup docs or contribute original, royalty-free episode templates.

## Development Setup (Local Checks — No GPU Required)
You can validate schemas, notebooks, and pure-Python helpers locally without installing FFmpeg, PyTorch, or running any rendering:

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

*(Note: Full video/AI generation runs strictly inside Google Colab Tesla T4 GPU notebooks.)*

## Pull Request Checklist
- Keep changes focused and clear.
- Do **not** commit large temporary media artifacts (`audio/`, `clips/`, `*.wav`, local scratch outputs).
- Never commit API keys, GitHub tokens, or Hugging Face tokens.
- Verify every modified `.ipynb` notebook parses cleanly and all code cells pass `ast.parse` (`python3 -m unittest`).
- Update `CHANGELOG.md` for user-visible changes.

By participating in this project, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
