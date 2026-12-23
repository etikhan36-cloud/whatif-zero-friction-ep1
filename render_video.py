import asyncio
import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, lfilter

WORK = Path("/home/antigravity/whatif-zero-friction")
ASSETS = WORK / "assets"
PREPARED = WORK / "scenes_prepared"
AUDIO_DIR = WORK / "audio"
PADDED_DIR = WORK / "audio_padded"
CLIPS_DIR = WORK / "clips"

for d in (PREPARED, AUDIO_DIR, PADDED_DIR, CLIPS_DIR):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
FPS = 30
SCENE_GAP_SEC = 0.45
VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+6%"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Mapping for scenes without dedicated art yet: distinct crop + color grade + optional science HUD badge
VARIANT_CONFIG = {
    "scene_09": ("character_sheet.jpg", (0.0, 0.0, 1.0, 1.0), "cyan_dawn", "SUCTION BOOTS READY"),
    "scene_10": ("scene_05.jpg", (0.48, 0.05, 1.0, 0.96), "warm_cafe", None),
    "scene_12": ("scene_02.jpg", (0.28, 0.14, 0.92, 0.72), "red_alert", "2° SLOPE  •  74 km/h IN 60s"),
    "scene_13": ("scene_11.jpg", (0.35, 0.05, 1.0, 0.92), "danger_red", "95s TO IMPACT"),
    "scene_14": ("scene_03.jpg", (0.02, 0.02, 0.98, 0.98), "holo_cyan", "EDDY-CURRENT BRAKE  •  LENZ'S LAW"),
    "scene_15": ("scene_06.jpg", (0.35, 0.04, 1.0, 0.95), "action_magenta", "60s SCAVENGE"),
    "scene_16": ("scene_08.jpg", (0.06, 0.08, 0.94, 0.98), "electric_blue", "50s LEFT  •  COPPER + MAGNETS"),
    "scene_17": ("scene_06.jpg", (0.0, 0.04, 0.72, 0.96), "intense_red", "20s LEFT  •  50+ km/h"),
    "scene_18": ("scene_03.jpg", (0.0, 0.0, 1.0, 1.0), "climax_neon", "70  →  40  →  20  →  5 km/h"),
    "scene_19": ("scene_07.jpg", (0.46, 0.04, 1.0, 0.98), "purple_relief", "STOPPED  •  2 INCHES TO SPARE"),
    "scene_20": ("character_sheet.jpg", (0.02, 0.04, 0.98, 0.98), "golden_sunrise", "FRICTION RESTORED"),
    "scene_21": ("scene_04.jpg", (0.08, 0.08, 0.92, 0.96), "warm_ending", None),
}

HUD_OVERLAYS_EXISTING = {
    "scene_08": "101.3 kPa AIR PRESSURE  •  ~81 kg DOWNWARD FORCE",
}


def grade_image(img: Image.Image, mood: str) -> Image.Image:
    r, g, b = img.split()
    if mood == "cyan_dawn":
        r = r.point(lambda x: int(x * 0.88))
        g = g.point(lambda x: min(255, int(x * 1.08)))
        b = b.point(lambda x: min(255, int(x * 1.18)))
    elif mood == "warm_cafe":
        r = r.point(lambda x: min(255, int(x * 1.12)))
        g = g.point(lambda x: min(255, int(x * 1.02)))
        b = b.point(lambda x: int(x * 0.90))
    elif mood in ("red_alert", "danger_red", "intense_red"):
        r = r.point(lambda x: min(255, int(x * 1.24)))
        g = g.point(lambda x: int(x * 0.86))
        b = b.point(lambda x: int(x * 0.88))
    elif mood in ("holo_cyan", "electric_blue"):
        r = r.point(lambda x: int(x * 0.78))
        g = g.point(lambda x: min(255, int(x * 1.16)))
        b = b.point(lambda x: min(255, int(x * 1.28)))
    elif mood == "action_magenta":
        r = r.point(lambda x: min(255, int(x * 1.18)))
        g = g.point(lambda x: int(x * 0.86))
        b = b.point(lambda x: min(255, int(x * 1.22)))
    elif mood == "climax_neon":
        img = ImageEnhance.Contrast(img).enhance(1.22)
        return ImageEnhance.Color(img).enhance(1.32)
    elif mood == "purple_relief":
        r = r.point(lambda x: min(255, int(x * 1.06)))
        g = g.point(lambda x: int(x * 0.92))
        b = b.point(lambda x: min(255, int(x * 1.20)))
    elif mood in ("golden_sunrise", "warm_ending"):
        r = r.point(lambda x: min(255, int(x * 1.20)))
        g = g.point(lambda x: min(255, int(x * 1.06)))
        b = b.point(lambda x: int(x * 0.74))
    out = Image.merge("RGB", (r, g, b))
    return ImageEnhance.Contrast(out).enhance(1.08)


