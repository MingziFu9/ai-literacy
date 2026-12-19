"""精讲视频（逐条出现 + 字幕）：slides/video2/chNN-K.md → 画面、配音任务、时间轴

讲稿写法（::: notes 里）：
  - 用 >> 分段：>> 之前的话讲的时候本页要点都不显示，每遇到一个 >> 就多出现一条要点
    （卡片、步骤、对比栏、气泡、侧栏卡片按版面里的“块”出现；纯列表按段落出现）；
    当前这条加强调（块描边 / 之前的段落变淡）。不写 >> 的页一开始就全部显示。
  - {显示|读法}：字幕显示前者，配音读后者，例如 {87.9%|百分之八十七点九}。
  - 单独一句“……”是 2.5 秒的思考停顿。

用法：
  python tools/make_video_frames.py build 6 1      # 生成 build/精讲视频/ch06-1/：frames.pptx、timeline.json、tts_jobs.json、讲课版 pptx
  python tools/make_video_frames.py jobs 6         # 汇总第 6 章所有段的配音任务
"""
import json
import re
import sys
from pathlib import Path

from pptx.util import Pt

sys.path.insert(0, str(Path(__file__).parent))
import make_slides as ms  # noqa: E402
from make_video_slides import VideoDeck  # noqa: E402

SRC = ms.SLIDES / "video2"
OUT = ms.BUILD / "精讲视频"
EMU = 12700 * 0.75  # 1 像素（设计稿 1280 宽）= 9525 EMU
STATIC_MATRIX = {"matrix", "question", "number", "chart", "timeline"}


# ---------- 讲稿 ----------
# 英文术语读法（配音用）：先替换长的；字幕仍显示原文
EN_READ = {
    "TfidfVectorizer": "T F I D F vectorizer", "TF-IDF": "T F I D F", "IDF": "I D F", "TF": "T F",
    "train_test_split": "train test split", "fit_transform": "fit transform", "accuracy_score": "accuracy score",
    "read_csv": "read C S V", "test_size": "test size", "random_state": "random state", "min_df": "min D F",
    "ngram_range": "N gram range", "class_weight": "class weight", "scikit-learn": "sci kit learn",
    "stratify": "stratify", "jieba": "结巴", "waimai": "外卖", "csv": "C S V", "clf": "C L F",
    "SVM": "S V M", "JSON": "Jason", "BERT": "Bert", "Sigmoid": "sigmoid", "Token": "token",
    "macro avg": "macro average", "weighted avg": "weighted average",
    "F1": "F 一", "TP": "T P", "FN": "F N", "FP": "F P", "TN": "T N",
    # 通识课（第 1 章起）补充
    "DeepSeek-R1": "deep seek R 一", "DeepSeek-V3": "deep seek V 三", "DeepSeek": "deep seek",
    "GPT-4.5": "G P T 四点五", "GPT-4": "G P T 四", "GPT-3": "G P T 三", "GPT-2": "G P T 二", "GPT-1": "G P T 一",
    "ChatGPT": "chat G P T", "OpenAI": "open A I", "GPT": "G P T", "AlexNet": "Alex net", "ImageNet": "image net",
    "AlphaGo": "阿尔法狗", "MYCIN": "麦辛", "ELIZA": "伊莉莎", "Transformer": "transformer", "GPU": "G P U", "CPU": "C P U",
    "DENDRAL": "丹卓尔", "XCON": "X 康", "ResNet": "res net", "Kimi": "kimi", "RLHF": "R L H F", "RAG": "R A G", "Agent": "agent", "Sora": "sora", "AGI": "A G I", "AI": "A I",
    # 通识课第 2 章起
    "R1": "R 一", "o1": "O 一", "V3": "V 三", "Dropout": "drop out", "ReLU": "R E L U", "RNN": "R N N", "GRPO": "G R P O",
    "ERNIE": "ernie", "CEO": "C E O", "AlphaFold": "alpha fold", "PaddlePaddle": "paddle paddle", "PaddleOCR": "paddle O C R",
    "PyTorch": "py torch", "GLM": "G L M", "M6": "M 六", "DeepMind": "deep mind",
    "CO-STAR": "co star", "PDF": "P D F", "QLoRA": "Q lora", "LoRA": "lora", "MP3": "M P 三", "GB": "G B",
    "CNN": "C N N", "ViT": "V I T", "GAN": "G A N", "S-M-S-L-C": "S M S L C", "YOLO": "yolo", "Deepfake": "deep fake",
    "ReAct": "re act", "MCP": "M C P", "USB": "U S B", "CRISPE": "C R I S P E", "TRAE": "trae", "CodeBuddy": "code buddy",
    "OpenClaw": "open claw", "Moltbook": "molt book", "Dify": "dify",
    "DNA": "D N A", "LED": "L E D", "CT": "C T", "Halicin": "哈利辛", "ZAO": "Z A O", "Nightshade": "night shade",
}
_EN_RE = re.compile("|".join(sorted((re.escape(k) for k in EN_READ), key=len, reverse=True)))


