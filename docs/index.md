# 人工智能通识教程

**面向全体专科、本科学生（含非人工智能专业）的《人工智能通识教程》网络教材**

本网络教材依据吴迪、龚志武主编《人工智能通识教程》（东南大学出版社，2026 年）编写，章节结构和节号与纸质教材基本一致。在此基础上，编者逐条核对了书中的事实和数据，并增加了学前导读、交互动画、随堂小测、在线体验和课后练习。

<!-- 书名、课程信息框和“目录与在线体验”表由 python tools/course.py sync 根据 course.yml 生成；全书概览表由 python tools/book_stats.py 生成 -->

<!-- course:start -->
!!! abstract "课程信息"
    2 学分 · 36 学时 · 第 1 学期 · 8 章 · 19 个体验 · 期末开卷或闭卷（由任课教师定）
<!-- course:end -->

<!-- showcase:start -->
## 先玩一玩

<p class="sc-tagline">人人都该懂的 AI：会用、会辨、会防</p>

<div class="showcase" aria-label="精选交互动画">
<ol class="sc-list">
<li data-sim="sims/diffusion-noise/main.html" data-video="assets/showcase/diffusion-noise" data-title="扩散：加噪与去噪" data-play="AI 绘画的原理，看画面一点点浮现。"><img src="assets/showcase/diffusion-noise.jpg" alt="扩散：加噪与去噪截图" loading="lazy"><p class="sc-hook">从一片雪花噪声里，一步步“雕”出一幅画</p><p><b>扩散：加噪与去噪</b>　AI 绘画的原理，看画面一点点浮现。</p><p><a href="sims/diffusion-noise/main.html">打开动画</a>　<a class="sc-chap" href="chapters/04-vision-audio/4-2/" title="第 4 章 视听觉醒：机器眼中的光与影">去读第4章 →</a></p></li>
<li data-sim="sims/deepfake-spot/main.html" data-video="assets/showcase/deepfake-spot" data-title="找破绽：AI 生成图像鉴别" data-play="8 张图逐一判断，再看破绽解析。"><img src="assets/showcase/deepfake-spot.jpg" alt="找破绽：AI 生成图像鉴别截图" loading="lazy"><p class="sc-hook">这张图是拍的，还是 AI 画的？</p><p><b>找破绽：AI 生成图像鉴别</b>　8 张图逐一判断，再看破绽解析。</p><p><a href="sims/deepfake-spot/main.html">打开动画</a>　<a class="sc-chap" href="chapters/04-vision-audio/4-7/" title="第 4 章 视听觉醒：机器眼中的光与影">去读第4章 →</a></p></li>
<li data-sim="sims/adversarial-example/main.html" data-video="assets/showcase/adversarial-example" data-title="对抗样本" data-play="拖动噪声强度，看模型的信心怎样崩塌。"><img src="assets/showcase/adversarial-example.jpg" alt="对抗样本截图" loading="lazy"><p class="sc-hook">加一点人眼看不出的噪声，AI 就认错了</p><p><b>对抗样本</b>　拖动噪声强度，看模型的信心怎样崩塌。</p><p><a href="sims/adversarial-example/main.html">打开动画</a>　<a class="sc-chap" href="chapters/07-safety/7-2/" title="第 7 章 安全防线：给 AI 装上“刹车”">去读第7章 →</a></p></li>
<li data-sim="sims/prompt-rewrite/main.html" data-video="assets/showcase/prompt-rewrite" data-title="提示词改写前后" data-play="勾选六个要素，看回答怎样变化。"><img src="assets/showcase/prompt-rewrite.jpg" alt="提示词改写前后截图" loading="lazy"><p class="sc-hook">同一个需求，换个问法，回答好很多</p><p><b>提示词改写前后</b>　勾选六个要素，看回答怎样变化。</p><p><a href="sims/prompt-rewrite/main.html">打开动画</a>　<a class="sc-chap" href="chapters/03-language/3-5/" title="第 3 章 语言智能：与机器对话的艺术">去读第3章 →</a></p></li>
<li data-sim="sims/moral-machine/main.html" data-video="assets/showcase/moral-machine" data-title="自动驾驶的道德两难" data-play="8 个情境做选择，再看你的偏好。"><img src="assets/showcase/moral-machine.jpg" alt="自动驾驶的道德两难截图" loading="lazy"><p class="sc-hook">刹车失灵的一瞬间，你会怎么选？</p><p><b>自动驾驶的道德两难</b>　8 个情境做选择，再看你的偏好。</p><p><a href="sims/moral-machine/main.html">打开动画</a>　<a class="sc-chap" href="chapters/08-ethics/8-5/" title="第 8 章 伦理边界：人机共存的未来法则">去读第8章 →</a></p></li>
</ol>
</div>
<!-- showcase:end -->

## 这本书讲什么

今天，几乎每个人的手机里都有大模型：它能陪你聊天、帮你写报告、给你画海报、替你订行程。可它究竟是怎么“想”的？为什么有时一本正经地胡说八道？AI 换脸诈骗怎样防？AI 画的画有没有版权？它会不会抢走我的工作？

全书分 8 章，按“是什么—怎样学—能做什么—怎样用好、管好”展开：第 1 章认识 AI 的定义、三次浪潮和大模型的三大支柱；第 2 章打开大模型的“发动机舱”，看神经网络怎样学习、推理模型怎样“慢思考”、Transformer 为什么改变了一切；第 3 章学会和大模型对话，掌握提示词工程和 RAG；第 4 章看机器怎样看、听、说、画，以及怎样识别深度伪造；第 5 章从聊天走向办事，用零代码平台搭建自己的智能体；第 6 章用三层融合模型分析 AI 怎样改变各行各业，为自己的专业设计 AI+X 方案；第 7 章认识 AI 面临的安全风险和防御办法；第 8 章讨论版权、偏见、人机关系和 AI 治理。