def draw_hud_pill(img: Image.Image, text: str, mood: str = "cyan") -> Image.Image:
    base = img.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    try:
        font = ImageFont.truetype(FONT_BOLD, 32)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 28, 14
    x0 = (base.width - tw) // 2 - pad_x
    y0 = 42
    x1 = x0 + tw + pad_x * 2
    y1 = y0 + th + pad_y * 2

    accent = (255, 76, 98, 255) if "red" in mood or "danger" in mood else (
        (255, 212, 48, 255) if "golden" in mood else (0, 232, 255, 255)
    )
    draw.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(10, 14, 28, 210), outline=accent, width=4)
    draw.text((x0 + pad_x, y0 + pad_y - 2), text, font=font, fill=(255, 255, 255, 255))
    return Image.alpha_composite(base, overlay).convert("RGB")


def prepare_all_scenes(scenes):
    print("=== Step 1: Preparing 21 16:9 Scene Visuals ===")
    for s in scenes:
        sid = s["id"]
        src_direct = ASSETS / f"{sid}.jpg"
        dst = PREPARED / f"{sid}.jpg"
        if src_direct.exists():
            img = Image.open(src_direct).convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
            hud = HUD_OVERLAYS_EXISTING.get(sid)
            if hud:
                img = draw_hud_pill(img, hud, "cyan")
            img.save(dst, quality=94)
            print(f"  {sid}: studio frame ({src_direct.name})")
        else:
            src_name, crop_box, mood, hud = VARIANT_CONFIG[sid]
            src_path = ASSETS / src_name
            img = Image.open(src_path).convert("RGB")
            w, h = img.size
            box = (int(crop_box[0] * w), int(crop_box[1] * h), int(crop_box[2] * w), int(crop_box[3] * h))
            img = img.crop(box).resize((1920, 1080), Image.Resampling.LANCZOS)
            img = grade_image(img, mood)
            if hud:
                img = draw_hud_pill(img, hud, mood)
            img.save(dst, quality=94)
            print(f"  {sid}: styled variant of {src_name} ({mood})")


def get_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def clean_ass_text(t: str) -> str:
    return t.replace("{", "").replace("}", "").replace("\n", " ")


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


async def build_tts(scenes):
    print("\n=== Step 2: Generating Edge-TTS Voiceover + Word Timestamps ===")
    timeline = []
    cursor = 0.0
    for i, s in enumerate(scenes):
        out_mp3 = AUDIO_DIR / f"{s['id']}.mp3"
        try:
            words = await synth_scene(s["narration"], out_mp3, VOICE)
        except Exception as e:
            print(f"  Primary voice failed on {s['id']} ({e}), trying en-US-GuyNeural...")
            words = await synth_scene(s["narration"], out_mp3, "en-US-GuyNeural")
        dur = get_duration(out_mp3)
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
        print(f"  {s['id']}: {dur:.2f}s ({len(words)} words)")
        cursor += clip_dur
    return timeline, cursor


def write_ass(timeline):
    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,62,&H00FFFFFF,&H0015E6FF,&H00120A08,&H80000000,-1,0,0,0,100,100,1,0,1,5.5,3,2,90,90,72,1
Style: Badge,DejaVu Sans,30,&H0015E6FF,&H00FFFFFF,&H00140A08,&HA0000000,-1,0,0,0,100,100,1.2,0,3,10,0,7,48,48,38,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    prev_chapter = None
    ch_num = 0
    for item in timeline:
        t0 = item["start"]
        if item["chapter"] != prev_chapter:
            ch_num += 1
            prev_chapter = item["chapter"]
            badge_end = min(t0 + 4.0, t0 + item["clip_dur"] - 0.1)
            label = f"  {ch_num:02d}  |  {item['chapter'].upper()}  "
            events.append(
                rf"Dialogue: 1,{ass_time(t0 + 0.15)},{ass_time(badge_end)},Badge,,0,0,0,,{{\fad(250,450)}}{clean_ass_text(label)}"
            )
        words = item["words"]
        for k in range(0, len(words), 5):
            chunk = words[k:k + 5]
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
                events.append(f"Dialogue: 0,{ass_time(ws)},{ass_time(we)},Cap,,0,0,0,,{' '.join(parts)}")

    ass_path = WORK / "captions.ass"
    ass_path.write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
    print(f"  Wrote {len(events)} synced caption events to captions.ass")
    return ass_path


def lowpass(sig, cutoff, order=3):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), btype="low")
    return lfilter(b, a, sig)


