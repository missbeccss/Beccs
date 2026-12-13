#!/usr/bin/env python3
"""
MISS MOTION - BEHIND THE VISION, Episode 001: THE BEAUTY WE INHERIT
First-cut DRAFT builder (not the final edit).

Inputs (read-only, from the uploads folder):
  - Behind-the-scenes clips IMG_5619 ... IMG_5671 (720x1280, 30 fps) and IMG_2060/IMG_2064
    (4K HEVC landscape, centre-cropped to 9:16)
  - Six professionally edited photographs (IMG_4716 ... IMG_4768), held as still shots
  - Audio track of the "Tropical" sound-page screen recording (music source, rights unconfirmed)

Outputs go to MISS_MOTION_FINAL/. Source files are never modified.
Edit SEGMENTS / TEXT_LINES / TITLE_LINES and re-run to re-render.
"""
import json
import os
import shutil
import subprocess

SRC = "/root/.claude/uploads/da3259cf-630c-5004-9d62-e08aab0118a1/"
MUSIC_SRC = SRC + "3a9c63ed-ScreenRecording_12-13-2026_23-03-23_1.mp4"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORK = "/tmp/claude-0/s/337335215905/scratchpad/build"
FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

W, H, FPS = 1080, 1920, 30
IVORY = "0xF5F0E8"  # cream, from the concept book
GOLD = "0xC4A87A"
BG = "0x231B18"    # deep brown, from the concept book
TITLE_CARD_SECONDS = 3.5

# Creative order. Each final photo follows the behind-the-scenes moment it matches:
#   PHOTO_01 <- IMG_5670 (group on set), camera-screen moment IMG_5700 before it
#   PHOTO_03 <- IMG_5628 (coffee pour) then IMG_5696 (coffee group with the photographer)
#   PHOTO_06 <- IMG_2068 (five women standing on set)
#   PHOTO_02/04/05 have no matching BTS clip yet.
#   ss = source in-point (s); dur = length to keep (None = to the end)
#   still = True for a final photograph held on screen (dur required); band = horizontal group crop
SEGMENTS = [
    dict(name="IMG_5621", file="758a84a3-IMG_5621.mp4", ss=2.2, note="hook: model laughing in woven hat"),
    dict(name="IMG_5665", file="13848917-IMG_5665.mp4", ss=0.0, dur=2.5, note="veil moment"),
    dict(name="IMG_5619", file="f691572f-IMG_5619.mp4", ss=0.0, note="full-length portrait with hat"),
    dict(name="IMG_5663", file="21511241-IMG_5663.mp4", ss=0.0, dur=2.6, note="sisterhood: group laughing"),
    dict(name="IMG_5067", file="4b94e5f3-IMG_5067.mp4", ss=1.5, dur=2.5, note="BTS: makeup and styling"),
    dict(name="IMG_5671", file="1c63a7e1-IMG_5671.mp4", ss=3.0, dur=2.5, note="BTS: photographer directing the group"),
    dict(name="IMG_5700", file="bdfa5837-IMG_5700.mp4", ss=0.0, dur=2.0, note="BTS: group photo seen on the camera screen"),
    dict(name="IMG_5670", file="1b766964-IMG_5670.mp4", ss=4.5, dur=2.5, note="BTS: group composed on set (matches PHOTO_01)"),
    dict(name="PHOTO_01", file="6fa1c3ac-image.jpg", still=True, dur=2.5, band=0.3, note="final photo: seated group with tray (hero reveal)"),
    dict(name="IMG_5624", file="e550a126-IMG_5624.mp4", ss=0.0, note="mirror detail: hair and embroidered cuff"),
    dict(name="PHOTO_05", file="4bc605a4-image.jpg", still=True, dur=1.5, note="final photo: necklace detail"),
    dict(name="PHOTO_04", file="29b8aedd-image.jpg", still=True, dur=2.0, note="final photo: hands together"),
    dict(name="PHOTO_02", file="0bef5fa6-image.jpg", still=True, dur=1.8, note="final photo: close-up portraits"),
    dict(name="IMG_5628", file="79cbeb50-IMG_5628.mp4", ss=0.0, note="BTS: coffee pour"),
    dict(name="IMG_5696", file="ae3e824d-IMG_5696.mp4", ss=4.0, dur=2.0, note="BTS: coffee group with the photographer (matches PHOTO_03)"),
    dict(name="PHOTO_03", file="176804d6-image.jpg", still=True, dur=2.0, band=0.2, note="final photo: coffee ceremony group"),
    dict(name="IMG_2068", file="5f1bbabb-IMG_2068.mp4", ss=0.0, dur=2.0, note="BTS: five women standing on set (matches PHOTO_06)"),
    dict(name="PHOTO_06", file="e73efbea-image.jpg", still=True, dur=2.2, band=0.1, note="final photo: standing row"),
]

