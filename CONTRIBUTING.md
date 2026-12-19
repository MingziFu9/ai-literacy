# 协作指南

这份指南写给一起建设《人工智能通识教程》课程资源的老师。读完就能开始改内容。

## 仓库里有什么

| 想改的内容 | 改哪里 | 改完怎么看效果 |
|---|---|---|
| 教材正文 | `docs/chapters/<章>/` 下各节的 `.md` | `mkdocs serve` 本地预览，或合并后看网页 |
| 交互动画 | `docs/sims/<动画名>/main.html` | 浏览器直接打开 |
| 课后练习、模拟卷 | 各章 `summary.md`；模拟卷由 `tools/make_mock_exam.py` 生成 | 同正文 |
| 对纸质版的改动记录 | `data/errata.yml`，再运行 `python tools/make_errata.py` | 网页“网络版与纸质版对照”页 |
| 课件 | `slides/chNN.md` 底稿 | `python tools/make_slides.py build N` |
| 教案 | `lesson-plans/chNN.yml` | `python tools/make_lesson_plan.py build N` |
| 精讲视频讲稿 | `slides/video2/chNN-K.md`（每章 4 段） | 见 `tools/精讲视频流水线.md` |
| 术语 | `docs/appendix/` 术语表和 `系列公共术语表.md` | 同正文 |

课程整体情况、已有成果和待办见 [`工程文档.md`](工程文档.md)。

## 最简单的参与方式：网页上直接改

不需要装任何软件。

1. 在 GitHub 上打开要改的文件，点右上角的铅笔图标。
2. 改好后在页面下方写一句说明，选择 “Create a new branch … and start a pull request”。
3. 点 “Propose changes”，再点 “Create pull request”。
4. 等另一位老师看过并合并，几分钟后网页自动更新。

只想指出问题、不想自己改，就在 **Issues** 里新建一条，选“内容勘误”或“改进建议”。

## 在本机改（改动较多时）

```bash
git clone https://github.com/MingziFu9/ai-literacy.git
cd ai-literacy
git checkout -b ch03-提示词示例更新      # 一件事一个分支
pip install -r requirements-docs.txt
mkdocs serve                              # 浏览器打开 http://127.0.0.1:8000 预览
# ……修改……
mkdocs build --strict                     # 提交前确认没有警告
git add -A && git commit -m "第 3 章：更新提示词示例"
git push -u origin ch03-提示词示例更新
```

然后到 GitHub 上发起 Pull Request。

## 约定

- **不直接改 main。** 所有改动走分支和 Pull Request，至少一位其他老师看过再合并。main 一合并，网页就会更新。
- **一个 Pull Request 只做一件事**，标题写清楚“第几章 + 改了什么”。
- **分支命名**：`chNN-简短说明`（内容）、`slides-chNN`（课件）、`video-chNN`（讲稿）、`fix-说明`（修错）。
- **写作要求**见 [`编写规范.md`](编写规范.md)。本课特别要注意：
  - 面向零基础、非 AI 专业的学生，先讲生活里的例子，再讲概念。
  - 公式和代码放进“深入一步（选学）”折叠框。
  - 企业自己公布的数据标“企业公布”，虚构情景标“情景模拟”，实操用国产工具。
  - 发现纸质版的事实错误，直接在正文改正，同时在 `data/errata.yml` 记一条。
- **事实和数据要有出处**，在 Pull Request 说明里贴上来源链接。
- **生成的文件不提交**：`build/`、`site/`、.pptx、.docx、视频。课件和教案只提交底稿。
- **大文件不进仓库**：视频、音频放在 Releases 或学校平台，仓库里只放讲稿。
- **不提交内部信息**：服务器地址、账号、密码、学生信息都不要写进仓库。这是公开仓库。

## 分工与进度

- 认领任务：在对应 Issue 下留言“我来”，或把自己设为 Assignee，避免两个人改同一处。
- 章节负责人写在 `.github/CODEOWNERS`（待填），对应章节的 Pull Request 会自动请负责人审阅。
- 待办清单见 `工程文档.md` 第六节，也可以逐条建成 Issue。