def add_clip(buf, clip, start_sec, gain=1.0):
    i0 = int(start_sec * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    i1 = min(len(buf), i0 + len(clip))
    buf[i0:i1] += clip[:i1 - i0] * gain


def build_master_audio(timeline, total_duration):
    print("\n=== Step 3: Synthesizing Copyright-Free BGM + SFX + Loudnorm (-16 LUFS) ===")
    total_samples = int((total_duration + 1.5) * SR)
    t_all = np.linspace(0, total_samples / SR, total_samples, endpoint=False)
    bgm = np.zeros(total_samples, dtype=np.float32)

    acts = [
        (0, 3, [110.0, 130.81, 164.81, 220.0], 0.085, 0.50),
        (4, 9, [130.81, 164.81, 196.0, 246.94], 0.080, 1.80),
        (10, 17, [82.41, 123.47, 130.81, 164.81], 0.115, 2.40),
        (18, 20, [130.81, 164.81, 196.0, 261.63], 0.095, 0.40),
    ]
    for s_idx, e_idx, freqs, amp, pulse_hz in acts:
        a0 = timeline[s_idx]["start"]
        last = timeline[min(e_idx, len(timeline) - 1)]
        a1 = last["start"] + last["clip_dur"]
        i0 = int(a0 * SR)
        i1 = min(total_samples, int(a1 * SR))
        seg_t = t_all[i0:i1] - a0
        pad = np.zeros_like(seg_t)
        for k, f in enumerate(freqs):
            pad += np.sin(2 * np.pi * f * seg_t + k * 0.7) * 0.25
            pad += np.sin(2 * np.pi * (f * 2.003) * seg_t) * 0.06
        pad = pad * (0.78 + 0.22 * np.sin(2 * np.pi * pulse_hz * seg_t)) * amp
        fade = min(int(1.8 * SR), len(pad) // 4)
        if fade > 0:
            pad[:fade] *= np.linspace(0, 1, fade)
            pad[-fade:] *= np.linspace(1, 0, fade)
        bgm[i0:i1] += pad.astype(np.float32)

    bgm = lowpass(bgm, 950).astype(np.float32)
    rng = np.random.default_rng(42)

    def make_sfx(name: str):
        if "beep" in name or "chime" in name:
            d = 0.42
            tt = np.linspace(0, d, int(SR * d), endpoint=False)
            f0 = 880 if "alarm" in name else (523 if "warm" in name else 660)
            return ((np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * tt)) * np.exp(-tt * 7.5)).astype(np.float32) * 0.24
        if "whoosh" in name or "wind" in name or "air" in name:
            d = 0.75
            noise = rng.standard_normal(int(SR * d)).astype(np.float32)
            return lowpass(noise * np.hanning(len(noise)), 1400).astype(np.float32) * 0.30
        if "horn" in name:
            d = 0.9
            tt = np.linspace(0, d, int(SR * d), endpoint=False)
            return lowpass((np.sin(2 * np.pi * 185 * tt) + 0.6 * np.sin(2 * np.pi * 233 * tt)) * np.hanning(len(tt)), 800).astype(np.float32) * 0.26
        if "magnetic" in name or "power" in name or "rumble" in name:
            d = 1.4
            tt = np.linspace(0, d, int(SR * d), endpoint=False)
            f = np.linspace(65, 195, len(tt))
            return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(tt))).astype(np.float32) * 0.30
        if "pop" in name or "suction" in name or "zip" in name:
            d = 0.22
            tt = np.linspace(0, d, int(SR * d), endpoint=False)
            f = np.linspace(220, 720, len(tt))
            return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14)).astype(np.float32) * 0.28
        if "water" in name or "splash" in name:
            d = 1.0
            noise = rng.standard_normal(int(SR * d)).astype(np.float32)
            return lowpass(noise * np.hanning(len(noise)), 2200).astype(np.float32) * 0.22
        if "cheer" in name:
            d = 1.6
            noise = rng.standard_normal(int(SR * d)).astype(np.float32)
            return lowpass(noise * np.hanning(len(noise)), 1100).astype(np.float32) * 0.16
        d = 0.35
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        return ((np.sin(2 * np.pi * 320 * tt * np.exp(-tt * 5)) + 0.2 * rng.standard_normal(len(tt))) * np.exp(-tt * 9)).astype(np.float32) * 0.20

    sfx_bus = np.zeros(total_samples, dtype=np.float32)
    for item in timeline:
        for idx_s, sfx_name in enumerate(item["sfx"]):
            add_clip(sfx_bus, make_sfx(sfx_name), item["start"] + 0.12 + idx_s * 0.85, gain=0.9)

    bed_wav = WORK / "bed.wav"
    wavfile.write(bed_wav, SR, (np.clip(bgm + sfx_bus, -0.95, 0.95) * 32767).astype(np.int16))

    voice_list = WORK / "voice_list.txt"
    with open(voice_list, "w") as lf:
        for item in timeline:
            pad_wav = PADDED_DIR / f"{item['id']}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-i", item["audio_path"],
                "-af", f"apad=pad_dur={SCENE_GAP_SEC}",
                "-ar", str(SR), "-ac", "1", str(pad_wav),
            ], check=True)
            lf.write(f"file '{pad_wav}'\n")

    voice_wav = WORK / "voice.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(voice_list),
        "-ar", str(SR), "-ac", "1", str(voice_wav),
    ], check=True)

    master_audio = WORK / "master_audio.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice_wav), "-i", str(bed_wav),
        "-filter_complex",
        "[0:a]asplit=2[vo][sc];"
        "[1:a][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[ducked];"
        "[vo][ducked]amix=inputs=2:duration=first:weights=1.0 0.55[mixed];"
        "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", str(SR), "-ac", "2", str(master_audio),
    ], check=True)
    print(f"  Master audio ready: {get_duration(master_audio):.1f}s")
    return master_audio


