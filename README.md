# 通信原理 · 作业精讲

[在线阅读](https://jgbrzzh.github.io/Communication-Principles-Homework/) · [打开离线网页版](docs/index.html) · [下载打印版 PDF](docs/handout.pdf) · [题目来源与核对](AUDIT.md)

覆盖教材第 1–7 章的 25 道带 ✓ 或 ☆ 的习题。同一道题按“题目、对应图、逐问推导、自检”组织。第 2 章扫描习题未见两类标记，第 8 章起随课堂进度补。

编排参考 [DSP-Homework](https://jgbrzzh.github.io/DSP-Homework/) 的学习路线、分章题号索引、逐题解答与流程速查。网页版在本地打开即可，随附 MathJax 3.2.2 并保留 MathML。第三方许可见 [MathJax LICENSE](docs/assets/mathjax/LICENSE)。

## 编辑和构建

源稿在 [handout](handout/) 下，章节按编号保存。增加章节时添加源文件、在 [学习路线](handout/00.md) 增加题号链接，并更新 [核对表](AUDIT.md)。保持题目标题的稳定锚点，格式如 {#q7-9}。讲义文件的图片路径相对于网页输出目录 docs，浏览以生成的网页版为准。

需要 Python 3 和 Pandoc 3。在本目录运行 **python build.py** 重建网页。打印网页版时会展开解答，并使用 A4 页面样式。已有出图文件随库保存。如需改图，使用 **python draw_figures.py**，需要 NumPy、Matplotlib、Pillow 和 Poppler，题图裁自同工作区扫描件。

GitHub Pages 从 **main** 分支的 **/docs** 发布。更新讲义后重新生成网页和打印版，再把更新推送到 main。
