"""精讲视频合成：画面（png/f-NN.png）+ 每句配音（audio/<id>.wav）+ 字幕 → MP4 + SRT

python tools/assemble_v2.py <段目录 build/精讲视频/ch06-1> <配音目录> <输出.mp4>
节奏：页首 0.35 s、句间 0.25 s、要点切换处再加 0.15 s、页尾 0.5 s；“……”停 2.5 s。
字幕：画面底部半透明条，一句太长按逗号切成几屏，按字数分配时间。
"""
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from make_video_frames import sub_pieces  # noqa: E402

SR = 24000
FONT = "/root/.fonts/NotoSansSC.ttf"
GAP_HEAD, GAP_SENT, GAP_CHUNK, GAP_TAIL, THINK = 0.35, 0.25, 0.15, 0.5, 2.5


def read_wav(p):
    with wave.open(str(p)) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(n), dtype=np.int16 if sw == 2 else np.int32)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1).astype(np.int16)
    if sr != SR:  # 简单线性重采样
        x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.interp(x, np.arange(len(a)), a).astype(np.int16)
    return a


def silence(sec):
    return np.zeros(int(round(sec * SR)), dtype=np.int16)


class Frames:
    def __init__(self, png_dir, tmp):
        self.png = sorted(Path(png_dir).glob("f-*.png"))
        self.tmp = tmp
        self.cache = {}
        self.font = ImageFont.truetype(FONT, 46) if Path(FONT).exists() else ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 46, index=2)
        try:
            self.font.set_variation_by_name("Medium")
        except Exception:
            pass

    def get(self, slide, sub):
        key = (slide, sub)
        if key in self.cache:
            return self.cache[key]
        im = Image.open(self.png[slide]).convert("RGB").resize((1920, 1080))
        if sub:
            d = ImageDraw.Draw(im, "RGBA")
            w = d.textlength(sub, font=self.font)
            pad = 28
            x0 = (1920 - w) / 2
            d.rounded_rectangle([x0 - pad, 978, x0 + w + pad, 1052], radius=14, fill=(20, 24, 30, 200))
            d.text((960, 1015), sub, font=self.font, fill=(255, 255, 255), anchor="mm")
        p = self.tmp / f"img{len(self.cache):04d}.png"
        im.save(p)
        self.cache[key] = p
        return p


def srt_time(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def main(seg_dir, audio_dir, out):
    seg_dir, audio_dir = Path(seg_dir), Path(audio_dir)
    tl = json.loads((seg_dir / "timeline.json").read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp())
    fr = Frames(seg_dir / "png", tmp)
    audio, shots, subs = [], [], []   # shots: (图片, 秒)
    t = 0.0

    def add(sec, img, wav=None, sub=None):
        nonlocal t
        audio.append(wav if wav is not None else silence(sec))
        shots.append((img, sec))
        if sub:
            subs.append((t, t + sec, sub))
        t += sec

    for page in tl["pages"]:
        for ci, chk in enumerate(page["chunks"]):
            slide = chk["slide"]
            first = True
            if ci == 0:
                add(GAP_HEAD, fr.get(slide, None))
            else:
                add(GAP_CHUNK, fr.get(slide, None))
            for snt in chk["sentences"]:
                if snt["show"] == "……":
                    add(THINK, fr.get(slide, None))
                    continue
                a = read_wav(audio_dir / f"{snt['id']}.wav")
                pieces = [p.rstrip("。，；：、") or p for p in sub_pieces(snt["show"].rstrip("。"))]
                total = sum(len(p) for p in pieces)
                start = 0
                for k, pc in enumerate(pieces):
                    n = len(a) - start if k == len(pieces) - 1 else int(len(a) * len(pc) / total)
                    seg = a[start:start + n]
                    start += n
                    add(len(seg) / SR, fr.get(slide, pc), seg, pc)
                add(GAP_SENT, fr.get(slide, pieces[-1]), None, None)
        add(GAP_TAIL, fr.get(page["chunks"][-1]["slide"], None))
    # 音轨
    wav_path = tmp / "audio.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.concatenate(audio).tobytes())
    # 画面（concat 列表，合并相邻同图）
    merged = []
    for img, sec in shots:
        if merged and merged[-1][0] == img:
            merged[-1][1] += sec
        else:
            merged.append([img, sec])
    lst = tmp / "list.txt"
    with open(lst, "w") as f:
        for img, sec in merged:
            f.write(f"file '{img}'\nduration {sec:.4f}\n")
        f.write(f"file '{merged[-1][0]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav_path),
                    "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    srt = Path(out).with_suffix(".srt")
    srt.write_text("".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(subs, 1)),
                   encoding="utf-8")
    print(f"已生成 {out}：{t / 60:.1f} 分钟，{len(merged)} 个画面，{len(subs)} 条字幕")


if __name__ == "__main__":
    main(*sys.argv[1:4])
