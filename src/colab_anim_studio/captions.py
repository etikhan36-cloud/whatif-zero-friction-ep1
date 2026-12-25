"""Word-highlighted ASS subtitle generator for animated YouTube videos."""

from __future__ import annotations

from typing import Any


def ass_time(sec: float) -> str:
    """Format seconds as ASS timestamp H:MM:SS.cc."""
    sec = max(0.0, float(sec))
    hours = int(sec // 3600)
    minutes = int((sec % 3600) // 60)
    remainder = sec % 60
    return f"{hours}:{minutes:02d}:{remainder:05.2f}"


def clean_ass_text(text: str) -> str:
    """Strip ASS override braces and collapse newlines."""
    return text.replace("{", "").replace("}", "").replace("\n", " ").strip()


def build_ass_subtitles(
    timeline: list[dict[str, Any]],
    width: int = 1920,
    height: int = 1080,
    chunk_size: int = 5,
) -> str:
    """Build an ASS subtitle script with chapter badges and active-word highlights."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    font_sz = 60 if width >= 1920 else 42
    badge_sz = 30 if width >= 1920 else 21
    margin_v = 72 if width >= 1920 else 48

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,DejaVu Sans,{font_sz},&H00FFFFFF,&H0015E6FF,&H00120A08,&H80000000,"
        f"-1,0,0,0,100,100,0.8,0,1,5,2.5,2,80,80,{margin_v},1\n"
        f"Style: Badge,DejaVu Sans,{badge_sz},&H0015E6FF,&H00FFFFFF,&H00140A08,&HA0000000,"
        "-1,0,0,0,100,100,1.2,0,3,8,0,7,40,40,32,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: list[str] = []
    prev_chapter: str | None = None
    chapter_num = 0

    for item in timeline:
        t0 = float(item["start"])
        clip_dur = float(item["clip_dur"])
        chapter = str(item.get("chapter", "")).strip()
        if chapter and chapter != prev_chapter:
            chapter_num += 1
            prev_chapter = chapter
            badge_end = min(t0 + 4.0, t0 + max(0.5, clip_dur - 0.1))
            label = f"  {chapter_num:02d}  |  {chapter.upper()}  "
            events.append(
                rf"Dialogue: 1,{ass_time(t0 + 0.15)},{ass_time(badge_end)},Badge,,0,0,0,,"
                rf"{{\fad(220,400)}}{clean_ass_text(label)}"
            )

        words = item.get("words", [])
        for k in range(0, len(words), chunk_size):
            chunk = words[k : k + chunk_size]
            for active_i, active_word in enumerate(chunk):
                ws = t0 + float(active_word["start"])
                if active_i + 1 < len(chunk):
                    we = t0 + float(chunk[active_i + 1]["start"])
                else:
                    we = t0 + float(active_word["end"]) + 0.12
                parts: list[str] = []
                for j, word in enumerate(chunk):
                    txt = clean_ass_text(str(word["text"]))
                    if j == active_i:
                        parts.append(
                            r"{\c&H0015E6FF&\fscx108\fscy108}"
                            + txt
                            + r"{\c&H00FFFFFF&\fscx100\fscy100}"
                        )
                    else:
                        parts.append(txt)
                events.append(
                    f"Dialogue: 0,{ass_time(ws)},{ass_time(we)},Cap,,0,0,0,,{' '.join(parts)}"
                )

    return header + "\n".join(events) + ("\n" if events else "")