## 本书的特点

- **零基础友好**：每节开头的“学前导读”用生活中的例子讲清本节要点，并标出哪些内容只需了解；公式和代码都放在“深入一步（选学）”里，跳过不影响学习；
- **事实经过核对**：AI 领域变化很快，编者逐条核对了纸质版的事实、数据和引文，更正和更新共 281 处，见[网络版与纸质版对照](errata.md)；企业自己公布的数据注明“企业公布”，虚构的情景注明“情景模拟”；
- **28 个交互动画**：感知机与异或、梯度下降、注意力、温度与采样、RAG 开卷考试、扩散模型、对抗样本、差分隐私、偏见审计、道德两难……抽象的原理都可以在浏览器里亲手操作；
- **19 个在线体验**：只需浏览器和国产 AI 工具，和大模型玩一局图灵测试、改写提示词、用五要素公式生成图片、搭一个学习助手智能体、当一回红队、做一次偏见体检；
- **在线练习**：每节有随堂小测，每章有 15 道左右的课后练习，选择题和判断题可以在网页上直接作答并查看解析；另有[期末复习与模拟卷](mock-exam.md)；
- **立德树人**：每章有课程思政和法律底线提示，[附录 A](appendix/a-laws.md) 汇总了与 AI 最相关的法律法规。

## 全书概览

<!-- stats:start -->

| 章 | 正文字数 | 体验 | 课后练习<br>（可在线作答） | 术语 | 参考文献 | 交互动画 |
|---|---|---|---|---|---|---|
| [第 1 章](chapters/01-ai-intro/index.md) | 2.0 万 | 2 | 15（12） | 16 | 9 | 5 |
| [第 2 章](chapters/02-ml-logic/index.md) | 1.5 万 | 2 | 15（12） | 12 | 7 | 4 |
| [第 3 章](chapters/03-language/index.md) | 1.4 万 | 3 | 15（12） | 11 | 6 | 4 |
| [第 4 章](chapters/04-vision-audio/index.md) | 1.3 万 | 3 | 15（12） | 10 | 5 | 4 |
| [第 5 章](chapters/05-agents/index.md) | 1.6 万 | 3 | 15（12） | 7 | 8 | 3 |
| [第 6 章](chapters/06-ai-plus-x/index.md) | 1.5 万 | 2 | 15（12） | 5 | 6 | 2 |
| [第 7 章](chapters/07-safety/index.md) | 1.4 万 | 2 | 15（12） | 10 | 3 | 3 |
| [第 8 章](chapters/08-ethics/index.md) | 1.7 万 | 2 | 15（12） | 11 | 5 | 3 |
| **合计** | **12.4 万** | **19** | **120（96）** | **82** | **49** | **28** |

正文字数只统计汉字，不含代码和课后练习；单选、多选和判断题可以在网页上直接作答。配套学习资源：[交互动画](sims/index.md) 28 个 · [学习图谱](learning-graph/index.md) 82 个概念 · [常见问题](faq/index.md) 19 问 · [术语表](appendix/glossary.md) 82 条。

<!-- stats:end -->

## 目录与在线体验

<!-- toc:start -->
| 章节 | 体验 |
|---|---|
| [第 1 章 AI导论：掀开智能的神秘面纱](chapters/01-ai-intro/index.md) | 体验 1-1 和大模型玩一局图灵测试<br>体验 1-2 同一问题问两个国产模型 |
| [第 2 章 机器学习的底层逻辑：从猫狗识别到深度推理](chapters/02-ml-logic/index.md) | 体验 2-1 深度思考开关对比<br>体验 2-2 识图找错 |
| [第 3 章 语言智能：与机器对话的艺术](chapters/03-language/index.md) | 体验 3-1 提示词改写前后对比<br>体验 3-2 文档知识库问答<br>体验 3-3 两个模型盲评 |
| [第 4 章 视听觉醒：机器眼中的光与影](chapters/04-vision-audio/index.md) | 体验 4-1 五要素文生图<br>体验 4-2 让机器听和说<br>体验 4-3 真假鉴别 |
| [第 5 章 从工具到伙伴：智能体（AI Agent）](chapters/05-agents/index.md) | 体验 5-1 零代码搭一个学习助手<br>体验 5-2 看智能体怎样办事<br>体验 5-3 智能体安全体检 |
| [第 6 章 AI+X：跨界融合与应用爆发](chapters/06-ai-plus-x/index.md) | 体验 6-1 AI+我的专业：做一个小原型<br>体验 6-2 数据核查员 |
| [第 7 章 安全防线：给 AI 装上“刹车”](chapters/07-safety/index.md) | 体验 7-1 当一回红队<br>体验 7-2 隐私保护两步走 |
| [第 8 章 伦理边界：人机共存的未来法则](chapters/08-ethics/index.md) | 体验 8-1 给 AI 做一次偏见体检<br>体验 8-2 我的 AI 学习使用公约 |

附录：[A 核心法律法规必读](appendix/a-laws.md) · [B 参考文献](appendix/b-references.md) · [C 术语表](appendix/glossary.md)
<!-- toc:end -->

## 配套资源

- [交互动画](sims/index.md)、[学习图谱](learning-graph/index.md)、[常见问题](faq/index.md)、[工具快照](tool-snapshot.md)
- [课程描述](course-description.md)：学时分配和考核方式建议
- 课件、教案和 Word/PDF 版教材：见仓库的 Releases 页面
