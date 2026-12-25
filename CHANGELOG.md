# Changelog

All notable changes to this project are documented in this file.

## [0.1.0] - 2026-12-25
### Added
- MIT `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `CHANGELOG.md`.
- Reusable PyPI-ready Python package `colab_anim_studio` (`pyproject.toml`, `src/colab_anim_studio/`) with:
  - Episode JSON schema validator (`validate_episode`)
  - ASS subtitle timing & active-word highlight builder (`ass_time`, `build_ass_subtitles`)
  - Colab/Drive notebook syntax & structure validator CLI (`colab-anim-check`)
- Pure-Python `unittest` suite (`tests/test_studio.py`) validating episode schema, captions, and all `.ipynb` code cells without requiring a GPU or FFmpeg.
- GitHub Actions CI (`.github/workflows/ci.yml`), Dependabot (`.github/dependabot.yml`), Issue templates, and Pull Request template.
- Public repository release with Episode 01 reference pack and `build_episode_ltx_animated.ipynb`.

### Fixed (earlier releases)
- Disabled Hugging Face `hf_xet` on Google Drive FUSE and added `/content/hf_local_cache` fallback to avoid `.safetensors` header corruption on Colab.
- Pinned `protobuf>=7.36.1` to match `sentencepiece` compiled gencode on Colab Python 3.13.
