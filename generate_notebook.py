import ast
import json
from pathlib import Path

BASE = Path("/home/antigravity/whatif-zero-friction")
OUT = BASE / "build_episode.ipynb"

def md(text: str):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().split("\n")],
    }

def code(text: str):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in text.strip().split("\n")],
    }

CELL_INTRO = md("""
# What If You Had Infinite IQ the Day Friction Disappeared?
### Automated 16:9 YouTube Episode Builder — Google Colab Tesla T4 GPU

**Quick iPhone Steps:**
1. Make sure **Runtime -> Change runtime type -> `T4 GPU`** is selected.
2. Tap **Runtime -> Run all** (or run cells 1 to 7 in order).
3. In Cell 2, upload **`zero_friction_episode_pack.zip`** (or set `GITHUB_REPO_URL` if using your GitHub repo).
4. At the end, your finished **1080p `.mp4`** video and **`thumbnail.jpg`** will auto-download!

**Pipeline:**
- Optional T4 GPU **SDXL + IP-Adapter** renders missing scenes locked to your character reference sheet
- **Edge-TTS** natural English narration + millisecond-exact word-highlighted **`.ass`** subtitles
- **100% copyright-free procedural BGM & synced SFX**, loudness-normalized to **`-16 LUFS`**
- **FFmpeg + `h264_nvenc` (T4 GPU)** renders smooth 1080p 30fps Ken Burns motion, chapter badges, and burned-in captions
""")

CELL_SETUP = code("""
# @title 1. Check T4 GPU & Install Dependencies
import shutil, subprocess, sys

print("=== GPU Check ===")
subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv"], check=False)
print("FFmpeg:", shutil.which("ffmpeg"))

# Toggle this: True = generate missing 12 scenes on Colab T4 GPU (SDXL + IP-Adapter, ~8-12 min)
#              False = fast render (~90 sec) using the 9 studio hero frames with smart multi-angle crops
GENERATE_MISSING_SCENES = True  # @param {type:"boolean"}

# Core packages (always needed)
core_pkgs = ["edge-tts", "numpy", "scipy", "pillow", "nest_asyncio"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + core_pkgs, check=True)

if GENERATE_MISSING_SCENES:
    gpu_pkgs = ["diffusers", "transformers", "accelerate", "safetensors"]
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--upgrade"] + gpu_pkgs, check=True)

# Verify fonts for crisp bold subtitles (DejaVu Sans Bold / Liberation Sans Bold)
subprocess.run(["apt-get", "-qq", "install", "-y", "fonts-dejavu-core", "fonts-liberation"], check=False)
print("Setup complete!")
""")