# Text overlays, anchored to a segment by name (start = that segment's start + offset).
# Lines come from the brief's English storytelling; nothing is attributed to the models.
TEXT_LINES = [
    dict(start_seg="IMG_5621", offset=0.15, dur=2.4, y=1380, lines=["This is your sign", "to bring that idea to life."]),
    dict(start_seg="IMG_5665", offset=0.20, dur=2.2, y=1380, lines=["For me, it started with a vision."]),
    dict(start_seg="IMG_5663", offset=0.20, dur=2.6, y=1380, lines=["To bring culture, creativity", "and community together."]),
    dict(start_seg="IMG_5628", offset=0.10, dur=1.5, y=1380, lines=["From the smallest details\u2026"]),
    dict(start_seg="IMG_5696", offset=0.20, dur=1.7, y=1380, lines=["\u2026to the moments in between."]),
    dict(start_seg="PHOTO_01", offset=0.25, dur=2.2, y=200, lines=["A vision to celebrate Habesha beauty,", "culture and sisterhood."]),
    dict(start_seg="PHOTO_06", offset=0.20, dur=1.9, y=200, lines=["It's about telling stories", "that deserve to be seen."]),
]

TITLE_LINES = [
    # (text, y, fontfile, size, colour)
    ("MISS MOTION PRESENTS", 470, FONT_SANS, 40, GOLD),
    ("THE BEAUTY", 640, FONT_SERIF, 120, IVORY),
    ("WE INHERIT", 790, FONT_SERIF, 120, IVORY),
    ("A Habesha Heritage Editorial", 960, FONT_SANS, 40, GOLD),
    ("Creative Concept by MissBeccs", 1140, FONT_SANS, 46, IVORY),
    ("Brought to Life by MISS MOTION", 1215, FONT_SANS, 46, IVORY),
    ("Together, we create something to be proud of.", 1340, FONT_SANS, 34, IVORY),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
    )
    return float(out.decode().strip())


def write_text(name, text):
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def encode_args():
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def make_segment(i, seg):
    src = SRC + seg["file"]
    out = os.path.join(WORK, f"seg{i:02d}.mp4")
    if seg.get("crop_4k"):
        # 3840x2160 landscape -> 9:16 centre crop 1215x2160, then scale to 1080x1920
        vf = "crop=1215:2160:1312:0,scale=%d:%d,fps=%d,setsar=1" % (W, H, FPS)
    elif seg.get("still") and seg.get("band") is not None:
        # Group photo shown horizontally: a 16:9 band from the photo (faces kept, band position
        # set by "band" from 0 = top to 1 = bottom) over a blurred copy of the same photo.
        fc = ("[0:v]split=2[a][b];"
              "[a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=24:6,"
              "eq=brightness=-0.08[bg];"
              "[b]crop=iw:iw*9/16:0:(ih-iw*9/16)*%s,scale=%d:-2[fg];"
              "[bg][fg]overlay=0:(H-h)/2,fps=%d,setsar=1,format=yuv420p[v]"
              % (W, H, W, H, seg["band"], W, FPS))
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", src,
               "-t", str(seg["dur"]), "-an", "-filter_complex", fc, "-map", "[v]"]
        cmd += encode_args() + [out]
        run(cmd)
        return out, probe_duration(out)
    elif seg.get("still"):
        # Photographs: centre-crop to 9:16 without stretching, then scale
        vf = "crop=trunc(ih*9/16/2)*2:ih,scale=%d:%d,fps=%d,setsar=1" % (W, H, FPS)
    else:
        vf = "scale=%d:%d,fps=%d,setsar=1" % (W, H, FPS)

    cmd = ["ffmpeg", "-v", "error", "-y"]
    if seg.get("still"):
        cmd += ["-loop", "1", "-framerate", str(FPS), "-i", src, "-t", str(seg["dur"]), "-an", "-vf", vf]
    else:
        if seg.get("ss"):
            cmd += ["-ss", str(seg["ss"])]
        cmd += ["-i", src]
        if seg.get("dur"):
            cmd += ["-t", str(seg["dur"])]
        cmd += ["-an", "-vf", vf]
    cmd += encode_args() + [out]
    run(cmd)
    return out, probe_duration(out)


def make_title_card(path):
    filters = []
    for n, (text, y, font, size, colour) in enumerate(TITLE_LINES):
        tf = write_text(f"title_{n}.txt", text)
        filters.append(
            "drawtext=textfile='%s':fontfile='%s':fontsize=%d:fontcolor=%s:"
            "x=(w-text_w)/2:y=%d" % (tf, font, size, colour, y)
        )
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", "color=c=%s:s=%dx%d:d=%s:r=%d" % (BG, W, H, TITLE_CARD_SECONDS, FPS),
        "-vf", ",".join(filters), "-an",
    ] + encode_args() + [path]
    run(cmd)
    return probe_duration(path)


def concat(parts, out):
    listfile = os.path.join(WORK, "concat.txt")
    with open(listfile, "w") as f:
        for p in parts:
            f.write("file '%s'\n" % p)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
         "-an"] + encode_args() + [out])