def motion_filter(motion: str, frames: int) -> str:
    n = max(2, frames)
    base = "scale=2304:1296:force_original_aspect_ratio=increase,crop=2304:1296,"
    if motion == "zoom_in_fast":
        zp = f"zoompan=z='min(1.0+0.18*(on/{n}),1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "zoom_in_dramatic":
        zp = f"zoompan=z='min(1.0+0.24*(on/{n}),1.24)':x='iw/2-(iw/zoom/2)':y='ih*0.44-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion in ("zoom_out", "zoom_out_slow"):
        zp = f"zoompan=z='max(1.16-0.16*(on/{n}),1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_right":
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_left":
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "pan_up":
        zp = f"zoompan=z='1.13':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{n})':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "shake_heavy":
        zp = f"zoompan=z='min(1.08+0.12*(on/{n}),1.20)':x='iw/2-(iw/zoom/2)+16*sin(on*1.9)':y='ih/2-(ih/zoom/2)+10*cos(on*2.3)':d={n}:s=1920x1080:fps={FPS}"
    elif motion == "shake_medium":
        zp = f"zoompan=z='min(1.06+0.10*(on/{n}),1.16)':x='iw/2-(iw/zoom/2)+9*sin(on*1.5)':y='ih/2-(ih/zoom/2)+6*cos(on*1.8)':d={n}:s=1920x1080:fps={FPS}"
    else:
        zp = f"zoompan=z='min(1.0+0.10*(on/{n}),1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    fade_out = max(0.1, (frames / FPS) - 0.22)
    return base + zp + f",fade=t=in:st=0:d=0.20,fade=t=out:st={fade_out:.2f}:d=0.20,format=yuv420p"


def render_clip(item):
    img_path = PREPARED / f"{item['id']}.jpg"
    clip_path = CLIPS_DIR / f"{item['id']}.mp4"
    frames = int(round(item["clip_dur"] * FPS))
    vf = motion_filter(item["motion"], frames)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-i", str(img_path),
        "-vf", vf,
        "-frames:v", str(frames),
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-threads", "1",
        "-an", str(clip_path),
    ], check=True)
    return f"  Rendered {clip_path.name} ({item['clip_dur']:.1f}s)"


def main():
    episode = json.loads((WORK / "script_and_scenes.json").read_text())
    scenes = episode["scenes"]
    prepare_all_scenes(scenes)
    timeline, total_duration = asyncio.run(build_tts(scenes))
    (WORK / "timeline.json").write_text(json.dumps(timeline, indent=2))
    print(f"  Total runtime: {int(total_duration // 60)}m {int(total_duration % 60):02d}s ({total_duration:.1f}s)")
    ass_path = write_ass(timeline)
    master_audio = build_master_audio(timeline, total_duration)

    print("\n=== Step 4: Rendering 21 Scene Clips (1080p 30fps, 4 Parallel Workers) ===")
    with ThreadPoolExecutor(max_workers=4) as ex:
        for msg in ex.map(render_clip, timeline):
            print(msg)

    concat_list = WORK / "clips_list.txt"
    with open(concat_list, "w") as lf:
        for item in timeline:
            lf.write(f"file '{CLIPS_DIR / (item['id'] + '.mp4')}'\n")

    raw_concat = WORK / "concat_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy", str(raw_concat),
    ], check=True)

    print("\n=== Step 5: Burning Synced Subtitles + Muxing Final 1080p MP4 ===")
    final_mp4 = WORK / "zero_friction_episode_01_1080p.mp4"
    ass_esc = str(ass_path).replace(":", r"\:")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_concat),
        "-i", str(master_audio),
        "-vf", f"ass='{ass_esc}'",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ], check=True)

    size_mb = final_mp4.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! Final video: {final_mp4} ({size_mb:.2f} MB, {get_duration(final_mp4):.1f}s)")


if __name__ == "__main__":
    main()