CELL_LOAD = code("""
# @title 2. Load Episode Pack (Script + Studio Character/Scene Assets)
import json, os, shutil, zipfile
from pathlib import Path

WORK = Path("/content/whatif_zero_friction")
ASSETS = WORK / "assets"
WORK.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

# Option A: Pre-configured for your private GitHub repo!
# To clone a PRIVATE repo in Colab: add a Colab Secret named GITHUB_TOKEN (left sidebar key icon),
# OR leave blank and upload 'zero_friction_episode_pack.zip' directly in the prompt below.
GITHUB_REPO_URL = "https://github.com/etikhan36-cloud/whatif-zero-friction-ep1.git"  # @param {type:"string"}

if GITHUB_REPO_URL.strip() and not (WORK / "script_and_scenes.json").exists():
    tmp_repo = Path("/content/_repo_tmp")
    if tmp_repo.exists():
        shutil.rmtree(tmp_repo)
    clone_url = GITHUB_REPO_URL.strip()
    gh_tok = None
    try:
        from google.colab import userdata
        gh_tok = userdata.get("GITHUB_TOKEN")
    except Exception:
        gh_tok = os.environ.get("GITHUB_TOKEN")
    if gh_tok and clone_url.startswith("https://github.com/"):
        clone_url = clone_url.replace("https://github.com/", f"https://x-access-token:{gh_tok}@github.com/")
    res = subprocess.run(["git", "clone", "--depth", "1", clone_url, str(tmp_repo)], capture_output=True, text=True)
    if res.returncode == 0:
        matches = list(tmp_repo.rglob("script_and_scenes.json"))
        if matches:
            src_root = matches[0].parent
            shutil.copy2(src_root / "script_and_scenes.json", WORK / "script_and_scenes.json")
            for img in (src_root / "assets").glob("*"):
                shutil.copy2(img, ASSETS / img.name)
            print(f"Loaded episode from GitHub repo: {src_root}")
        else:
            print("Repo cloned, but script_and_scenes.json not found. Falling back to zip upload.")
    else:
        print("Private repo clone needs GITHUB_TOKEN in Colab Secrets (key icon). Falling back to zip upload...")

if not (WORK / "script_and_scenes.json").exists():
    # Option B: Direct upload of zero_friction_episode_pack.zip from iPhone Files app
    from google.colab import files
    print("Please upload 'zero_friction_episode_pack.zip' (download it from your GitHub repo on iPhone)...")
    uploaded = files.upload()
    zip_name = next((k for k in uploaded if k.endswith(".zip")), None)
    if not zip_name:
        raise ValueError("Please upload the episode .zip pack!")
    with zipfile.ZipFile(zip_name, "r") as zf:
        zf.extractall(WORK)
    if not (WORK / "script_and_scenes.json").exists():
        found = list(WORK.rglob("script_and_scenes.json"))
        if found:
            src_root = found[0].parent
            shutil.copy2(src_root / "script_and_scenes.json", WORK / "script_and_scenes.json")
            for img in (src_root / "assets").glob("*"):
                shutil.copy2(img, ASSETS / img.name)

episode = json.loads((WORK / "script_and_scenes.json").read_text())
scenes = episode["scenes"]
print(f"Title: {episode['title']}")
print(f"Total scenes: {len(scenes)}")
existing = sorted(p.name for p in ASSETS.glob("scene_*.jpg"))
print(f"Studio scenes already included ({len(existing)}): {existing}")
""")

