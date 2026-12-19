"""精讲视频合成 v3：每个 >> 段整段配音（语气连贯），字幕按停顿对齐，要点出现时淡入。

python tools/assemble_v3.py <段目录> <配音目录> <输出.mp4>
配音目录里是 tts_chunks.json 的 <id>.wav（整段）。
节奏：页首 0.3 s；新要点先淡入 0.25 s、再开口；段间 0.35 s；页尾 0.6 s；“……”停 2.5 s。
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from assemble_v2 import SR, Frames, read_wav, silence, srt_time  # noqa: E402
from make_video_frames import sub_pieces  # noqa: E402

# 按句变速：提问、强调稍慢，过渡稍快（只做后处理，不改合成语速）
SLOW_Q, SLOW_KEY, FAST_TR = 0.93, 0.95, 1.04
import os
GLOBAL_TEMPO = float(os.environ.get("TEMPO", "0.92"))   # xdd 2026-12-02：C 版整体略快，统一放慢约 8%
KEY_WORDS = ("注意", "重点", "关键", "一定要", "记住", "绝对", "特别")
TRANS_WORDS = ("接下来", "下面", "我们来看", "先看", "最后")


def tempo_of(show):
    if show.rstrip("。").endswith("？"):
        return SLOW_Q
    if any(w in show for w in KEY_WORDS):
        return SLOW_KEY
    if show.startswith(TRANS_WORDS):
        return FAST_TR
    return 1.0


def stretch(seg, f):
    """ffmpeg atempo 变速不变调"""
    if abs(f - 1) < 1e-3 or len(seg) < SR * 0.2:
        return seg
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
                        "-filter:a", f"atempo={f}", "-f", "s16le", "-ar", str(SR), "-ac", "1", "pipe:1"],
                       input=seg.tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16)


GAP_HEAD, GAP_CHUNK, GAP_TAIL, THINK, FADE = 0.3, 0.35, 0.6, 2.5, 0.25
FPS = 25


def trim(a, thr=300, keep=0.06):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    k = int(keep * SR)
    return a[max(0, idx[0] - k): idx[-1] + k]


def pauses(a, win=0.01, thr_ratio=0.06, min_len=0.12):
    """返回 (中点秒, 长度秒) 列表"""
    n = int(win * SR)
    m = len(a) // n
    rms = np.sqrt((a[:m * n].astype(np.float64).reshape(m, n) ** 2).mean(axis=1))
    thr = max(rms.max() * thr_ratio, 120)
    quiet = rms < thr
    out, i = [], 0
    while i < m:
        if quiet[i]:
            j = i
            while j < m and quiet[j]:
                j += 1
            if (j - i) * win >= min_len and i > 0 and j < m:
                out.append(((i + j) / 2 * win, (j - i) * win))
            i = j
        else:
            i += 1
    return out


def spoken_len(t):
    """估计读出来的长度：汉字 1，单个大写字母 1，英文单词每字母 0.35"""
    import re
    n = len(re.findall(r"[\u4e00-\u9fff]", t))
    n += len(re.findall(r"\b[A-Z]\b", t))
    n += sum(len(w) * 0.35 for w in re.findall(r"[A-Za-z]{2,}", t))
    return max(n, 1)


def align(dur, lens, ps, w=2.0):
    """逐个边界：按剩余时长和剩余字数估计位置，吸附到附近较长的停顿"""
    cuts, lo = [], 0.0
    for k, L in enumerate(lens[:-1]):
        rest = sum(lens[k:])
        exp = lo + (dur - lo) * L / rest
        win = max(0.8, (dur - lo) * L / rest * 0.35)
        cand = [p for p in ps if p[0] > lo + 0.3 and abs(p[0] - exp) < win]
        t = min(cand, key=lambda p: abs(p[0] - exp) - w * p[1])[0] if cand else max(exp, lo + 0.3)
        cuts.append(t)
        lo = t
    return [0.0] + cuts + [dur]


def main(seg_dir, audio_dir, out):
    seg_dir, audio_dir = Path(seg_dir), Path(audio_dir)
    tl = json.loads((seg_dir / "timeline.json").read_text(encoding="utf-8"))
    cj = {c["id"]: c for c in json.loads((seg_dir / "tts_chunks.json").read_text(encoding="utf-8"))}
    by_first = {c["sents"][0]: c for c in cj.values()}
    tmp = Path(tempfile.mkdtemp())
    fr = Frames(seg_dir / "png", tmp)
    audio, shots, subs = [], [], []
    t = 0.0
    prev_img = [None]

    def add(sec, img, wav=None, sub=None, fade=False):
        nonlocal t
        audio.append(wav if wav is not None else silence(sec))
        shots.append((img, sec, fade))
        if sub:
            subs.append((t, t + sec, sub))
        t += sec
        prev_img[0] = img

    for page in tl["pages"]:
        for ci, chk in enumerate(page["chunks"]):
            slide = chk["slide"]
            if ci == 0:
                add(GAP_HEAD, fr.get(slide, None), fade=True)
            else:
                add(GAP_CHUNK, fr.get(slide, None), fade=True)
            sents = chk["sentences"]
            k = 0
            while k < len(sents):
                if sents[k]["show"] == "……":
                    add(THINK, fr.get(slide, None))
                    k += 1
                    continue
                c = by_first[sents[k]["id"]]
                group = sents[k:k + len(c["sents"])]
                k += len(c["sents"])
                a = trim(read_wav(audio_dir / f"{c['id']}.wav"))
                dur = len(a) / SR
                ps = pauses(a)
                # 每句再按字幕切片，所有片段一起对齐
                pieces = []
                for s in group:
                    pp = [p.rstrip("。，；：、？！") or p for p in sub_pieces(s["show"].rstrip("。"))]
                    say_len = spoken_len(s["say"])
                    tot = sum(len(p) for p in pp)
                    pieces += [(p, say_len * len(p) / tot, tempo_of(s["show"])) for p in pp]
                bounds = align(dur, [w for _, w, _ in pieces], ps)
                for (pc, _, f), b0, b1 in zip(pieces, bounds, bounds[1:]):
                    seg = stretch(a[int(b0 * SR):int(b1 * SR)], f * GLOBAL_TEMPO)
                    add(len(seg) / SR, fr.get(slide, pc), seg, pc)
        add(GAP_TAIL, fr.get(page["chunks"][-1]["slide"], None))

    wav_path = tmp / "audio.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.concatenate(audio).tobytes())
    # 画面：合并相邻同图；换页/出要点处插淡入帧
    merged = []
    for img, sec, fade in shots:
        if merged and merged[-1][0] == img:
            merged[-1][1] += sec
        else:
            merged.append([img, sec, fade and bool(merged)])
    lst = tmp / "list.txt"
    nfade = int(FADE * FPS)
    blend_n = 0
    with open(lst, "w") as f:
        prev = None
        for img, sec, fade in merged:
            if fade and prev is not None and sec >= FADE + 0.04:
                A = Image.open(prev).convert("RGB")
                B = Image.open(img).convert("RGB")
                for i in range(1, nfade + 1):
                    p = tmp / f"blend{blend_n:05d}.png"
                    blend_n += 1
                    Image.blend(A, B, i / (nfade + 1)).save(p)
                    f.write(f"file '{p}'\nduration {1 / FPS:.4f}\n")
                sec -= nfade / FPS
            f.write(f"file '{img}'\nduration {sec:.4f}\n")
            prev = img
        f.write(f"file '{merged[-1][0]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav_path),
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune",
                    "stillimage", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    Path(out).with_suffix(".srt").write_text(
        "".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(subs, 1)), encoding="utf-8")
    print(f"已生成 {out}：{t / 60:.1f} 分钟，{len(merged)} 个画面，{blend_n} 张过渡帧，{len(subs)} 条字幕")


if __name__ == "__main__":
    main(*sys.argv[1:4])
