import ast
import json
from pathlib import Path

BASE = Path("/home/antigravity/whatif-zero-friction")
OUT = BASE / "build_episode_ltx_animated.ipynb"

MOTION_PROMPTS = {
    "scene_01": (
        "Smooth 2D cartoon animation. The glossy black sphere-headed boy in the golden-yellow hoodie slides rapidly sideways "
        "across the mirror-slick bedroom floor, arms windmilling wildly, wide startled white eyes blinking, white shoelaces "
        "whipping loosely through the air, glowing cyan skid streaks trailing behind his sneakers, dynamic tracking camera pan."
    ),
    "scene_02": (
        "Smooth 2D cartoon animation. Viewed through a window, glossy black silhouette cars and the yellow school bus drift "
        "and spin slowly sideways across mirror-slick city asphalt with shimmering cyan streaks. Traffic cones slide in circles, "
        "the cartoon dog scoots backward surprised, and the red warning phone pulses gently in the foreground."
    ),
    "scene_03": (
        "Smooth 2D cartoon animation. Dramatic slow push-in on the glossy black sphere-headed boy in a yellow hoodie as his "
        "confident white eyes narrow into a clever smirk. Glowing cyan and neon magenta atomic rings, geometric grids, and "
        "bright energy particles swirl smoothly around his head in continuous motion."
    ),
    "scene_04": (
        "Smooth 2D cartoon animation. The boy in the golden-yellow hoodie lifts and clicks two glowing cyan interlocking metal "
        "hooks together with subtle hand motion and a confident smirk. Behind him on the wall, framed posters slowly slide "
        "straight downward off smooth nails with tiny floating dust puffs."
    ),
    "scene_05": (
        "Smooth 2D cartoon animation. Down the neon-lit dark blue hallway, the girl in the crimson red jacket drifts steadily "
        "backward on her back clutching her glowing smartphone, while the scientist girl in the white lab coat actively paddles "
        "with her blue clipboard. The boy in the yellow hoodie leans in the doorway nodding with a smirk."
    ),
    "scene_06": (
        "Smooth 2D cartoon animation. Dynamic action shot: the boy in the yellow hoodie shoots forward across the glossy hallway "
        "while blasting a roaring glowing cyan air jet and swirling white mist from his teal leaf blower backward. Papers flutter "
        "past the two shocked girls waving their hands in the background."
    ),
    "scene_07": (
        "Smooth 2D cartoon animation. On the left, the girl in the crimson jacket spins rapidly like a tornado inside a swirling "
        "neon pink wind vortex on the purple beanbag chair, dizzy eyes spinning. On the right, the scientist girl snaps her fingers "
        "as the bright yellow lightbulb pulses overhead while the boy grins."
    ),
    "scene_08": (
        "Smooth 2D cartoon animation. Low-angle hero shot of the boy in the yellow hoodie pressing his glowing cyan suction-cup "
        "boots firmly onto the reflective floor. Bright glowing cyan downward air-pressure arrows pulse repeatedly straight down "
        "around both boots, with subtle shimmering ripples on the floor."
    ),
    "scene_09": (
        "Smooth 2D cartoon animation. Slow heroic zoom-out on the three glossy-black cartoon friends standing proudly outside "
        "the glass lobby wearing glowing cyan suction boots, looking across a vast neon-lit mirror-slick street as distant cars "
        "drift sideways with cyan headlights and gentle mist."
    ),
    "scene_10": (
        "Smooth 2D cartoon animation. Lively neon street cafe comedy scene: steaming coffee mugs glide across slick counters like "
        "curling stones, soup noodles slip off forks, patrons react with expressive gestures, and the girl in the crimson jacket "
        "laughs while filming on her glowing smartphone."
    ),
    "scene_11": (
        "Smooth 2D cartoon animation. Stormy night rain streaks down as the scientist girl in the white lab coat points urgently "
        "toward the towering steel suspension bridge. Bright orange sparks erupt and crackle repeatedly along vibrating bridge "
        "towers while cyan streetlights flicker over choppy bay water."
    ),
    "scene_12": (
        "Smooth 2D cartoon animation. High-tension uphill tracking shot: the giant red-and-blue shuttle bus slides faster down "
        "the wet neon-lit hill with glowing headlights piercing blue fog, red holographic warning light pulsing, and silhouettes "
        "moving behind the bus windows."
    ),
    "scene_13": (
        "Smooth 2D cartoon animation. Dramatic sweeping view down Harbor Hill toward dark churning ocean waves and harbor cranes. "
        "A glowing red trajectory line pulses forward from the rushing bus straight toward the weak vibrating guardrail, mist "
        "blowing past neon signs."
    ),
    "scene_14": (
        "Smooth 2D cartoon animation. Bright glowing cyan holographic blueprint floats and rotates between the boy and scientist "
        "girl: animated copper strips glide between bright magnets as swirling neon blue eddy-current rings pulse vividly, "
        "soft magenta rim light glowing on their faces."
    ),
    "scene_15": (
        "Smooth 2D cartoon animation. Energetic night alley montage: the girl in the red jacket glides swiftly pushing a cart "
        "of glowing copper rolls and speaker magnets, while pressurized cyan water spray blasts dramatically from a fire hydrant "
        "into sparkling mist."
    ),
    "scene_16": (
        "Smooth 2D cartoon animation. Wide tense harbor road shot: neon sparks shimmer along anchored glowing copper rails and "
        "stacked magnets locked into a geometric steel frame as mist drifts rapidly across the mirror-slick lane under flashing "
        "cyan streetlights."
    ),
    "scene_17": (
        "Smooth 2D cartoon animation. Intense fast camera shake: bright blinding headlights of the rushing bus sweep through "
        "dark mist as the boy in the yellow hoodie jets sideways across the slick road on cyan extinguisher thrust, clutching "
        "a glowing magnet-foam bumper."
    ),
    "scene_18": (
        "Smooth 2D cartoon animation. Epic climax: the bus glides between blazing cyan-and-magenta magnetic copper rails as "
        "massive glowing energy rings erupt and slow its momentum dramatically. A roaring pressurized white-cyan water blast "
        "splashes continuously across the front windshield."
    ),
    "scene_19": (
        "Smooth 2D cartoon animation. Peaceful wide relief shot: glowing warm steam rises near the stopped shuttle bus right "
        "beside the harbor guardrail, passengers cheer happily inside windows, and soft purple twilight clouds drift across "
        "the sky."
    ),
    "scene_20": (
        "Smooth 2D cartoon animation. Warm golden-orange sunrise beams break through pink morning clouds over the harbor, "
        "glowing dust motes floating lazily as the three cartoon friends stand firmly together smiling, hair and coats swaying "
        "gently in the morning breeze."
    ),
    "scene_21": (
        "Smooth 2D cartoon animation. Heartwarming slow push-in at golden sunrise: the boy in the yellow hoodie kneels tying "
        "his friend's sneaker shoelace with gentle hand motion while the scientist girl smiles warmly behind them, soft sunlit "
        "lens glow drifting across the sidewalk."
    ),
}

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
# Episode 01 — Full AI Animated Video (LTX-Video · Google Colab T4 GPU ONLY)
**Title:** *What If You Had Infinite IQ the Day Friction Disappeared?*

