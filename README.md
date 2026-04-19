Live Assist Console MVP

本项目是一个面向 Windows 本地运行的半无人直播辅助中控台 MVP，使用 Python + PySide6 开发，并为 OBS 控制、TTS 适配、提词器、风控检测、日志记录与脚本管理提供基础实现。

功能概览
- 商品脚本管理：JSON 存储商品话术，默认包含拖把、电动绞肉机、电动和面机三个示例商品。
- TTS 生成与播放：提供 mock / Piper / XTTS / CosyVoice 统一接口，MVP 默认使用 mock 生成静音 wav 缓存，便于离线演示。
- 提词器窗口：独立置顶窗口显示当前讲解句子。
- OBS 场景切换：基于 obs-websocket，支持关闭 OBS 后以 mock 模式运行。
- 日志记录：控制台 + 文件日志。
- 风控词检测：对当前文案进行基础命中检测，支持严格模式拦截播放。
- 热键支持：上一句、下一句、生成播放、切换场景。

目录结构
- run.py
- requirements.txt
- config/demo_config.json
- data/scripts/*.json
- logs/
- cache/audio/
- src/live_assist_console/
  - adapters/obs_controller.py
  - models/config.py
  - models/script.py
  - services/
  - ui/
  - utils/
  - main.py

启动方式
1. 创建虚拟环境并安装依赖
   Windows:
   python -m venv .venv
   .venv\\Scripts\\activate
   pip install -r requirements.txt

   Linux:
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

2. 启动程序
   python run.py

3. 指定配置启动
   python run.py --config config/demo_config.json

Windows 一键启动
- 双击 start_windows.bat
  - 自动切换到项目目录
  - 优先使用 .venv\\Scripts\\pythonw.exe 静默拉起 GUI
  - 如未找到 pythonw，会自动回退到 py / python
  - 若首次启动缺少依赖，会提示先执行 pip install -r requirements.txt
- 双击 start_windows_hidden.vbs
  - 以隐藏控制台方式调用 start_windows.bat
  - 适合放到桌面作为“尽量只显示窗口、不显示黑框”的启动入口
- 右键使用 PowerShell 执行 start_windows.ps1
  - 便于公司电脑统一走 PowerShell 启动策略

推荐桌面启动方式
- 最省事：把 start_windows_hidden.vbs 的快捷方式发送到桌面
- 如需看到报错日志：把 start_windows.bat 的快捷方式发送到桌面
- 首次部署时建议先运行一次 start_windows.bat，确认 Python 与依赖已安装完成

OBS 配置
- 默认配置文件位于 config/demo_config.json
- 如果要连接本机 OBS，请先安装 obs-websocket 5.x，并将 enabled 改为 true
- 默认端口 4455

TTS 说明
- 当前 MVP 默认 provider=mock
- 已预留 provider 名称：piper / xtts / cosyvoice
- 如需接入真实 TTS，可在 src/live_assist_console/services/tts_service.py 中补充对应命令调用或 API 逻辑

热键默认值
- 上一句：Ctrl+Alt+Up
- 下一句：Ctrl+Alt+Down
- 生成播放：Ctrl+Alt+P
- 切换场景：Ctrl+Alt+S

Demo 数据
- 拖把：data/scripts/mop.json
- 电动绞肉机：data/scripts/mincer.json
- 电动和面机：data/scripts/kneader.json

Windows 目标说明
- 项目主要面向 Windows 本地运行
- Linux 环境可用于基础语法验证和静态检查
- 如果 Linux 无桌面环境，GUI 启动可能失败，但不影响代码结构验证
- run.py 已增加 Windows 双击启动时的目录切换与弹窗报错兜底，减少 pythonw 场景下“无响应但无提示”的情况

建议后续增强
- 接入真实 Piper / XTTS / CosyVoice 推理
- 增加脚本编辑器与批量导入
- 增加全局系统级热键
- 增加音频播放状态、队列与中断控制
- 增加 OBS 场景列表同步与连接状态展示