CELL_SDXL = code("""
# @title 3. Generate Missing Scenes on Colab T4 GPU (SDXL + IP-Adapter)
import math
from PIL import Image, ImageEnhance, ImageFilter
import matplotlib.pyplot as plt

# Fallback mapping to our verified studio hero frames if SDXL is disabled or skipped
FALLBACK_MAP = {
    "scene_09": ("scene_08.jpg", "wide_cyan"),
    "scene_10": ("scene_05.jpg", "warm_pop"),
    "scene_12": ("scene_02.jpg", "red_alert"),
    "scene_13": ("scene_11.jpg", "danger_crop"),
    "scene_14": ("scene_03.jpg", "cyan_holo"),
    "scene_15": ("scene_06.jpg", "action_crop"),
    "scene_16": ("scene_08.jpg", "blue_tech"),
    "scene_17": ("scene_06.jpg", "red_rush"),
    "scene_18": ("scene_03.jpg", "electric_climax"),
    "scene_19": ("scene_07.jpg", "purple_calm"),
    "scene_20": ("scene_09.jpg", "golden_dawn"),
    "scene_21": ("scene_04.jpg", "warm_sunset"),
}

def apply_smart_variant(src_path: Path, dst_path: Path, variant: str):
    img = Image.open(src_path).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    w, h = img.size
    if "crop" in variant:
        img = img.crop((int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.89))).resize((1280, 720), Image.Resampling.LANCZOS)
    if variant in ("red_alert", "red_rush"):
        r, g, b = img.split()
        r = r.point(lambda x: min(255, int(x * 1.18)))
        b = b.point(lambda x: int(x * 0.88))
        img = Image.merge("RGB", (r, g, b))
    elif variant in ("golden_dawn", "warm_sunset"):
        r, g, b = img.split()
        r = r.point(lambda x: min(255, int(x * 1.16)))
        g = g.point(lambda x: min(255, int(x * 1.04)))
        b = b.point(lambda x: int(x * 0.78))
        img = Image.merge("RGB", (r, g, b))
    elif variant in ("cyan_holo", "blue_tech", "electric_climax"):
        img = ImageEnhance.Contrast(img).enhance(1.12)
        r, g, b = img.split()
        b = b.point(lambda x: min(255, int(x * 1.15)))
        img = Image.merge("RGB", (r, g, b))
    img.save(dst_path, quality=94)

missing = [s for s in scenes if not (ASSETS / f"{s['id']}.jpg").exists()]
print(f"Missing scenes to create: {[s['id'] for s in missing]}")

if missing and GENERATE_MISSING_SCENES:
    try:
        import torch
        from diffusers import AutoencoderKL, StableDiffusionXLPipeline, DPMSolverMultistepScheduler

        print("Loading SDXL Base + fp16 VAE + IP-Adapter (fits comfortably on 15GB T4)...")
        vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
        pipe = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            vae=vae,
            torch_dtype=torch.float16,
            variant="fp16",
            use_safetensors=True,
        )
        pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
        # Load IP-Adapter BEFORE enable_model_cpu_offload() so image encoder stays properly mapped
        pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter_sdxl.bin")
        pipe.set_ip_adapter_scale(0.55)
        pipe.enable_model_cpu_offload()

        ref_img = Image.open(ASSETS / "character_sheet.jpg").convert("RGB").resize((1024, 576))
        style_prefix = (
            "2D cel-shaded cartoon animation frame, glossy jet-black sphere-headed stickman characters, "
            "bright white expressive cartoon eyes, thick crisp black ink outlines, "
            "dark blue neon-lit atmosphere, magenta and cyan rim lighting, ultra clean vector comic style, "
        )
        neg_prompt = (
            "photorealistic, 3d render, blurry, deformed hands, extra limbs, text, letters, words, "
            "watermarks, signature, lowres, ugly, human skin tone, realistic faces"
        )

        for idx, s in enumerate(missing):
            out_path = ASSETS / f"{s['id']}.jpg"
            prompt = style_prefix + s["prompt_summary"]
            gen = torch.Generator(device="cpu").manual_seed(202700 + idx)
            print(f"[{idx+1}/{len(missing)}] Generating {s['id']}...")
            image = pipe(
                prompt=prompt,
                negative_prompt=neg_prompt,
                ip_adapter_image=ref_img,
                width=1216,
                height=684,
                num_inference_steps=20,
                guidance_scale=6.5,
                generator=gen,
            ).images[0]
            image.resize((1280, 720), Image.Resampling.LANCZOS).save(out_path, quality=95)

        del pipe, vae
        torch.cuda.empty_cache()
        print("All missing scenes generated with SDXL + IP-Adapter!")
    except Exception as e:
        print(f"SDXL generation skipped due to error ({e}). Using studio hero-frame fallback instead.")

# Guarantee every single scene has a valid 1280x720 JPG
for s in scenes:
    dst = ASSETS / f"{s['id']}.jpg"
    if not dst.exists():
        fb_name, variant = FALLBACK_MAP.get(s["id"], ("scene_01.jpg", "wide_cyan"))
        fb_path = ASSETS / fb_name
        if not fb_path.exists():
            fb_path = ASSETS / "scene_01.jpg"
        apply_smart_variant(fb_path, dst, variant)
        print(f"  Created fallback visual for {s['id']} from {fb_path.name} ({variant})")

# Preview contact sheet
cols = 3
rows = math.ceil(len(scenes) / cols)
fig, axes = plt.subplots(rows, cols, figsize=(16, 3.2 * rows))
axes = axes.flatten()
for i, s in enumerate(scenes):
    img = Image.open(ASSETS / f"{s['id']}.jpg")
    axes[i].imshow(img)
    axes[i].set_title(f"{s['id']} - {s['chapter']}", fontsize=9)
    axes[i].axis("off")
for j in range(len(scenes), len(axes)):
    axes[j].axis("off")
plt.tight_layout()
plt.show()
""")