Everything runs **100% on your Google Colab Tesla T4 GPU (15 GB VRAM)** — zero local PC/phone rendering, zero GitHub video uploads:
- **Stage 1:** SDXL + IP-Adapter creates the missing 12 scene images locked to your `character_sheet.jpg`
- **Stage 2:** **Lightricks `LTX-Video-0.9.5` (Image-to-Video)** animates **every scene** into a real moving AI video clip (characters move, blink, jet-slide, neon glows, sparks crackle, water blasts!)
  - **Batch & Resume Mode:** Saves every clip to Google Drive (optional) or `/content/` so if Colab disconnects, re-running resumes right where you stopped!
- **Stage 3:** Parallel `edge-tts` English voiceover + word-highlighted yellow/white `.ass` captions + chapter badges
- **Stage 4:** Royalty-free procedural sci-fi BGM + synced SFX normalized to `-16 LUFS`
- **Stage 5:** GPU-accelerated `h264_nvenc` final assembly (**1080p** or **720p**, smooth seamless loops + burned-in captions) → **auto-downloads directly to your iPhone!**

> **Quick Tip for Free T4 Quota:** Run in batches if needed (`BATCH_START = 1, BATCH_END = 7`, then `8–14`, then `15–21`) with `SAVE_TO_GOOGLE_DRIVE = True` so nothing is ever lost!
""")

CELL_SETUP = code(r"""
# @title 1. Check T4 GPU, Batch Controls & Install LTX-Video Dependencies
import gc, shutil, subprocess, sys

print("=== GPU Check ===")
subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv"], check=False)
print("FFmpeg:", shutil.which("ffmpeg"))

# ---- Easy Controls (Tap to change on iPhone) ----
SAVE_TO_GOOGLE_DRIVE = True     # @param {type:"boolean"}
CACHE_MODELS_ON_DRIVE = True    # @param {type:"boolean"}
EPISODE_FOLDER = "WhatIf_ZeroFriction_Ep01"  # @param {type:"string"}
GENERATE_MISSING_IMAGES = True  # @param {type:"boolean"}
ANIMATE_WITH_LTX = True         # @param {type:"boolean"}
BATCH_START = 1                 # @param {type:"integer"}
BATCH_END = 7                   # @param {type:"integer"}
OUTPUT_RESOLUTION = "1280x720"  # @param ["1280x720", "1920x1080"]
LTX_MODEL_ID = "Lightricks/LTX-Video-0.9.5"  # @param ["Lightricks/LTX-Video-0.9.5", "Lightricks/LTX-Video"]
LTX_DTYPE = "float16"           # @param ["float16", "bfloat16"]
LTX_STEPS = 20                  # @param {type:"integer"}
LTX_FRAMES = 65                 # @param [49, 65, 81, 97]
LTX_WIDTH = 704                 # @param [640, 704, 768]
LTX_HEIGHT = 384                # @param [384, 416, 448]

