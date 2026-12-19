r"""第 6 章全章 C 版配音（语气指令 + 吐字检查）。在 nlp教材\课程视频\NLP第6章精讲\v3c\ 下运行：
python run_c.py            # 全流程，可续跑
步骤：每段用 3 个种子里第一个合成 → whisper large-v3 转写比对 → 得分低的换种子重配 → 每段挑最好的一版 → best\ → v3c_best.zip
"""
import concurrent.futures as cf
import difflib
import json
import re
import shutil
import sys
import time
import wave
import zipfile
from pathlib import Path

import requests

import os
TTS_HOST = os.environ.get("TTS_HOST", "127.0.0.1")  # 配音服务器地址，用环境变量 TTS_HOST 指定

HERE = Path(__file__).parent
PORTS = [9880, 9881, 9882, 9883, 9884]
REF = HERE / "ref.wav"
INSTRUCT = "像老师讲课一样，语气生动、抑扬顿挫地说<|endofprompt|>"   # 别加长：加“吐字清晰、字正腔圆”后约六成会把指令念出来
SEEDS = [42, 7, 123, 2024, 99]
OK = 0.94          # 得分门槛
jobs = json.loads((HERE / (sys.argv[1] if len(sys.argv) > 1 else "chunks.json")).read_text(encoding="utf-8"))
SCORES = HERE / "scores.json"
scores = json.loads(SCORES.read_text(encoding="utf-8")) if SCORES.exists() else {}


def tts(job, seed, port):
    out = HERE / f"s{seed}" / f"{job['id']}.wav"
    if out.exists() and out.stat().st_size > 1000:
        return out
    out.parent.mkdir(exist_ok=True)
    for k in range(3):
        try:
            with open(REF, "rb") as f:
                r = requests.post(f"http://{TTS_HOST}:{port}/api/tts/instruct",
                                  data={"tts_text": job["text"], "instruct_text": INSTRUCT, "speed": "1.0", "seed": str(seed)},
                                  files={"prompt_wav": ("ref.wav", f, "audio/wav")}, timeout=600)
            r.raise_for_status()
            out.write_bytes(r.content)
            return out
        except Exception as e:
            print("重试", job["id"], seed, e)
            time.sleep(3)
    return None


def synth(todo, seed):
    with cf.ThreadPoolExecutor(len(PORTS)) as ex:
        list(ex.map(lambda ij: tts(ij[1], seed, PORTS[ij[0] % len(PORTS)]), enumerate(todo)))


NUM = set("零一二三四五六七八九十百千万点两")


SAME = str.maketrans("航荡条交岔涨触", "行当调教差长处")   # 多音字同音换写，比对时还原


def norm(t):
    t = t.translate(SAME).replace("%", "百分之").replace("×", "乘以")   # whisper 把读出的数字写成 88.6%
    t = re.sub(r"[^一-鿿]", "", t)
    return "".join(c for c in t if c not in NUM)


def dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


_model = None


def asr(p):
    global _model
    if _model is None:
        import whisper
        _model = whisper.load_model("large-v3")
    r = _model.transcribe(str(p), language="zh", fp16=False, initial_prompt="以下是普通话的课程讲解。")
    return r["text"]


def score(job, seed):
    key = f"{job['id']}|{seed}"
    if key in scores:
        return scores[key]["s"]
    p = HERE / f"s{seed}" / f"{job['id']}.wav"
    if not p.exists():
        return -1
    d = dur(p)
    rate = d / max(len(job["text"]), 1)
    hyp = asr(p)
    s = difflib.SequenceMatcher(None, norm(job["text"]), norm(hyp)).ratio()
    if not (0.12 <= rate <= 0.6):
        s -= 0.5
    scores[key] = {"s": round(s, 4), "asr": hyp, "dur": round(d, 2)}
    SCORES.write_text(json.dumps(scores, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{job['id']} seed{seed} {s:.3f}")
    return s


def main():
    todo = jobs
    for seed in SEEDS:
        if not todo:
            break
        print(f"== 种子 {seed}：{len(todo)} 条 ==")
        synth(todo, seed)
        todo = [j for j in todo if max(score(j, s) for s in SEEDS[:SEEDS.index(seed) + 1]) < OK]
    best = HERE / "best"
    best.mkdir(exist_ok=True)
    report = []
    for j in jobs:
        cand = [(score(j, s), s) for s in SEEDS if (HERE / f"s{s}" / f"{j['id']}.wav").exists()]
        sc, s = max(cand)
        shutil.copy(HERE / f"s{s}" / f"{j['id']}.wav", best / f"{j['id']}.wav")
        report.append({"id": j["id"], "seed": s, "score": sc, "text": j["text"], "asr": scores[f"{j['id']}|{s}"]["asr"]})
    (HERE / "best_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=0), encoding="utf-8")
    with zipfile.ZipFile(HERE / "v3c_best.zip", "w") as z:
        for p in best.glob("*.wav"):
            z.write(p, f"best/{p.name}")
        z.write(HERE / "best_report.json", "best_report.json")
    low = [r for r in report if r["score"] < OK]
    print(f"完成：{len(report)} 条，仍低于 {OK} 的 {len(low)} 条")
    for r in low:
        print(r["id"], r["score"], "\n  原文", r["text"], "\n  转写", r["asr"])


if __name__ == "__main__":
    main()