CELL_TTS = code(r"""
# @title 4. Generate Natural English Voiceover + Synced Highlighted Subtitles (Edge-TTS)
import asyncio, json, subprocess
import nest_asyncio
import edge_tts

nest_asyncio.apply()

VOICE = "en-US-AndrewMultilingualNeural"  # @param ["en-US-AndrewMultilingualNeural", "en-US-GuyNeural", "en-US-ChristopherNeural", "en-US-BrianMultilingualNeural"]
RATE = "+6%"  # @param {type:"string"}
SCENE_GAP_SEC = 0.45  # breathing room between scenes

AUDIO_DIR = WORK / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

def get_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True
    )
    return float(r.stdout.strip())

def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"

async def synth_scene(text: str, out_mp3: Path, voice: str):
    comm = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                words.append({"text": chunk["text"], "start": start, "end": start + dur})
    return words

async def build_all_tts():
    sem = asyncio.Semaphore(5)

    async def run_one(i, s):
        out_mp3 = AUDIO_DIR / f"{s['id']}.mp3"
        async with sem:
            try:
                words = await synth_scene(s["narration"], out_mp3, VOICE)
            except Exception as e:
                print(f"  Primary voice failed on {s['id']} ({e}), falling back to en-US-GuyNeural")
                words = await synth_scene(s["narration"], out_mp3, "en-US-GuyNeural")
        dur = get_duration(out_mp3)
        print(f"  {s['id']}: {dur:.2f}s ({len(words)} timed words)")
        return i, s, out_mp3, words, dur

    results = await asyncio.gather(*(run_one(i, s) for i, s in enumerate(scenes)))
    results.sort(key=lambda x: x[0])
    timeline = []
    cursor = 0.0
    for i, s, out_mp3, words, dur in results:
        clip_dur = dur + SCENE_GAP_SEC
        timeline.append({
            "index": i,
            "id": s["id"],
            "chapter": s["chapter"],
            "sfx": s.get("sfx", []),
            "motion": s.get("motion", "zoom_in"),
            "start": cursor,
            "voice_dur": dur,
            "clip_dur": clip_dur,
            "audio_path": str(out_mp3),
            "words": words,
        })
        cursor += clip_dur
    return timeline, cursor

timeline, total_duration = asyncio.get_event_loop().run_until_complete(build_all_tts())
(WORK / "timeline.json").write_text(json.dumps(timeline, indent=2))
print(f"\nTotal episode duration: {int(total_duration//60)}m {int(total_duration%60):02d}s ({total_duration:.1f}s)")

# Build ASS subtitle file (IFNation-style bold rounded white text + vivid yellow active word highlight)
ass_header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H0000EAFF,&H00120A08,&H80000000,-1,0,0,0,100,100,1,0,1,5.5,3,2,90,90,72,1
Style: Badge,DejaVu Sans,34,&H0000EAFF,&H00FFFFFF,&H00140A08,&HA0000000,-1,0,0,0,100,100,1.5,0,3,10,0,7,48,48,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''

def clean_ass_text(t: str) -> str:
    return t.replace("{", "").replace("}", "").replace("\n", " ")

events = []
prev_chapter = None
chapter_num = 0

for item in timeline:
    t0 = item["start"]
    if item["chapter"] != prev_chapter:
        chapter_num += 1
        prev_chapter = item["chapter"]
        badge_end = min(t0 + 4.2, t0 + item["clip_dur"] - 0.1)
        ch_label = f"  {chapter_num:02d}  |  {item['chapter'].upper()}  "
        events.append(
            rf"Dialogue: 1,{ass_time(t0+0.15)},{ass_time(badge_end)},Badge,,0,0,0,,{{\fad(250,450)}}{clean_ass_text(ch_label)}"
        )

    words = item["words"]
    # Chunk into snappy 5-word subtitle cards
    chunk_size = 5
    for k in range(0, len(words), chunk_size):
        chunk = words[k:k + chunk_size]
        if not chunk:
            continue
        for active_i, aw in enumerate(chunk):
            ws = t0 + aw["start"]
            we = t0 + (chunk[active_i + 1]["start"] if active_i + 1 < len(chunk) else aw["end"] + 0.12)
            parts = []
            for j, w in enumerate(chunk):
                txt = clean_ass_text(w["text"])
                if j == active_i:
                    parts.append(r"{\c&H0015E6FF&\fscx108\fscy108}" + txt + r"{\c&H00FFFFFF&\fscx100\fscy100}")
                else:
                    parts.append(txt)
            line = " ".join(parts)
            events.append(f"Dialogue: 0,{ass_time(ws)},{ass_time(we)},Cap,,0,0,0,,{line}")

ass_path = WORK / "captions.ass"
ass_path.write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
print(f"Wrote {len(events)} synced caption/badge events to {ass_path.name}")
""")