# 多音字读法（配音用，同音字替换；字幕不变）
ZH_READ = {
    "当测试集": "荡测试集", "当垃圾": "荡垃圾", "表格的行": "表格的航", "一行": "一航", "两行": "两航",
    "调到": "条到", "都可以调": "都可以条", "调侃": "条侃", "教小孩": "交小孩",
    "差评": "岔评", "太差": "太岔", "特别差": "特别岔", "好或差": "好或岔", "都差": "都岔", "测试差很多": "测试岔很多", "差了将近": "岔了将近",
    "差很多": "岔很多", "只差": "只岔", "此消彼长": "此消彼涨", "难处": "难触", "就得": "就要",
}
# 关卡只拦真正容易读错的字（“分、率、中”等常见读法稳定的不拦）
POLY_STRICT = set("行调重长处差当教数藏转倒弹传朝称担干号假将禁卷闷宁铺强曲散省似宿挑兴压咽扎挣种乐觉更得")
_ZH_RE = re.compile("|".join(sorted((re.escape(k) for k in ZH_READ), key=len, reverse=True)))


def poly_gate(texts):
    """高风险字在上下文里的读音（pypinyin 按词标）≠ 单字默认读音 → 模型容易读错，要换写或进白名单"""
    try:
        from pypinyin import Style, pinyin
    except ImportError:
        return ["未装 pypinyin，跳过多音字关卡"]
    ok = set()
    wl = Path(__file__).parent / "polyphone_ok.txt"
    if wl.exists():
        ok = {l.split("\t")[0] for l in wl.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    out, seen = [], set()
    for t in texts:
        py = pinyin(t, style=Style.TONE)
        if len(py) != len(t):
            continue
        for i, ch in enumerate(t):
            if ch not in POLY_STRICT:
                continue
            ctx = t[max(0, i - 3):i + 4]
            if any(w in ctx and ch in w for w in ok):
                continue
            if py[i][0] != pinyin(ch, style=Style.TONE)[0][0] and ctx not in seen:
                seen.add(ctx)
                out.append(f"{ch}({py[i][0]})…{ctx}…")
    return out


_D = "零一二三四五六七八九"


def _int_cn(n):
    if n == 0:
        return "零"
    if n >= 10 ** 8:
        return "".join(_D[int(c)] for c in str(n))
    out, units = "", ["", "十", "百", "千"]
    def four(x):
        s, zero = "", False
        for i, u in zip(range(3, -1, -1), ["千", "百", "十", ""]):
            d = x // 10 ** i % 10
            if d:
                if zero:
                    s += "零"
                s += _D[d] + u
                zero = False
            elif s:
                zero = True
        return s
    hi, lo = divmod(n, 10000)
    if hi:
        out = four(hi) + "万" + (("零" if lo and lo < 1000 else "") + four(lo) if lo else "")
    else:
        out = four(lo)
    if out.startswith("一十"):
        out = out[1:]
    return out


def _num_cn(s):
    s = s.replace(",", "").replace(" ", "")
    if "." in s:
        a, b = s.split(".")
        return _int_cn(int(a)) + "点" + "".join(_D[int(c)] for c in b)
    return _int_cn(int(s))


def numbers(t):
    """阿拉伯数字 → 汉字读法：年份逐位读，百分数读“百分之”，其余按数值读"""
    t = re.sub(r"(\d{4})(?=\s*(年|—|-|～))", lambda m: "".join(_D[int(c)] for c in m.group(1)), t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*%", lambda m: "百分之" + _num_cn(m.group(1)), t)
    t = re.sub(r"(?<![A-Za-z])(\d+(?:\.\d+)?)", lambda m: _num_cn(m.group(1)), t)
    return t


def reading(t):
    t = re.sub(r"\{([^|{}]*)\|([^{}]*)\}", r"\2", t)
    t = _ZH_RE.sub(lambda m: ZH_READ[m.group(0)], t)
    t = _EN_RE.sub(lambda m: " " + EN_READ[m.group(0)] + " ", t).replace("  ", " ").replace("～", "到")
    return numbers(t)


def display(t):
    return re.sub(r"\{([^|{}]*)\|([^{}]*)\}", r"\1", t)


def chunks_of(notes, typ):
    notes = re.sub(r"\s*\n\s*", "", notes.strip())
    parts = notes.split(">>")
    if typ in STATIC_MATRIX:
        parts = ["".join(parts)]
    return parts


def sentences(text):
    out = []
    for s in re.findall(r"[^。！？]*(?:[。！？]+|$)", text):
        s = s.strip()
        if not s:
            continue
        # “……”单独成句：思考停顿
        m = re.match(r"^(……)(.*)$", s)
        if m:
            out.append("……")
            s = m.group(2).strip()
            if not s:
                continue
        out.append(s)
    return out


def sub_pieces(disp, limit=26):
    """一句字幕太长就在逗号处切开"""
    if len(disp) <= limit:
        return [disp]
    parts = re.findall(r"[^，；：、]*[，；：、]?", disp)
    pieces, cur = [], ""
    for p in parts:
        if not p:
            continue
        if cur and len(cur) + len(p) > limit:
            pieces.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        pieces.append(cur)
    out = []
    for p in pieces:  # 没有逗号的长句硬切
        while len(p) > limit + 6:
            out.append(p[:limit])
            p = p[limit:]
        out.append(p)
    return out


# ---------- 版面拆块 ----------
def box(sh):
    return sh.left, sh.top, sh.left + sh.width, sh.top + sh.height


def inside(a, b, pad=4 * 9525):
    """a 的中心在 b 里"""
    ax, ay = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
    return b[0] - pad <= ax <= b[2] + pad and b[1] - pad <= ay <= b[3] + pad


def is_container(sh):
    try:
        return (sh.shape_type == 1 and sh.auto_shape_type == ms.MSO_SHAPE.ROUNDED_RECTANGLE
                and sh.width > 110 * 9525 and sh.height > 56 * 9525)
    except Exception:
        return False


def split_units(slide, mark, typ):
    shapes = list(slide.shapes)[mark:]
    conts = [s for s in shapes if is_container(s)]
    # 只要最外层
    top = [c for c in conts if not any(o is not c and o.width * o.height > c.width * c.height and inside(box(c), box(o), 0)
                                      for o in conts)]
    static = set()
    if typ == "terminal" and top:
        static.add(max(top, key=lambda c: c.width * c.height).shape_id)
    if typ in ("scene",):
        for c in top:
            if any(p.shape_type == 13 and p.width > 200 * 9525 and inside(box(p), box(c)) for p in shapes):
                static.add(c.shape_id)
    if typ == "concept":
        static |= {c.shape_id for c in top}
    units = [c for c in top if c.shape_id not in static]
    if len(units) >= 2 or (units and static):
        units.sort(key=lambda c: (round(c.top / (60 * 9525)), c.left))
        groups = {c.shape_id: [c] for c in units}
        stat_boxes = [box(c) for c in top if c.shape_id in static]
        for s in shapes:
            if s.shape_id in groups or any(s is c for c in top):
                continue
            b = box(s)
            if any(inside(b, sb) for sb in stat_boxes):
                continue
            host = next((c for c in units if inside(b, box(c))), None)
            if host is None and s.shape_type == 1 and s.width < 60 * 9525:   # 步骤之间的箭头：跟左边那一块
                left = [c for c in units if c.left + c.width <= s.left + 9525 and abs((c.top + c.height / 2) - (s.top + s.height / 2)) < c.height / 2]
                host = max(left, key=lambda c: c.left) if left else None
            if host is not None:
                groups[host.shape_id].append(s)
        return "shapes", [groups[c.shape_id] for c in units]
    # 段落模式：段落最多的文本框
    tfs = [s for s in shapes if s.has_text_frame and len([p for p in s.text_frame.paragraphs if p.text.strip()]) >= 2]
    if not tfs:
        return "none", []
    tb = max(tfs, key=lambda s: len(s.text_frame.paragraphs))
    paras = [p for p in tb.text_frame.paragraphs if p.text.strip()]
    return "paras", paras


def apply_reveal(slide, mode, units, shown, current):
    if mode == "shapes":
        for i, grp in enumerate(units):
            if i >= shown:
                for s in grp:
                    s._element.getparent().remove(s._element)
            elif i == current:
                c = grp[0]
                c.line.color.rgb = ms.rgb(ms.ACCENT)
                c.line.width = Pt(3)
    elif mode == "paras":
        for i, p in enumerate(units):
            for r in p.runs:
                if i >= shown:
                    r.font.color.rgb = ms.rgb("FFFFFF")
                elif current is not None and i < current:
                    r.font.color.rgb = ms.rgb("A7B4BE")


# ---------- 画面 ----------
class FrameDeck(VideoDeck):
    def header(self, s, title, tag=None):
        super().header(s, title, tag)
        self._mark = len(s.shapes)

    def notes(self, slide, text):
        pass

    def finish_page_numbers(self):
        """画面版不显示页码（一页拆成多张画面，页码会乱）"""
        for tf, n, dark in self.page_boxes:
            for r in list(tf.paragraphs[0].runs):
                r._r.getparent().remove(r._r)

    def render(self, sd):
        """按类型画一页（不写备注），返回 (slide, 正文起点)"""
        self._mark = None
        t = sd["type"]
        if t == "mistake":
            self.compare_slide(sd, mistake=True)
        elif t in self.LAYOUTS:
            getattr(self, self.LAYOUTS[t])(sd)
        else:
            self.content_slide(sd)
        s = self.prs.slides[-1]
        return s, self._mark

    def build_frames(self, slides):
        for sd in slides:
            if sd["kind"] == "section":
                m = re.match(r"^(\d+(?:\.\d+)*) +(.*)$", sd["title"])
                self.sections.append((m.group(1), m.group(2)) if m else ("", sd["title"]))
        pages = []
        self.title_slide()
        pages.append({"title": "封面", "chunks": [{"slide": 0, "text": str(self.meta.get("narration", ""))}]})
        for sd in slides:
            if sd["kind"] == "section":
                m = re.match(r"^(\d+(?:\.\d+)*) +", sd["title"])
                self.cur_section = m.group(1) if m else ""
                self.section_slide(sd["title"])
                pages.append({"title": sd["title"], "chunks": [{"slide": len(self.prs.slides) - 1, "text": sd["notes"].strip()}]})
                continue
            parts = chunks_of(sd["notes"], sd["type"])
            page = {"title": sd["title"], "chunks": []}
            warn = None
            for k, part in enumerate(parts):
                s, mark = self.render(sd)
                if len(parts) > 1 and mark is not None:
                    mode, units = split_units(s, mark, sd["type"])
                    last = k == len(parts) - 1
                    shown = len(units) if last else min(k, len(units))
                    apply_reveal(s, mode, units, shown, (min(k, len(units)) - 1) if k else None)
                    if len(units) != len(parts) - 1:
                        warn = f"{len(parts) - 1} 个 >>，版面拆出 {len(units)} 块（{mode}）"
                page["chunks"].append({"slide": len(self.prs.slides) - 1, "text": part.strip()})
            if warn:
                print(f"  ! 「{sd['title']}」{warn}")
            pages.append(page)
        self.finish_page_numbers()
        return pages


def build(num, seg):
    c = ms.course()
    ch = ms.chapter_by_num(num, c)
    src = SRC / f"ch{num:02d}-{seg}.md"
    meta, slides = ms.parse_deck(src.read_text(encoding="utf-8"))
    out = OUT / f"ch{num:02d}-{seg}"
    out.mkdir(parents=True, exist_ok=True)
    deck = FrameDeck(c, ch, meta)
    pages = deck.build_frames(slides)
    deck.prs.save(out / "frames.pptx")
    # 配音任务：每句一个
    jobs, chars = [], 0
    for pi, pg in enumerate(pages):
        for ci, chk in enumerate(pg["chunks"]):
            chk["sentences"] = []
            for si, sent in enumerate(sentences(chk["text"])):
                jid = f"c{num:02d}s{seg}-p{pi:02d}-{ci}-{si:02d}"
                item = {"id": jid, "say": reading(sent), "show": display(sent)}
                if sent != "……":
                    jobs.append({"id": jid, "text": item["say"]})
                    chars += len(item["say"])
                chk["sentences"].append(item)
    # 整段配音任务：每个 >> 段一条（遇到“……”断开），保留句子边界供字幕对齐
    cjobs = []
    for pg in pages:
        for chk in pg["chunks"]:
            grp = []
            for item in chk["sentences"] + [{"show": "……"}]:
                if item["show"] == "……":
                    if grp:
                        cjobs.append({"id": grp[0]["id"] + "C", "text": "".join(g["say"] for g in grp),
                                      "sents": [g["id"] for g in grp], "lens": [len(g["say"]) for g in grp]})
                    grp = []
                else:
                    grp.append(item)
    # 多音字关卡：词里读音和单字默认读音不同、又没换写的，列出来（配音前要处理）
    bad = poly_gate([c["text"] for c in cjobs])
    if bad:
        print(f"  ! 多音字待确认 {len(bad)} 处：" + "；".join(bad[:15]))
    (out / "tts_chunks.json").write_text(json.dumps(cjobs, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "timeline.json").write_text(json.dumps({"meta": {k: str(v) for k, v in meta.items()}, "pages": pages},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "tts_jobs.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=0), encoding="utf-8")
    # 讲课版 pptx（给 5001 用：每页一张，备注是完整读法）
    v = VideoDeck(c, ch, meta)
    v.meta = dict(meta, narration=reading(str(meta.get("narration", ""))))
    for sd in slides:
        sd = dict(sd, notes=reading(sd["notes"].replace(">>", "")))
    vs = [dict(sd, notes=reading(sd["notes"].replace(">>", ""))) for sd in slides]
    prs = v.build(vs)
    prs.save(out / f"第{num:02d}章-第{seg}段 {ms.safe_name(meta['seg_title'])}.pptx")
    print(f"ch{num:02d}-{seg}：{len(pages)} 页，画面 {len(deck.prs.slides)} 张，配音 {len(jobs)} 句 {chars} 字，约 {chars / 250:.1f} 分钟")


if __name__ == "__main__":
    cmd, num = sys.argv[1], int(sys.argv[2])
    segs = [int(sys.argv[3])] if len(sys.argv) > 3 else sorted(int(p.stem.split("-")[1]) for p in SRC.glob(f"ch{num:02d}-*.md"))
    if cmd == "build":
        for k in segs:
            build(num, k)
    elif cmd == "jobs":
        allj = []
        for k in segs:
            allj += json.loads((OUT / f"ch{num:02d}-{k}" / "tts_jobs.json").read_text(encoding="utf-8"))
        (OUT / f"ch{num:02d}_tts_jobs.json").write_text(json.dumps(allj, ensure_ascii=False, indent=0), encoding="utf-8")
        print(len(allj), "句")
