"""视频版课件：slides/video/chNN-K.md → build/视频课件/第NN章-第K段 段标题.pptx

和课堂课件用同一套排版（tools/make_slides.py），区别：
- 每页备注都是完整的口播讲稿（配音系统直接读备注），封面讲稿写在 front matter 的 narration；
- 封面信息行改为“第 K 段 · 段标题”；
- 不自动插入章节导航页和思政页（视频里另行安排），每页都必须有讲稿。

用法：python tools/make_video_slides.py 6        # 第 6 章全部视频段
      python tools/make_video_slides.py 6 2      # 只生成第 6 章第 2 段
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import make_slides as ms  # noqa: E402

VIDEO = ms.SLIDES / "video"


class VideoDeck(ms.Deck):
    def __init__(self, c, ch, meta):
        super().__init__(c, ch, meta)
        self.cfg = dict(self.cfg, map=False)
        self.ideology = []

    def stamp(self, sd):
        """视频版不写建议用时"""
        return 0

    def title_slide(self):
        super().title_slide()
        s = self.prs.slides[-1]
        seg = f"第 {self.meta['segment']} 段 · {self.meta['seg_title']}"
        for shp in s.shapes:
            if shp.has_text_frame and shp.text_frame.text.startswith("理论 "):
                runs = [r for p in shp.text_frame.paragraphs for r in p.runs]
                runs[0].text = seg
                for r in runs[1:]:
                    r.text = ""
        self.notes(s, str(self.meta.get("narration", "")))


def check(prs, src):
    bad = []
    for i, s in enumerate(prs.slides, 1):
        note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        if len(note.strip()) < 20:
            bad.append(f"第 {i} 页没有讲稿")
        if "【建议" in note:
            bad.append(f"第 {i} 页讲稿里还有【建议】提示")
    for b in bad:
        print(f"  ! {src.name}：{b}")
    return not bad


def build(num, seg):
    c = ms.course()
    ch = ms.chapter_by_num(num, c)
    src = VIDEO / f"ch{num:02d}-{seg}.md"
    meta, slides = ms.parse_deck(src.read_text(encoding="utf-8"))
    deck = VideoDeck(c, ch, meta)
    prs = deck.build(slides)
    ok = check(prs, src)
    chars = sum(len(re.sub(r"\s", "", s.notes_slide.notes_text_frame.text)) for s in prs.slides if s.has_notes_slide)
    out = ms.BUILD / "视频课件" / f"第{num:02d}章-第{seg}段 {ms.safe_name(meta['seg_title'])}.pptx"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    miss = f"（缺少{'、'.join(sorted(deck.missing))}）" if deck.missing else ""
    print(f"已生成 {out.relative_to(ms.ROOT)}：{deck.page} 页，讲稿 {chars} 字，"
          f"按每分钟 230 字约 {chars / 230:.1f} 分钟{miss}{'' if ok else '，讲稿待补'}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    num = int(sys.argv[1])
    segs = [int(sys.argv[2])] if len(sys.argv) > 2 else sorted(
        int(p.stem.split("-")[1]) for p in VIDEO.glob(f"ch{num:02d}-*.md"))
    for k in segs:
        build(num, k)