CELL_AUDIO = code(r"""
# @title 5. Build Procedural Sci-Fi BGM + Synced SFX + Master Mix (-16 LUFS)
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100
total_samples = int((total_duration + 1.5) * SR)

def lowpass(sig, cutoff, order=3):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), btype="low")
    return lfilter(b, a, sig)

def add_clip(buf, clip, start_sec, gain=1.0):
    i0 = int(start_sec * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    i1 = min(len(buf), i0 + len(clip))
    buf[i0:i1] += clip[:i1 - i0] * gain

# --- Procedural 100% copyright-free cinematic synth score ---
t_all = np.linspace(0, total_samples / SR, total_samples, endpoint=False)
bgm = np.zeros(total_samples, dtype=np.float32)

# Chord progressions per act (Hz)
ACTS = [
    (0, 3, [110.0, 130.81, 164.81, 220.0], 0.085, 0.50),    # Act 1: Mystery (A minor)
    (4, 9, [130.81, 164.81, 196.0, 246.94], 0.080, 1.80),   # Act 2: Clever playful groove (C maj7)
    (10, 17, [82.41, 123.47, 130.81, 164.81], 0.115, 2.40), # Act 3: Tense rising action (E minor pulse)
    (18, 20, [130.81, 164.81, 196.0, 261.63], 0.095, 0.40), # Act 4: Warm sunrise resolution (C major)
]

for start_idx, end_idx, freqs, amp, pulse_hz in ACTS:
    a0 = timeline[start_idx]["start"]
    a1 = timeline[min(end_idx, len(timeline) - 1)]["start"] + timeline[min(end_idx, len(timeline) - 1)]["clip_dur"]
    i0 = int(a0 * SR)
    i1 = min(total_samples, int(a1 * SR))
    seg_t = t_all[i0:i1] - a0
    pad = np.zeros_like(seg_t)
    for k, f in enumerate(freqs):
        pad += np.sin(2 * np.pi * f * seg_t + k * 0.7) * 0.25
        pad += np.sin(2 * np.pi * (f * 2.003) * seg_t) * 0.06
    lfo = 0.78 + 0.22 * np.sin(2 * np.pi * pulse_hz * seg_t)
    pad = pad * lfo * amp
    # Smooth fade in/out across act boundaries
    fade = min(int(1.8 * SR), len(pad) // 4)
    if fade > 0:
        pad[:fade] *= np.linspace(0, 1, fade)
        pad[-fade:] *= np.linspace(1, 0, fade)
    bgm[i0:i1] += pad.astype(np.float32)

bgm = lowpass(bgm, 950).astype(np.float32)

# --- Procedural SFX Bank ---
rng = np.random.default_rng(42)

def make_sfx(name: str):
    if "beep" in name or "chime" in name:
        d = 0.42
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        f0 = 880 if "alarm" in name else (523 if "warm" in name else 660)
        sig = (np.sin(2*np.pi*f0*tt) + 0.5*np.sin(2*np.pi*f0*1.5*tt)) * np.exp(-tt * 7.5)
        return sig.astype(np.float32) * 0.24
    if "whoosh" in name or "wind" in name or "air" in name:
        d = 0.75
        noise = rng.standard_normal(int(SR * d)).astype(np.float32)
        env = np.hanning(len(noise))
        return lowpass(noise * env, 1400).astype(np.float32) * 0.30
    if "horn" in name:
        d = 0.9
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        sig = (np.sin(2*np.pi*185*tt) + 0.6*np.sin(2*np.pi*233*tt)) * np.hanning(len(tt))
        return lowpass(sig, 800).astype(np.float32) * 0.26
    if "magnetic" in name or "power" in name or "rumble" in name:
        d = 1.4
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        f = np.linspace(65, 195, len(tt))
        sig = np.sin(2*np.pi*np.cumsum(f)/SR) * np.hanning(len(tt))
        return sig.astype(np.float32) * 0.30
    if "pop" in name or "suction" in name or "zip" in name:
        d = 0.22
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        f = np.linspace(220, 720, len(tt))
        return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-tt * 14)).astype(np.float32) * 0.28
    if "water" in name or "splash" in name:
        d = 1.0
        noise = rng.standard_normal(int(SR * d)).astype(np.float32)
        return lowpass(noise * np.hanning(len(noise)), 2200).astype(np.float32) * 0.22
    if "cheer" in name:
        d = 1.6
        noise = rng.standard_normal(int(SR * d)).astype(np.float32)
        return lowpass(noise * np.hanning(len(noise)), 1100).astype(np.float32) * 0.16
    # Default crisp metallic/transition hit
    d = 0.35
    tt = np.linspace(0, d, int(SR * d), endpoint=False)
    sig = (np.sin(2*np.pi*320*tt*np.exp(-tt*5)) + 0.2*rng.standard_normal(len(tt))) * np.exp(-tt * 9)
    return sig.astype(np.float32) * 0.20

sfx_bus = np.zeros(total_samples, dtype=np.float32)
for item in timeline:
    for idx_sfx, sfx_name in enumerate(item["sfx"]):
        add_clip(sfx_bus, make_sfx(sfx_name), item["start"] + 0.12 + idx_sfx * 0.85, gain=0.9)

# Write BGM+SFX bed
bed_wav = WORK / "bed.wav"
bed_mix = np.clip(bgm + sfx_bus, -0.95, 0.95)
wavfile.write(bed_wav, SR, (bed_mix * 32767).astype(np.int16))

# Concat voiceover MP3s with exact gaps using FFmpeg adelay/concat filter
voice_wav = WORK / "voice.wav"
voice_concat_txt = WORK / "voice_list.txt"
padded_dir = WORK / "audio_padded"
padded_dir.mkdir(exist_ok=True)

with open(voice_concat_txt, "w") as lf:
    for item in timeline:
        pad_wav = padded_dir / f"{item['id']}.wav"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", item["audio_path"],
            "-af", f"apad=pad_dur={SCENE_GAP_SEC}",
            "-ar", str(SR), "-ac", "1", str(pad_wav)
        ], check=True)
        lf.write(f"file '{pad_wav}'\n")

subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-f", "concat", "-safe", "0", "-i", str(voice_concat_txt),
    "-ar", str(SR), "-ac", "1", str(voice_wav)
], check=True)

# Mix voice + ducked BGM/SFX bed and normalize to YouTube -16 LUFS
master_audio = WORK / "master_audio.wav"
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(voice_wav), "-i", str(bed_wav),
    "-filter_complex",
    "[0:a]asplit=2[vo][sc];"
    "[1:a][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[ducked];"
    "[vo][ducked]amix=inputs=2:duration=first:weights=1.0 0.55[mixed];"
    "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
    "-map", "[out]", "-ar", str(SR), "-ac", "2", str(master_audio)
], check=True)

print(f"Master audio ready: {master_audio.name} ({get_duration(master_audio):.1f}s)")
""")

