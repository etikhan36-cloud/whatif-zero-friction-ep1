import asyncio
import json
import subprocess
import time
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
AUDIO_DIR = WORK / "audio_fast"
PADDED_DIR = WORK / "audio_padded_fast"
CLIPS_DIR = WORK / "clips_fast"

for d in (PREPARED, AUDIO_DIR, PADDED_DIR, CLIPS_DIR):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
FPS = 24
W, H = 1280, 720
SCENE_GAP_SEC = 0.40
VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+6%"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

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
        font = ImageFont.truetype(FONT_BOLD, 24)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 22, 10
    x0 = (base.width - tw) // 2 - pad_x
    y0 = 26
    x1 = x0 + tw + pad_x * 2
    y1 = y0 + th + pad_y * 2
    accent = (255, 76, 98, 255) if "red" in mood or "danger" in mood else (
        (255, 212, 48, 255) if "golden" in mood else (0, 232, 255, 255)
    )
    draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(10, 14, 28, 215), outline=accent, width=3)
    draw.text((x0 + pad_x, y0 + pad_y - 2), text, font=font, fill=(255, 255, 255, 255))
    return Image.alpha_composite(base, overlay).convert("RGB")


def prepare_all_scenes(scenes):
    print("[1/5] Preparing 21 720p scene visuals...", flush=True)
    for s in scenes:
        sid = s["id"]
        src_direct = ASSETS / f"{sid}.jpg"
        dst = PREPARED / f"{sid}_720p.jpg"
        if src_direct.exists():
            img = Image.open(src_direct).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
            hud = HUD_OVERLAYS_EXISTING.get(sid)
            if hud:
                img = draw_hud_pill(img, hud, "cyan")
        else:
            src_name, crop_box, mood, hud = VARIANT_CONFIG[sid]
            img = Image.open(ASSETS / src_name).convert("RGB")
            iw, ih = img.size
            box = (int(crop_box[0] * iw), int(crop_box[1] * ih), int(crop_box[2] * iw), int(crop_box[3] * ih))
            img = img.crop(box).resize((W, H), Image.Resampling.LANCZOS)
            img = grade_image(img, mood)
            if hud:
                img = draw_hud_pill(img, hud, mood)
        img.save(dst, quality=92)
    print("  All 21 visuals ready.", flush=True)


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


