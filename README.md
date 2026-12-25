# 实验四 · 栈与队列

[实验报告 PDF](report/实验四-张嘉洋-2025310689.pdf) · [Word 文档](report/实验四-张嘉洋-2025310689.docx) · [讲解视频](output/stack/video.mp4)

下载本仓库 ZIP 并解压，双击 HTML 即可离线试玩。视频如无法预览，请下载后播放。

| 内容 | 文件 |
| --- | --- |
| 游戏 | [闯关答题](output/stack/courseware_game.html) · [知识配对](output/stack/match_game.html) · [Canvas 拖放](output/canvas_upgrade/canvas_drag_game.html) |
| 视觉对照 | [原版](output/visual_upgrade/video_visual_reference.mp4) · [动画版](output/visual_upgrade/video_visual_upgrade.mp4) |
| 时长对照 | [固定时长](output/base/video.mp4) · [单知识点](output/single/video.mp4) |
| 源码 | [主流程](workflow.py) · [视频渲染](render.py) · [视觉升级](visual_upgrade.py) · [拖放游戏](build_visual_game.py) |

# 实验四 · 离线课件工作流（独立实现）

教师本次提供实验指南与报告模板，未附课程 Git 仓库、原始 Markdown 课件与 Remotion 组件。本项目依据指南在独立文件内复建固定时长基线，而不是声称运行了教师原仓库。stack_queue.md 根据指南展示的知识主题及第一题格式重建，media_color.md 为自备课件。

## 环境
Python 3.10+、Pillow、FFmpeg/FFprobe、可用中文字体；Node.js（仅测试游戏）。无需服务器、外部 API、模型或网络密钥。Linux 实测环境使用 Noto Sans CJK；Windows 可设置 LAB4_FONT 和 LAB4_BOLD_FONT 环境变量为本机支持中文的字体文件路径。若字体为 TTC，默认 Noto CJK 为简中索引2，其他字体使用索引0。安装 Pillow：python -m pip install Pillow（仅首次安装依赖可能需联网）。

## 复现
在项目根目录运行：
```bash
python workflow.py input/stack_queue.md --out output/stack --render
python workflow.py input/stack_queue.md --out output/base --baseline --render
python workflow.py input/media_color.md --out output/media
python workflow.py input/stack_queue.md --out output/single --single --render
python workflow.py input/stack_queue.md input/media_color.md --out output/merged --budget 360
python workflow.py input/bad_options.md --out output/bad_options
python workflow.py input/bad_duplicate.md --out output/bad_duplicate
python workflow.py input/stack_queue.md --out output/fallback --generator llm
node test_game.cjs
```
两个坏样本预期 exit=2。--generator llm 不发起请求，只演示无配置时确定性降级，绝非真实 LLM 结果。

## 产物
- output/stack/video.mp4：157 秒、1280×720、30fps、静帧讲解与定时揭晓答案；无配音。
- output/stack/courseware_game.html：离线选择题、乱序、连对与错题回炉。
- output/stack/match_game.html：概念与解释配对。
- 各输出目录的 workflow.json、props.json、render.json、render.log 记录脚本与证据；stills 为渲染器真实画面。日志中的脚本耗时会随机器变化。
- output/game_tests.json：执行内联脚本的 Node DOM 测试替身结果，不等同真实浏览器测试。

## 浏览器复核（建议提交之前执行）
双击 courseware_game.html；F12 → Network → Offline，刷新。打开设备工具栏（Ctrl+Shift+M），宽度改成 440，截图；完成至少一道题，故意答错一道并进入回炉；Console 检查错误。配对版同理。答题数据在离线 HTML 中明文可查，不适合正式考试。当前执行环境缺少可用浏览器内核，未伪造运行截图或宣称完成这项实机检查。

## 加分方向 D：批量生成与渲染缓存
按输入课件逐个生成完整结果；缓存键包括 props、渲染器源码、字体内容与 FFmpeg 版本，命中后复核视频 SHA-256，再复制产物。
```bash
python cached_batch.py input/stack_queue.md input/media_color.md --out output/batch_cold --cache output/render_cache
python cached_batch.py input/stack_queue.md input/media_color.md --out output/batch_warm --cache output/render_cache
```
首次比较前需要删除或指定一个新的空缓存目录；单次运行结果依设备和负载变化。缓存占用磁盘，修改任何输入后会重新渲染。当前仅按脚本顺序逐份执行，不涉及并行或模型调用。

## E/F 升级探索（尚未满足盲评条件，不宣称加分）
执行 python upgrade_all.py 从栈与队列课件重建基线、生成两段25秒视频与Canvas拖放题。Python、Pillow、FFmpeg 和中文字体要求见上文。
视频用 Pillow + FFmpeg 动画化片头进度与栈的入栈/出栈示意；是栈专题的25秒片段，不是完整课程视频，也未使用 Manim/Remotion。两个片段 source、渲染耗时和大小见 output/visual_upgrade/visual_report.json；参考片段制作时间没有单独记录，不可做同口径渲染耗时比较。
游戏为 Canvas 自定义轻量交互分支，点击按钮为辅助替代方案。题目与课件 props 一致，无外链，答案在本地明文。node test_canvas_game.cjs 仅是模拟 DOM/Canvas 测试，不等于实机浏览器或 440 px 截图；实际可交互首屏时间、断网需浏览器复测。
邀请 5—10 人分别在不告知版本的前提下观看、试玩并填写盲评记录表.csv；实际盲评达标、必做项通过及教师认定后，才能按指南申请 E/F 加分。5 种玩法基线与之前一样是按指南复建的独立实现，不是老师的原项目。