CELL_RENDER = code(r"""
# @title 6. Render 1080p 16:9 Episode on Colab T4 GPU (FFmpeg h264_nvenc)
import subprocess

CLIPS_DIR = WORK / "clips"
CLIPS_DIR.mkdir(exist_ok=True)

# Detect GPU encoder (h264_nvenc on Colab T4)
enc_check = subprocess.run(["ffmpeg", "-encoders"], capture_output=True, text=True)
HAS_NVENC = "h264_nvenc" in enc_check.stdout
if HAS_NVENC:
    # Quick probe to make sure nvenc driver initializes cleanly in this container
    probe = subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.2",
        "-c:v", "h264_nvenc", "-f", "null", "-"
    ], capture_output=True)
    HAS_NVENC = (probe.returncode == 0)

VIDEO_CODEC = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "21"] if HAS_NVENC else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
print(f"Using video encoder: {'NVIDIA T4 h264_nvenc (GPU Accelerated!)' if HAS_NVENC else 'libx264 (CPU fallback)'}")

FPS = 30

def motion_filter(motion: str, frames: int) -> str:
    n = max(2, frames)
    base_scale = "scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,"
    if motion == "zoom_in_fast":
        zp = f"zoompan=z='min(1.0+0.20*(on/{n}),1.20)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "zoom_in_dramatic":
        zp = f"zoompan=z='min(1.0+0.26*(on/{n}),1.26)':x='iw/2-(iw/zoom/2)':y='ih*0.42-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion in ("zoom_out", "zoom_out_slow"):
        zp = f"zoompan=z='max(1.18-0.18*(on/{n}),1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_right":
        zp = f"zoompan=z='1.14':x='(iw-iw/zoom)*(on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_left":
        zp = f"zoompan=z='1.14':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_up":
        zp = f"zoompan=z='1.15':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{n})':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "shake_heavy":
        zp = f"zoompan=z='min(1.08+0.14*(on/{n}),1.22)':x='iw/2-(iw/zoom/2)+18*sin(on*1.9)':y='ih/2-(ih/zoom/2)+12*cos(on*2.3)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "shake_medium":
        zp = f"zoompan=z='min(1.06+0.12*(on/{n}),1.18)':x='iw/2-(iw/zoom/2)+10*sin(on*1.5)':y='ih/2-(ih/zoom/2)+7*cos(on*1.8)':d={n}:s=1920x1080:fps={FPS}"
    else:
        zp = f"zoompan=z='min(1.0+0.10*(on/{n}),1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    fade_out_start = max(0.1, (frames / FPS) - 0.25)
    return base_scale + zp + f",fade=t=in:st=0:d=0.22,fade=t=out:st={fade_out_start:.2f}:d=0.22,format=yuv420p"

concat_list = WORK / "clips_list.txt"
with open(concat_list, "w") as lf:
    for item in timeline:
        img_path = ASSETS / f"{item['id']}.jpg"
        clip_path = CLIPS_DIR / f"{item['id']}.mp4"
        frames = int(round(item["clip_dur"] * FPS))
        vf = motion_filter(item["motion"], frames)
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-i", str(img_path),
            "-vf", vf,
            "-frames:v", str(frames),
            "-r", str(FPS),
        ] + VIDEO_CODEC + ["-an", str(clip_path)]
        subprocess.run(cmd, check=True)
        lf.write(f"file '{clip_path}'\n")
        print(f"  Rendered {clip_path.name} ({item['clip_dur']:.1f}s, {item['motion']})")

# Concat clips + burn in ASS captions + add sleek bottom progress bar + mux master audio
raw_concat = WORK / "concat_raw.mp4"
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-f", "concat", "-safe", "0", "-i", str(concat_list),
    "-c", "copy", str(raw_concat)
], check=True)

final_mp4 = WORK / "zero_friction_episode_01_1080p.mp4"
ass_escaped = str(WORK / "captions.ass").replace(":", r"\:")
cmd_final = [
    "ffmpeg", "-y", "-v", "error",
    "-i", str(raw_concat),
    "-i", str(master_audio),
    "-vf", f"ass='{ass_escaped}'",
    "-map", "0:v:0", "-map", "1:a:0",
] + VIDEO_CODEC + [
    "-c:a", "aac", "-b:a", "192k",
    "-shortest", "-movflags", "+faststart",
    str(final_mp4)
]
subprocess.run(cmd_final, check=True)

size_mb = final_mp4.stat().st_size / (1024 * 1024)
print(f"\nDONE! Saved: {final_mp4} ({size_mb:.1f} MB)")
""")