async def synth_one_with_retry(text: str, out_mp3: Path, meta_json: Path):
    if out_mp3.exists() and meta_json.exists() and out_mp3.stat().st_size > 40000:
        words = json.loads(meta_json.read_text())
        if words:
            return words
    for voice in (VOICE, "en-US-GuyNeural", "en-US-ChristopherNeural"):
        try:
            comm = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
            words = []
            tmp_mp3 = out_mp3.with_suffix(".tmp.mp3")
            with open(tmp_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        start = chunk["offset"] / 10_000_000.0
                        dur = chunk["duration"] / 10_000_000.0
                        words.append({"text": chunk["text"], "start": start, "end": start + dur})
            if tmp_mp3.stat().st_size > 10000:
                tmp_mp3.replace(out_mp3)
                meta_json.write_text(json.dumps(words))
                return words
        except Exception as e:
            print(f"    retry {out_mp3.name} ({voice}): {e}", flush=True)
            await asyncio.sleep(1.0)
    raise RuntimeError(f"Failed TTS for {out_mp3.name}")


async def build_tts_parallel(scenes):
    t0 = time.time()
    print("[2/5] Generating English voiceover + word timings (7 parallel streams)...", flush=True)
    sem = asyncio.Semaphore(7)

    async def worker(i, s):
        out_mp3 = AUDIO_DIR / f"{s['id']}.mp3"
        meta_json = AUDIO_DIR / f"{s['id']}.words.json"
        async with sem:
            words = await synth_one_with_retry(s["narration"], out_mp3, meta_json)
        dur = get_duration(out_mp3)
        print(f"  {s['id']}: {dur:.1f}s ({len(words)} words)", flush=True)
        return i, s, out_mp3, words, dur

    results = await asyncio.gather(*(worker(i, s) for i, s in enumerate(scenes)))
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
    print(f"  TTS done in {time.time() - t0:.1f}s | Total duration: {int(cursor // 60)}m {int(cursor % 60):02d}s", flush=True)
    return timeline, cursor


def write_ass(timeline):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,44,&H00FFFFFF,&H0015E6FF,&H00120A08,&H80000000,-1,0,0,0,100,100,0.6,0,1,4.0,2,2,60,60,46,1
Style: Badge,DejaVu Sans,21,&H0015E6FF,&H00FFFFFF,&H00140A08,&HA0000000,-1,0,0,0,100,100,1.0,0,3,7,0,7,30,30,24,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    prev_ch = None
    ch_num = 0
    for item in timeline:
        t0 = item["start"]
        if item["chapter"] != prev_ch:
            ch_num += 1
            prev_ch = item["chapter"]
            be = min(t0 + 4.0, t0 + item["clip_dur"] - 0.1)
            lbl = f"  {ch_num:02d}  |  {item['chapter'].upper()}  "
            events.append(rf"Dialogue: 1,{ass_time(t0 + 0.15)},{ass_time(be)},Badge,,0,0,0,,{{\fad(220,400)}}{clean_ass_text(lbl)}")
        words = item["words"]
        for k in range(0, len(words), 5):
            chunk = words[k:k + 5]
            for ai, aw in enumerate(chunk):
                ws = t0 + aw["start"]
                we = t0 + (chunk[ai + 1]["start"] if ai + 1 < len(chunk) else aw["end"] + 0.12)
                parts = []
                for j, w in enumerate(chunk):
                    txt = clean_ass_text(w["text"])
                    if j == ai:
                        parts.append(r"{\c&H0015E6FF&\fscx108\fscy108}" + txt + r"{\c&H00FFFFFF&\fscx100\fscy100}")
                    else:
                        parts.append(txt)
                events.append(f"Dialogue: 0,{ass_time(ws)},{ass_time(we)},Cap,,0,0,0,,{' '.join(parts)}")
    ass_path = WORK / "captions_720p.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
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


def build_audio(timeline, total_duration):
    t0 = time.time()
    print("[3/5] Synthesizing sci-fi BGM + synced SFX + -16 LUFS mix...", flush=True)
    n_samples = int((total_duration + 1.5) * SR)
    t_all = np.linspace(0, n_samples / SR, n_samples, endpoint=False)
    bgm = np.zeros(n_samples, dtype=np.float32)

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
        i0, i1 = int(a0 * SR), min(n_samples, int(a1 * SR))
        st = t_all[i0:i1] - a0
        pad = np.zeros_like(st)
        for k, f in enumerate(freqs):
            pad += np.sin(2 * np.pi * f * st + k * 0.7) * 0.25
            pad += np.sin(2 * np.pi * (f * 2.003) * st) * 0.06
        pad = pad * (0.78 + 0.22 * np.sin(2 * np.pi * pulse_hz * st)) * amp
        fade = min(int(1.6 * SR), len(pad) // 4)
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
            return lowpass(rng.standard_normal(int(SR * d)).astype(np.float32) * np.hanning(int(SR * d)), 1400).astype(np.float32) * 0.30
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
            return lowpass(rng.standard_normal(int(SR * d)).astype(np.float32) * np.hanning(int(SR * d)), 2200).astype(np.float32) * 0.22
        if "cheer" in name:
            d = 1.6
            return lowpass(rng.standard_normal(int(SR * d)).astype(np.float32) * np.hanning(int(SR * d)), 1100).astype(np.float32) * 0.16
        d = 0.35
        tt = np.linspace(0, d, int(SR * d), endpoint=False)
        return ((np.sin(2 * np.pi * 320 * tt * np.exp(-tt * 5)) + 0.2 * rng.standard_normal(len(tt))) * np.exp(-tt * 9)).astype(np.float32) * 0.20

    sfx_bus = np.zeros(n_samples, dtype=np.float32)
    for item in timeline:
        for i_s, sn in enumerate(item["sfx"]):
            add_clip(sfx_bus, make_sfx(sn), item["start"] + 0.12 + i_s * 0.85, gain=0.9)

    bed_wav = WORK / "bed_fast.wav"
    wavfile.write(bed_wav, SR, (np.clip(bgm + sfx_bus, -0.95, 0.95) * 32767).astype(np.int16))

    vlist = WORK / "voice_list_fast.txt"
    with open(vlist, "w") as lf:
        for item in timeline:
            pw = PADDED_DIR / f"{item['id']}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-i", item["audio_path"],
                "-af", f"apad=pad_dur={SCENE_GAP_SEC}",
                "-ar", str(SR), "-ac", "1", str(pw),
            ], check=True)
            lf.write(f"file '{pw}'\n")

    voice_wav = WORK / "voice_fast.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(vlist),
        "-ar", str(SR), "-ac", "1", str(voice_wav),
    ], check=True)

    master = WORK / "master_audio_fast.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice_wav), "-i", str(bed_wav),
        "-filter_complex",
        "[0:a]asplit=2[vo][sc];"
        "[1:a][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[ducked];"
        "[vo][ducked]amix=inputs=2:duration=first:weights=1.0 0.55[mixed];"
        "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", str(SR), "-ac", "2", str(master),
    ], check=True)
    print(f"  Master audio done in {time.time() - t0:.1f}s ({get_duration(master):.1f}s)", flush=True)
    return master