# Install packages (protobuf>=7.36.1 matches latest sentencepiece gencode on Colab Python 3.13)
pkgs = ["edge-tts", "numpy", "scipy", "pillow", "nest_asyncio", "imageio", "imageio-ffmpeg", "sentencepiece", "protobuf>=7.36.1"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--upgrade"] + pkgs, check=True)
if GENERATE_MISSING_IMAGES or ANIMATE_WITH_LTX:
    gpu_pkgs = ["diffusers", "transformers", "accelerate", "safetensors"]
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--upgrade"] + gpu_pkgs, check=True)
subprocess.run(["apt-get", "-qq", "install", "-y", "fonts-dejavu-core", "fonts-liberation"], check=False)

# Persistent Google Drive workspace + shared AI Model Cache (downloads models ONLY ONCE!)
import os
from pathlib import Path
# Fix HuggingFace xet + Google Drive FUSE safetensors 'header too large' corruption bug
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
os.environ["SAFETENSORS_FAST_GPU"] = "0"

if SAVE_TO_GOOGLE_DRIVE:
    try:
        from google.colab import drive
        drive.mount("/content/drive")
        DRIVE_ROOT = Path("/content/drive/MyDrive/WhatIf_Studio")
        WORK = DRIVE_ROOT / "episodes" / EPISODE_FOLDER.strip()
        if CACHE_MODELS_ON_DRIVE:
            CACHE_DIR = DRIVE_ROOT / "AI_Models_Cache"
            HF_CACHE = CACHE_DIR / "huggingface"
            TORCH_CACHE = CACHE_DIR / "torch"
            HF_CACHE.mkdir(parents=True, exist_ok=True)
            TORCH_CACHE.mkdir(parents=True, exist_ok=True)
            os.environ["HF_HOME"] = str(HF_CACHE)
            os.environ["HUGGINGFACE_HUB_CACHE"] = str(HF_CACHE / "hub")
            os.environ["TORCH_HOME"] = str(TORCH_CACHE)
            print(f"Shared AI Model Cache ON (Drive): {HF_CACHE}")
        print(f"Episode folder (Drive): {WORK}")
    except Exception as e:
        print(f"Drive mount skipped ({e}); using temporary /content workspace.")
        WORK = Path("/content/whatif_zero_friction_ltx")
else:
    WORK = Path("/content/whatif_zero_friction_ltx")

ASSETS = WORK / "assets"
I2V_DIR = WORK / "i2v_clips"
AUDIO_DIR = WORK / "audio"
PADDED_DIR = WORK / "audio_padded"
SCENES_OUT = WORK / "scene_videos"
for d in (ASSETS, I2V_DIR, AUDIO_DIR, PADDED_DIR, SCENES_OUT):
    d.mkdir(parents=True, exist_ok=True)
print("Setup complete!")
""")

CELL_LOAD = code(r"""
# @title 2. Load Episode Assets (Private GitHub Secret OR Upload ZIP Pack)
import json, os, shutil, zipfile

GITHUB_REPO_URL = "https://github.com/etikhan36-cloud/whatif-zero-friction-ep1.git"  # @param {type:"string"}

if not (WORK / "script_and_scenes.json").exists():
    if GITHUB_REPO_URL.strip():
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
            found = list(tmp_repo.rglob("script_and_scenes.json"))
            if found:
                src_root = found[0].parent
                shutil.copy2(src_root / "script_and_scenes.json", WORK / "script_and_scenes.json")
                for img in (src_root / "assets").glob("*.jpg"):
                    shutil.copy2(img, ASSETS / img.name)
                print(f"Loaded assets from GitHub: {src_root}")
        else:
            print("Private repo clone needs GITHUB_TOKEN in Colab Secrets (key icon). Falling back to zip upload...")

if not (WORK / "script_and_scenes.json").exists():
    from google.colab import files
    print("Upload 'zero_friction_episode_pack.zip' from your iPhone Files app...")
    uploaded = files.upload()
    zip_name = next((k for k in uploaded if k.endswith(".zip")), None)
    if not zip_name:
        raise ValueError("Please upload zero_friction_episode_pack.zip")
    with zipfile.ZipFile(zip_name, "r") as zf:
        zf.extractall(WORK)
    if not (WORK / "script_and_scenes.json").exists():
        found = list(WORK.rglob("script_and_scenes.json"))
        if found:
            src_root = found[0].parent
            shutil.copy2(src_root / "script_and_scenes.json", WORK / "script_and_scenes.json")
            for img in (src_root / "assets").glob("*.jpg"):
                shutil.copy2(img, ASSETS / img.name)

episode = json.loads((WORK / "script_and_scenes.json").read_text())
scenes = episode["scenes"]
print(f"Loaded: {episode['title']} ({len(scenes)} scenes)")
print("Studio frames present:", sorted(p.name for p in ASSETS.glob("scene_*.jpg")))
""")

CELL_SDXL = code(r"""
# @title 3. Stage A — Generate Missing 12 Scene Frames on T4 GPU (SDXL + IP-Adapter)
import math
from PIL import Image, ImageEnhance
import matplotlib.pyplot as plt

FALLBACK_MAP = {
    "scene_09": ("character_sheet.jpg", "cyan_dawn"),
    "scene_10": ("scene_05.jpg", "warm_pop"),
    "scene_12": ("scene_02.jpg", "red_alert"),
    "scene_13": ("scene_11.jpg", "danger_red"),
    "scene_14": ("scene_03.jpg", "cyan_holo"),
    "scene_15": ("scene_06.jpg", "action_magenta"),
    "scene_16": ("scene_08.jpg", "electric_blue"),
    "scene_17": ("scene_06.jpg", "intense_red"),
    "scene_18": ("scene_03.jpg", "climax_neon"),
    "scene_19": ("scene_07.jpg", "purple_relief"),
    "scene_20": ("character_sheet.jpg", "golden_sunrise"),
    "scene_21": ("scene_04.jpg", "warm_sunset"),
}

missing = [s for s in scenes if not (ASSETS / f"{s['id']}.jpg").exists()]
print(f"Missing frames to generate: {[s['id'] for s in missing]}")

if missing and GENERATE_MISSING_IMAGES:
    try:
        import torch
        from diffusers import AutoencoderKL, StableDiffusionXLPipeline, DPMSolverMultistepScheduler

        print("Loading SDXL Base + fp16 VAE + IP-Adapter on T4 GPU...")
        os.environ["HF_HUB_DISABLE_XET"] = "1"
        try:
            vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
            pipe = StableDiffusionXLPipeline.from_pretrained(
                "stabilityai/stable-diffusion-xl-base-1.0",
                vae=vae,
                torch_dtype=torch.float16,
                variant="fp16",
                use_safetensors=True,
            )
        except Exception as sdxl_err:
            print(f"Drive SDXL cache failed ({sdxl_err}). Retrying on local Colab SSD...")
            local_cache = "/content/hf_local_cache"
            os.makedirs(local_cache, exist_ok=True)
            vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16, cache_dir=local_cache)
            pipe = StableDiffusionXLPipeline.from_pretrained(
                "stabilityai/stable-diffusion-xl-base-1.0",
                vae=vae,
                torch_dtype=torch.float16,
                variant="fp16",
                use_safetensors=True,
                cache_dir=local_cache,
            )
        pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
        # Must load IP-Adapter BEFORE enable_model_cpu_offload()
        pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter_sdxl.bin")
        pipe.set_ip_adapter_scale(0.55)
        pipe.enable_model_cpu_offload()

        ref_img = Image.open(ASSETS / "character_sheet.jpg").convert("RGB").resize((1024, 576))
        style_prefix = (
            "2D cel-shaded cartoon animation frame, glossy jet-black sphere-headed stickman characters, "
            "bright white expressive cartoon eyes, thick crisp black ink outlines, "
            "dark blue neon-lit atmosphere, magenta and cyan rim lighting, clean vector comic style, "
        )
        neg_prompt = (
            "photorealistic, 3d render, blurry, deformed hands, extra limbs, text, letters, words, "
            "watermarks, signature, lowres, human skin tone, realistic faces"
        )

        for idx, s in enumerate(missing):
            out_path = ASSETS / f"{s['id']}.jpg"
            gen = torch.Generator(device="cpu").manual_seed(202700 + idx)
            print(f"[{idx+1}/{len(missing)}] SDXL generating {s['id']}...")
            img = pipe(
                prompt=style_prefix + s["prompt_summary"],
                negative_prompt=neg_prompt,
                ip_adapter_image=ref_img,
                width=1216,
                height=684,
                num_inference_steps=20,
                guidance_scale=6.5,
                generator=gen,
            ).images[0]
            img.resize((1280, 720), Image.Resampling.LANCZOS).save(out_path, quality=94)

        del pipe, vae
        gc.collect()
        torch.cuda.empty_cache()
        print("SDXL unloaded cleanly — VRAM freed for LTX-Video!")
    except Exception as e:
        print(f"SDXL skipped ({e}). Creating styled fallback frames instead.")