def add_text(src, out, overlays):
    if not overlays:
        shutil.copy(src, out)
        return
    filters = []
    for n, ov in enumerate(overlays):
        for k, line in enumerate(ov["lines"]):
            tf = write_text(f"ov_{n}_{k}.txt", line)
            filters.append(
                "drawtext=textfile='%s':fontfile='%s':fontsize=64:fontcolor=%s:"
                "box=1:boxcolor=black@0.38:boxborderw=22:"
                "x=(w-text_w)/2:y=%d:enable='between(t,%.3f,%.3f)'"
                % (tf, FONT_SERIF, IVORY, ov["y"] + k * 88, ov["start"], ov["end"])
            )
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", ",".join(filters)]
        + encode_args() + [out])


def make_music(total):
    out = os.path.join(WORK, "music.m4a")
    fade_start = max(0.0, total - 1.5)
    run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC_SRC, "-vn", "-t", "%.3f" % total,
         "-af", "afade=t=out:st=%.3f:d=1.5" % fade_start,
         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", out])
    return out


def mux_audio(video, audio, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out])


def fmt_srt_time(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        s, ms = s + 1, 0
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(ROOT, exist_ok=True)

    # 1. Normalise every clip and photo to the 1080x1920 / 30 fps master
    parts, timeline_segments, starts = [], [], []
    t = 0.0
    for i, seg in enumerate(SEGMENTS):
        path, d = make_segment(i, seg)
        parts.append(path)
        starts.append(t)
        timeline_segments.append(dict(index=i, source=seg["file"], name=seg["name"],
                                      kind="photo" if seg.get("still") else "video",
                                      source_in=seg.get("ss", 0.0), duration=round(d, 3),
                                      timeline_start=round(t, 3), timeline_end=round(t + d, 3),
                                      note=seg["note"]))
        t += d

    # 2. Closing title card
    title_path = os.path.join(WORK, "title.mp4")
    title_d = make_title_card(title_path)
    parts.append(title_path)
    timeline_segments.append(dict(index=len(SEGMENTS), source="generated", name="TITLE_CARD",
                                  kind="card", source_in=0.0, duration=round(title_d, 3),
                                  timeline_start=round(t, 3), timeline_end=round(t + title_d, 3),
                                  note="closing signature, colours taken from the supplied card"))
    total = t + title_d

    # 3. Clean master (no text)
    clean = os.path.join(WORK, "clean.mp4")
    concat(parts, clean)

    # 4. Text overlays, timed from the segment starts
    overlays = []
    for ov in TEXT_LINES:
        seg_index = [x["name"] for x in SEGMENTS].index(ov["start_seg"])
        start = starts[seg_index] + ov["offset"]
        overlays.append(dict(start=start, end=start + ov["dur"], lines=ov["lines"], y=ov["y"]))
    texted = os.path.join(WORK, "texted.mp4")
    add_text(clean, texted, overlays)

    # 5. Music and the four versions (identical visual timing)
    music = make_music(total)
    outs = {
        "MISS_MOTION_DRAFT_TEXT_MUSIC.mp4": (texted, True),
        "MISS_MOTION_DRAFT_CLEAN_MUSIC.mp4": (clean, True),
        "MISS_MOTION_DRAFT_TEXT_MUSIC_READY.mp4": (texted, False),
        "MISS_MOTION_DRAFT_CLEAN_MUSIC_READY.mp4": (clean, False),
    }
    for name, (video, with_music) in outs.items():
        dest = os.path.join(ROOT, name)
        if with_music:
            mux_audio(video, music, dest)
        else:
            run(["ffmpeg", "-v", "error", "-y", "-i", video, "-c:v", "copy", "-an",
                 "-movflags", "+faststart", dest])

    # 6. SRT and timeline
    srt_lines = []
    for n, ov in enumerate(overlays, start=1):
        srt_lines += [str(n), "%s --> %s" % (fmt_srt_time(ov["start"]), fmt_srt_time(ov["end"])),
                      "\n".join(ov["lines"]), ""]
    with open(os.path.join(ROOT, "MISS_MOTION_TEXT.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    timeline = dict(
        project="THE BEAUTY WE INHERIT - BEHIND THE VISION 001",
        status="DRAFT v2: BTS clips plus six supplied final photographs; not the final edit",
        master=dict(width=W, height=H, fps=FPS, codec="H.264 yuv420p", audio="AAC 192k"),
        duration_seconds=round(total, 3),
        music=dict(source="audio track of 'Tropical' sound-page screen recording",
                   source_offset=0.0, used_duration=round(total, 3),
                   rights_confirmed=False,
                   note="Preview only. Publication needs confirmed rights or the platform's own audio."),
        segments=timeline_segments,
        text=[dict(start=round(o["start"], 3), end=round(o["end"], 3), lines=o["lines"], y=o["y"])
              for o in overlays],
        versions=list(outs.keys()),
        not_included=["Miss Motion concept PDF", "inspiration video",
                      "third batch of BTS clips (IMG_5674-IMG_5723, IMG_5119, IMG_5125, IMG_5716, IMG_2068) not yet reviewed",
                      "beat map (not yet analysed)"],
    )
    with open(os.path.join(ROOT, "MISS_MOTION_TIMELINE.json"), "w", encoding="utf-8") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)

    print("Duration: %.2f s" % total)
    for name in outs:
        print("wrote", os.path.join(ROOT, name))


if __name__ == "__main__":
    main()