def motion_filter(motion: str, frames: int) -> str:
    n = max(2, frames)
    base = "scale=1536:864:force_original_aspect_ratio=increase,crop=1536:864,"
    if motion == "zoom_in_fast":
        zp = f"zoompan=z='min(1.0+0.16*(on/{n}),1.16)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "zoom_in_dramatic":
        zp = f"zoompan=z='min(1.0+0.20*(on/{n}),1.20)':x='iw/2-(iw/zoom/2)':y='ih*0.44-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion in ("zoom_out", "zoom_out_slow"):
        zp = f"zoompan=z='max(1.14-0.14*(on/{n}),1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "pan_right":
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "pan_left":
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "pan_up":
        zp = f"zoompan=z='1.12':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{n})':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "shake_heavy":
        zp = f"zoompan=z='min(1.08+0.10*(on/{n}),1.18)':x='iw/2-(iw/zoom/2)+10*sin(on*1.9)':y='ih/2-(ih/zoom/2)+7*cos(on*2.3)':d={n}:s={W}x{H}:fps={FPS}"
    elif motion == "shake_medium":
        zp = f"zoompan=z='min(1.06+0.08*(on/{n}),1.14)':x='iw/2-(iw/zoom/2)+6*sin(on*1.5)':y='ih/2-(ih/zoom/2)+4*cos(on*1.8)':d={n}:s={W}x{H}:fps={FPS}"
    else:
        zp = f"zoompan=z='min(1.0+0.10*(on/{n}),1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    fade_out = max(0.1, (frames / FPS) - 0.22)
    return base + zp + f",fade=t=in:st=0:d=0.18,fade=t=out:st={fade_out:.2f}:d=0.18,format=yuv420p"


def render_clip(item):
    img_path = PREPARED / f"{item['id']}_720p.jpg"
    clip_path = CLIPS_DIR / f"{item['id']}.mp4"
    frames = int(round(item["clip_dur"] * FPS))
    vf = motion_filter(item["motion"], frames)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-i", str(img_path),
        "-vf", vf,
        "-frames:v", str(frames),
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
        "-threads", "1", "-an", str(clip_path),
    ], check=True)
    return item["id"]


def main():
    t_start = time.time()
    episode = json.loads((WORK / "script_and_scenes.json").read_text())
    scenes = episode["scenes"]
    prepare_all_scenes(scenes)
    timeline, total_duration = asyncio.run(build_tts_parallel(scenes))
    (WORK / "timeline_fast.json").write_text(json.dumps(timeline, indent=2))
    ass_path = write_ass(timeline)
    master_audio = build_audio(timeline, total_duration)

    t4 = time.time()
    print("[4/5] Rendering 21 motion clips (720p 24fps, 4 parallel workers)...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        done = list(ex.map(render_clip, timeline))
    print(f"  Rendered {len(done)} clips in {time.time() - t4:.1f}s", flush=True)

    clist = WORK / "clips_list_fast.txt"
    with open(clist, "w") as lf:
        for item in timeline:
            lf.write(f"file '{CLIPS_DIR / (item['id'] + '.mp4')}'\n")
    raw_concat = WORK / "concat_raw_fast.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(clist),
        "-c", "copy", str(raw_concat),
    ], check=True)

    t5 = time.time()
    print("[5/5] Burning synced subtitles + muxing final MP4...", flush=True)
    final_mp4 = WORK / "Infinite_IQ_Zero_Friction_Episode_01.mp4"
    ass_esc = str(ass_path).replace(":", r"\:")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_concat),
        "-i", str(master_audio),
        "-vf", f"ass='{ass_esc}'",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ], check=True)

    sz = final_mp4.stat().st_size / (1024 * 1024)
    dur = get_duration(final_mp4)
    print(f"\nDONE in {time.time() - t_start:.1f}s! (mux {time.time()-t5:.1f}s)")
    print(f"FINAL MP4: {final_mp4} | {sz:.2f} MB | {int(dur//60)}m {int(dur%60):02d}s ({dur:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