for s in scenes:
    dst = ASSETS / f"{s['id']}.jpg"
    if not dst.exists():
        fb_name, mood = FALLBACK_MAP.get(s["id"], ("scene_01.jpg", "cyan_dawn"))
        img = Image.open(ASSETS / fb_name).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
        r, g, b = img.split()
        if "red" in mood or "danger" in mood:
            img = Image.merge("RGB", (r.point(lambda x: min(255, int(x*1.22))), g.point(lambda x: int(x*0.86)), b.point(lambda x: int(x*0.88))))
        elif "golden" in mood or "sunset" in mood:
            img = Image.merge("RGB", (r.point(lambda x: min(255, int(x*1.18))), g.point(lambda x: min(255, int(x*1.06))), b.point(lambda x: int(x*0.74))))
        elif "cyan" in mood or "blue" in mood:
            img = Image.merge("RGB", (r.point(lambda x: int(x*0.80)), g.point(lambda x: min(255, int(x*1.14))), b.point(lambda x: min(255, int(x*1.24)))))
        img.save(dst, quality=93)

print("All 21 starting keyframes are ready!")
""")

motion_json = json.dumps(MOTION_PROMPTS, indent=2)

CELL_LTX = code(
    f"# @title 4. Stage B — Animate Scenes with Real AI Motion (LTX-Video Image-to-Video on T4 GPU)\n"
    f"import gc, os, shutil, time\n"
    f"from pathlib import Path\n"
    f"import numpy as np\n"
    f"from PIL import Image\n"
    f"\n"
    f"# Prevent HuggingFace xet + Google Drive FUSE safetensors 'header too large' bug\n"
    f"os.environ['HF_HUB_DISABLE_XET'] = '1'\n"
    f"os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'\n"
    f"os.environ['SAFETENSORS_FAST_GPU'] = '0'\n"
    f"\n"
    f"MOTION_PROMPTS = {motion_json}\n"
    f"\n"
    r"""
NEG_VIDEO_PROMPT = (
    "static still image, frozen frame, blurry, distorted faces, extra limbs, flickering garbage, "
    "text, letters, watermark, subtitles, black screen, low quality, photorealistic humans"
)