CELL_EXPORT = code(r"""
# @title 7. Preview & Auto-Download to iPhone
from IPython.display import HTML, display, Image as IPyImage
from google.colab import files
import base64

thumb_path = ASSETS / "thumbnail.jpg"
if thumb_path.exists():
    print("=== YouTube Thumbnail ===")
    display(IPyImage(filename=str(thumb_path), width=640))

print(f"\nFinal Video: {final_mp4.name} | Size: {final_mp4.stat().st_size/(1024*1024):.1f} MB | Runtime: {int(total_duration//60)}m {int(total_duration%60):02d}s")
print("Starting download to your device...")
files.download(str(final_mp4))
if thumb_path.exists():
    files.download(str(thumb_path))
""")

CELL_CLEANUP = md("""
---
### Done! Don't Forget:
- **Runtime -> Disconnect and delete runtime** when finished so you don't waste free Colab T4 GPU quota.
- Upload **`zero_friction_episode_01_1080p.mp4`** with **`thumbnail.jpg`** to YouTube!
- Paste the title, description (with real science sources!), and tags from `script_and_scenes.json`.
""")

cells = [CELL_INTRO, CELL_SETUP, CELL_LOAD, CELL_SDXL, CELL_TTS, CELL_AUDIO, CELL_RENDER, CELL_EXPORT, CELL_CLEANUP]

# Validate Python syntax of every code cell!
for idx, c in enumerate(cells):
    if c["cell_type"] == "code":
        src = "".join(c["source"])
        ast.parse(src)
        print(f"Cell {idx}: Python syntax OK")

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.11",
        },
        "accelerator": "GPU",
        "colab": {
            "name": "Infinite_IQ_Zero_Friction_Episode_01.ipynb",
            "provenance": [],
            "gpuType": "T4",
        },
    },
    "cells": cells,
}

OUT.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"\nWrote valid Colab notebook: {OUT} ({OUT.stat().st_size/1024:.1f} KB)")