batch_scenes = [s for idx, s in enumerate(scenes, start=1) if BATCH_START <= idx <= BATCH_END]
todo = [s for s in batch_scenes if not (I2V_DIR / f"{s['id']}_ltx.mp4").exists()]
print(f"Batch range: {BATCH_START}..{BATCH_END} | Already done: {len(batch_scenes)-len(todo)} | To animate now: {len(todo)}")

if todo and ANIMATE_WITH_LTX:
    import torch
    from diffusers import LTXImageToVideoPipeline
    from diffusers.utils import export_to_video

    dtype = torch.bfloat16 if LTX_DTYPE == "bfloat16" else torch.float16
    print(f"Loading {LTX_MODEL_ID} ({LTX_DTYPE}) with CPU offload for 15GB T4 VRAM...")

    try:
        pipe = LTXImageToVideoPipeline.from_pretrained(LTX_MODEL_ID, torch_dtype=dtype)
    except Exception as e:
        print(f"Drive cache load failed ({e}). Switching to fast local Colab SSD cache...")
        model_cache_path = os.environ.get("HF_HOME", "")
        if model_cache_path and "AI_Models_Cache" in model_cache_path:
            for path in list(Path(model_cache_path).rglob("*LTX-Video*")):
                if path.is_dir():
                    shutil.rmtree(path, ignore_errors=True)
        local_cache = "/content/hf_local_cache"
        os.makedirs(local_cache, exist_ok=True)
        pipe = LTXImageToVideoPipeline.from_pretrained(
            LTX_MODEL_ID,
            torch_dtype=dtype,
            cache_dir=local_cache,
            force_download=True,
        )

    pipe.enable_model_cpu_offload()
    if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_tiling"):
        try:
            pipe.vae.enable_tiling()
        except Exception:
            pass

    def run_ltx(img_pil, prompt, w, h, n_frames, steps, seed):
        gen = torch.Generator(device="cpu").manual_seed(seed)
        res = pipe(
            image=img_pil,
            prompt=prompt,
            negative_prompt=NEG_VIDEO_PROMPT,
            width=w,
            height=h,
            num_frames=n_frames,
            num_inference_steps=steps,
            guidance_scale=3.0,
            decode_timestep=0.05,
            decode_noise_scale=0.025,
            generator=gen,
        )
        return res.frames[0]

    for i, s in enumerate(todo):
        sid = s["id"]
        out_clip = I2V_DIR / f"{sid}_ltx.mp4"
        t0 = time.time()
        img_in = Image.open(ASSETS / f"{sid}.jpg").convert("RGB").resize((LTX_WIDTH, LTX_HEIGHT), Image.Resampling.LANCZOS)
        prompt = MOTION_PROMPTS.get(sid, "Smooth 2D cartoon animation with subtle camera motion, blinking eyes, glowing neon lights.")
        print(f"[{i+1}/{len(todo)}] Animating {sid} ({LTX_WIDTH}x{LTX_HEIGHT}, {LTX_FRAMES} frames)...")
        try:
            frames = run_ltx(img_in, prompt, LTX_WIDTH, LTX_HEIGHT, LTX_FRAMES, LTX_STEPS, 9000 + i)
            # Sanity check: catch rare fp16 NaN black outputs
            arr = np.asarray(frames[len(frames)//2])
            if arr.mean() < 2.0:
                print(f"  Warning: dark/NaN frame detected on {sid} — retrying with float32 VAE safety...")
                pipe.vae.to(dtype=torch.float32)
                frames = run_ltx(img_in, prompt, LTX_WIDTH, LTX_HEIGHT, max(49, LTX_FRAMES - 16), LTX_STEPS, 9500 + i)
            export_to_video(frames, str(out_clip), fps=24)
            print(f"  Saved {out_clip.name} in {time.time()-t0:.1f}s")
        except Exception as e:
            print(f"  OOM/error on {sid} ({e}). Retrying smaller (640x384, 49 frames)...")
            gc.collect()
            torch.cuda.empty_cache()
            try:
                small_img = img_in.resize((640, 384), Image.Resampling.LANCZOS)
                frames = run_ltx(small_img, prompt, 640, 384, 49, max(18, LTX_STEPS - 4), 9800 + i)
                export_to_video(frames, str(out_clip), fps=24)
                print(f"  Saved smaller {out_clip.name} in {time.time()-t0:.1f}s")
            except Exception as e2:
                print(f"  Skipping {sid} LTX ({e2}) — will use smooth motion fallback in final render.")

        gc.collect()
        torch.cuda.empty_cache()

    del pipe
    gc.collect()
    torch.cuda.empty_cache()
    print("LTX-Video unloaded cleanly — VRAM freed!")

done_clips = sorted(p.name for p in I2V_DIR.glob("*_ltx.mp4"))
print(f"Total animated LTX clips saved ({len(done_clips)}/{len(scenes)}): {done_clips}")
"""
)

CELL_TTS = code(r"""
# @title 5. Stage C — Parallel English Voiceover + Synced Highlighted Captions (Edge-TTS)
import asyncio, json, subprocess
import nest_asyncio
import edge_tts

nest_asyncio.apply()
VOICE = "en-US-AndrewMultilingualNeural"  # @param ["en-US-AndrewMultilingualNeural", "en-US-GuyNeural", "en-US-ChristopherNeural"]
RATE = "+6%"  # @param {type:"string"}
SCENE_GAP_SEC = 0.40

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

def clean_ass(t: str) -> str:
    return t.replace("{", "").replace("}", "").replace("\n", " ")

async def synth_scene(text, out_mp3, meta_json):
    if out_mp3.exists() and meta_json.exists() and out_mp3.stat().st_size > 20000:
        return json.loads(meta_json.read_text())
    for voice in (VOICE, "en-US-GuyNeural", "en-US-ChristopherNeural"):
        try:
            comm = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
            words = []
            tmp = out_mp3.with_suffix(".tmp.mp3")
            with open(tmp, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        st = chunk["offset"] / 10_000_000.0
                        du = chunk["duration"] / 10_000_000.0
                        words.append({"text": chunk["text"], "start": st, "end": st + du})
            if tmp.stat().st_size > 10000:
                tmp.replace(out_mp3)
                meta_json.write_text(json.dumps(words))
                return words
        except Exception as e:
            print(f"  retry {out_mp3.name} ({voice}): {e}")
            await asyncio.sleep(1.0)
    raise RuntimeError(f"TTS failed for {out_mp3.name}")

async def build_all():
    sem = asyncio.Semaphore(6)
    async def one(i, s):
        mp3 = AUDIO_DIR / f"{s['id']}.mp3"
        meta = AUDIO_DIR / f"{s['id']}.words.json"
        async with sem:
            words = await synth_scene(s["narration"], mp3, meta)
        dur = get_duration(mp3)
        print(f"  {s['id']}: {dur:.1f}s ({len(words)} words)")
        return i, s, mp3, words, dur
    res = await asyncio.gather(*(one(i, s) for i, s in enumerate(scenes)))
    res.sort(key=lambda x: x[0])
    tl, cur = [], 0.0
    for i, s, mp3, words, dur in res:
        cd = dur + SCENE_GAP_SEC
        tl.append({"index": i, "id": s["id"], "chapter": s["chapter"], "sfx": s.get("sfx", []),
                   "motion": s.get("motion", "zoom_in"), "start": cur, "voice_dur": dur,
                   "clip_dur": cd, "audio_path": str(mp3), "words": words})
        cur += cd
    return tl, cur

timeline, total_duration = asyncio.get_event_loop().run_until_complete(build_all())
(WORK / "timeline.json").write_text(json.dumps(timeline, indent=2))
print(f"Total runtime: {int(total_duration//60)}m {int(total_duration%60):02d}s")

out_w, out_h = map(int, OUTPUT_RESOLUTION.split("x"))
font_sz = 60 if out_w >= 1920 else 42
badge_sz = 30 if out_w >= 1920 else 21
margin_v = 72 if out_w >= 1920 else 48

ass_header = f'''[Script Info]
ScriptType: v4.00+
PlayResX: {out_w}
PlayResY: {out_h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,{font_sz},&H00FFFFFF,&H0015E6FF,&H00120A08,&H80000000,-1,0,0,0,100,100,0.8,0,1,5,2.5,2,80,80,{margin_v},1
Style: Badge,DejaVu Sans,{badge_sz},&H0015E6FF,&H00FFFFFF,&H00140A08,&HA0000000,-1,0,0,0,100,100,1.2,0,3,8,0,7,40,40,32,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
events, prev_ch, ch_n = [], None, 0
for item in timeline:
    t0 = item["start"]
    if item["chapter"] != prev_ch:
        ch_n += 1
        prev_ch = item["chapter"]
        be = min(t0 + 4.0, t0 + item["clip_dur"] - 0.1)
        lbl = f"  {ch_n:02d}  |  {item['chapter'].upper()}  "
        events.append(rf"Dialogue: 1,{ass_time(t0+0.15)},{ass_time(be)},Badge,,0,0,0,,{{\fad(220,400)}}{clean_ass(lbl)}")
    words = item["words"]
    for k in range(0, len(words), 5):
        chunk = words[k:k+5]
        for ai, aw in enumerate(chunk):
            ws = t0 + aw["start"]
            we = t0 + (chunk[ai+1]["start"] if ai+1 < len(chunk) else aw["end"] + 0.12)
            parts = []
            for j, w in enumerate(chunk):
                txt = clean_ass(w["text"])
                if j == ai:
                    parts.append(r"{\c&H0015E6FF&\fscx108\fscy108}" + txt + r"{\c&H00FFFFFF&\fscx100\fscy100}")
                else:
                    parts.append(txt)
            events.append(f"Dialogue: 0,{ass_time(ws)},{ass_time(we)},Cap,,0,0,0,,{' '.join(parts)}")

ass_path = WORK / "captions.ass"
ass_path.write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
print(f"Captions ready: {len(events)} events")
""")

CELL_AUDIO = code(r"""
# @title 6. Stage D — Procedural Sci-Fi BGM + Synced SFX + Master Mix (-16 LUFS)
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
    if i0 < 0 or i0 >= len(buf):
        return
    i1 = min(len(buf), i0 + len(clip))
    buf[i0:i1] += clip[:i1-i0] * gain

t_all = np.linspace(0, total_samples / SR, total_samples, endpoint=False)
bgm = np.zeros(total_samples, dtype=np.float32)

ACTS = [
    (0, 3, [110.0, 130.81, 164.81, 220.0], 0.085, 0.50),
    (4, 9, [130.81, 164.81, 196.0, 246.94], 0.080, 1.80),
    (10, 17, [82.41, 123.47, 130.81, 164.81], 0.115, 2.40),
    (18, 20, [130.81, 164.81, 196.0, 261.63], 0.095, 0.40),
]
for s_i, e_i, freqs, amp, pulse in ACTS:
    a0 = timeline[s_i]["start"]
    last = timeline[min(e_i, len(timeline)-1)]
    a1 = last["start"] + last["clip_dur"]
    i0, i1 = int(a0 * SR), min(total_samples, int(a1 * SR))
    st = t_all[i0:i1] - a0
    pad = np.zeros_like(st)
    for k, f in enumerate(freqs):
        pad += np.sin(2*np.pi*f*st + k*0.7) * 0.25 + np.sin(2*np.pi*(f*2.003)*st) * 0.06
    pad = pad * (0.78 + 0.22*np.sin(2*np.pi*pulse*st)) * amp
    fade = min(int(1.6*SR), len(pad)//4)
    if fade > 0:
        pad[:fade] *= np.linspace(0, 1, fade)
        pad[-fade:] *= np.linspace(1, 0, fade)
    bgm[i0:i1] += pad.astype(np.float32)
bgm = lowpass(bgm, 950).astype(np.float32)

rng = np.random.default_rng(42)
def make_sfx(name):
    if "beep" in name or "chime" in name:
        d = 0.42; tt = np.linspace(0, d, int(SR*d), endpoint=False)
        f0 = 880 if "alarm" in name else (523 if "warm" in name else 660)
        return ((np.sin(2*np.pi*f0*tt) + 0.5*np.sin(2*np.pi*f0*1.5*tt)) * np.exp(-tt*7.5)).astype(np.float32) * 0.24
    if "whoosh" in name or "wind" in name or "air" in name:
        d = 0.75; n = rng.standard_normal(int(SR*d)).astype(np.float32)
        return lowpass(n * np.hanning(len(n)), 1400).astype(np.float32) * 0.30
    if "horn" in name:
        d = 0.9; tt = np.linspace(0, d, int(SR*d), endpoint=False)
        return lowpass((np.sin(2*np.pi*185*tt)+0.6*np.sin(2*np.pi*233*tt))*np.hanning(len(tt)), 800).astype(np.float32)*0.26
    if "magnetic" in name or "power" in name or "rumble" in name:
        d = 1.4; tt = np.linspace(0, d, int(SR*d), endpoint=False); f = np.linspace(65, 195, len(tt))
        return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(tt))).astype(np.float32)*0.30
    if "pop" in name or "suction" in name or "zip" in name:
        d = 0.22; tt = np.linspace(0, d, int(SR*d), endpoint=False); f = np.linspace(220, 720, len(tt))
        return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*14)).astype(np.float32)*0.28
    if "water" in name or "splash" in name:
        d = 1.0; n = rng.standard_normal(int(SR*d)).astype(np.float32)
        return lowpass(n*np.hanning(len(n)), 2200).astype(np.float32)*0.22
    if "cheer" in name:
        d = 1.6; n = rng.standard_normal(int(SR*d)).astype(np.float32)
        return lowpass(n*np.hanning(len(n)), 1100).astype(np.float32)*0.16
    d = 0.35; tt = np.linspace(0, d, int(SR*d), endpoint=False)
    return ((np.sin(2*np.pi*320*tt*np.exp(-tt*5))+0.2*rng.standard_normal(len(tt)))*np.exp(-tt*9)).astype(np.float32)*0.20

sfx_bus = np.zeros(total_samples, dtype=np.float32)
for item in timeline:
    for idx_s, sn in enumerate(item["sfx"]):
        add_clip(sfx_bus, make_sfx(sn), item["start"] + 0.12 + idx_s*0.85, gain=0.9)

bed_wav = WORK / "bed.wav"
wavfile.write(bed_wav, SR, (np.clip(bgm + sfx_bus, -0.95, 0.95)*32767).astype(np.int16))

vlist = WORK / "voice_list.txt"
with open(vlist, "w") as lf:
    for item in timeline:
        pw = PADDED_DIR / f"{item['id']}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", item["audio_path"],
                        "-af", f"apad=pad_dur={SCENE_GAP_SEC}", "-ar", str(SR), "-ac", "1", str(pw)], check=True)
        lf.write(f"file '{pw}'\n")
voice_wav = WORK / "voice.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(vlist),
                "-ar", str(SR), "-ac", "1", str(voice_wav)], check=True)

master_audio = WORK / "master_audio.wav"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(voice_wav), "-i", str(bed_wav),
    "-filter_complex",
    "[0:a]asplit=2[vo][sc];"
    "[1:a][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[ducked];"
    "[vo][ducked]amix=inputs=2:duration=first:weights=1.0 0.55[mixed];"
    "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
    "-map", "[out]", "-ar", str(SR), "-ac", "2", str(master_audio)
], check=True)
print(f"Master audio ready: {get_duration(master_audio):.1f}s")
""")

CELL_RENDER = code(r"""
# @title 7. Stage E — Assemble Animated LTX Clips + Captions on T4 GPU (h264_nvenc)
out_w, out_h = map(int, OUTPUT_RESOLUTION.split("x"))
FPS = 24

enc_check = subprocess.run(["ffmpeg", "-encoders"], capture_output=True, text=True)
HAS_NVENC = "h264_nvenc" in enc_check.stdout
if HAS_NVENC:
    probe = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.2",
                            "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True)
    HAS_NVENC = (probe.returncode == 0)

VIDEO_CODEC = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "20"] if HAS_NVENC else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
print(f"Encoder: {'NVIDIA T4 h264_nvenc (GPU!)' if HAS_NVENC else 'libx264 fallback'}")

concat_list = WORK / "scene_videos_list.txt"
with open(concat_list, "w") as lf:
    for item in timeline:
        sid = item["id"]
        dur = item["clip_dur"]
        ltx_clip = I2V_DIR / f"{sid}_ltx.mp4"
        out_vid = SCENES_OUT / f"{sid}_final.mp4"
        fade_out = max(0.1, dur - 0.22)

        if ltx_clip.exists() and ltx_clip.stat().st_size > 20000:
            # Build smooth seamless forward+reverse boomerang loop (zero jump cuts!) stretched slightly to feel silky
            boom = SCENES_OUT / f"{sid}_boom.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(ltx_clip),
                "-filter_complex",
                f"[0:v]setpts=1.35*PTS,scale={out_w}:{out_h}:force_original_aspect_ratio=increase,crop={out_w}:{out_h},split[a][b];"
                f"[b]reverse[br];[a][br]concat=n=2:v=1:a=0,fps={FPS},format=yuv420p[v]",
                "-map", "[v]"
            ] + VIDEO_CODEC + ["-an", str(boom)], check=True)
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-stream_loop", "-1", "-i", str(boom),
                "-t", f"{dur:.3f}",
                "-vf", f"fade=t=in:st=0:d=0.18,fade=t=out:st={fade_out:.2f}:d=0.18,format=yuv420p",
                "-r", str(FPS),
            ] + VIDEO_CODEC + ["-an", str(out_vid)], check=True)
            print(f"  {sid}: REAL LTX-Video animation ({dur:.1f}s)")
        else:
            # Fallback smooth Ken Burns motion if a clip was outside the batch range
            img_path = ASSETS / f"{sid}.jpg"
            frames = int(round(dur * FPS))
            vf = (f"scale={int(out_w*1.2)}:{int(out_h*1.2)}:force_original_aspect_ratio=increase,"
                  f"crop={int(out_w*1.2)}:{int(out_h*1.2)},"
                  f"zoompan=z='min(1.0+0.14*(on/{max(2,frames)}),1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={out_w}x{out_h}:fps={FPS},"
                  f"fade=t=in:st=0:d=0.18,fade=t=out:st={fade_out:.2f}:d=0.18,format=yuv420p")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img_path),
                            "-vf", vf, "-frames:v", str(frames), "-r", str(FPS)] + VIDEO_CODEC + ["-an", str(out_vid)], check=True)
            print(f"  {sid}: Ken Burns fallback ({dur:.1f}s)")
        lf.write(f"file '{out_vid}'\n")

raw_video = WORK / "animated_raw.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_video)], check=True)

final_mp4 = WORK / f"Infinite_IQ_Zero_Friction_LTX_{out_h}p.mp4"
ass_esc = str(ass_path).replace(":", r"\:")
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(raw_video), "-i", str(master_audio),
    "-vf", f"ass='{ass_esc}'",
    "-map", "0:v:0", "-map", "1:a:0",
] + VIDEO_CODEC + ["-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final_mp4)], check=True)

print(f"\nDONE! Final animated MP4: {final_mp4} ({final_mp4.stat().st_size/(1024*1024):.1f} MB)")
""")

CELL_EXPORT = code(r"""
# @title 8. Preview & Download Directly to Your iPhone (No GitHub Video Upload!)
from IPython.display import display, Image as IPyImage
from google.colab import files

thumb = ASSETS / "thumbnail.jpg"
if thumb.exists():
    display(IPyImage(filename=str(thumb), width=600))

print(f"File: {final_mp4.name} | Size: {final_mp4.stat().st_size/(1024*1024):.1f} MB | Runtime: {int(total_duration//60)}m {int(total_duration%60):02d}s")
files.download(str(final_mp4))
if thumb.exists():
    files.download(str(thumb))
""")

CELL_DONE = md("""
---
### Finished! Important Cleanup Step:
- **Runtime -> Disconnect and delete runtime** right after your `.mp4` downloads so you never waste free Colab T4 GPU quota!
- If you ran in batches (`1-7`, `8-14`, `15-21`), just change `BATCH_START` / `BATCH_END` in Cell 1 next time — already finished clips on Google Drive are skipped automatically!
""")

cells = [CELL_INTRO, CELL_SETUP, CELL_LOAD, CELL_SDXL, CELL_LTX, CELL_TTS, CELL_AUDIO, CELL_RENDER, CELL_EXPORT, CELL_DONE]

for idx, c in enumerate(cells):
    if c["cell_type"] == "code":
        ast.parse("".join(c["source"]))
        print(f"Cell {idx}: Python syntax OK")

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
        "accelerator": "GPU",
        "colab": {"name": "Infinite_IQ_Zero_Friction_LTX_ANIMATED.ipynb", "provenance": [], "gpuType": "T4"},
    },
    "cells": cells,
}

OUT.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"Wrote valid LTX-Video notebook: {OUT} ({OUT.stat().st_size/1024:.1f} KB)")
