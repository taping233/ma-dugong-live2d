# 马督工和小海豹 · Live2D V4

非官方同人模型。支持摊手、举指、挥手、抱海豹和抚背。小海豹可以眨眼、点头和摆尾。

**[下载 V4 完整包](https://github.com/taping233/ma-dugong-live2d/releases/download/v4.0.0/MaDugong-V4.zip)** · [宣传片 MP4](https://github.com/taping233/ma-dugong-live2d/releases/download/v4.0.0/MaDugong-V4-PV.mp4) · [版本与校验值](https://github.com/taping233/ma-dugong-live2d/releases/tag/v4.0.0)

![马督工和小海豹](docs/cover.png)

## 怎么使用

解压完整包，使用支持 Cubism 5 的播放器打开下列入口。首次试用建议播放 **Demo**。

| 版本 | 入口 | 适用场景 |
| --- | --- | --- |
| 桌前三景 | [Studio/Dugong/Dugong.model3.json](Studio/Dugong/Dugong.model3.json) | 默认坐姿，可切换夜景直播间、桥梁建设现场和海岸灯塔 |
| 透明人物 | [Solo/Dugong/Dugong.model3.json](Solo/Dugong/Dugong.model3.json) | 自配背景、叠加到视频或直播画面 |

保留整个运行目录和相对路径。使用 VTube Studio 时，可将两个版本的 Dugong 文件夹分别复制到 Live2DModels 下，改成不同文件夹名。场景表情互斥，切换前关闭上一个，也可以将 ParamScene 设为 0、1、2。

- **手势**　Wave 挥手，Present 摊掌，Point 举指，Hug 抱起小海豹。
- **海豹互动**　先打开“抱海豹”表情，再选 Pat 抚背、SealBlink 眨眼或 SealIdle 待机。
- **面捕**　Demo 和 Talk 含预设口型。使用麦克风时关掉它们，映射到 ParamMouthOpenY。手势为预设动作，不跟踪单根手指。

## 三种桌前场景

独立桌面前景遮挡腰部，手臂和海豹在桌面上方活动。以下为运行模型渲染。

![三景坐姿](docs/scenes.jpg)

## 编辑与重建

仓库包含两个可加载的模型、贴图、动作和生成脚本。完整包还提供分层 PSD、三张独立背景、音乐和音效分轨、宣传片。早期 .cmo3 和 .can3 工程不能还原 V4，公开版不包含它们。

使用模型无需 Python。开发时先保留副本，在仓库根目录运行以下命令。脚本会覆盖副本中的模型和动作，依赖随仓库提供的基础网格与贴图。

    python -m pip install -r requirements.txt
    python Solo/Source/Gestures/kit.py
    python Solo/Source/motion.py
    python Solo/Source/upgrade.py
    python Studio/Source/Gestures/kit.py

若修改了动作，将对应的 motion3.json 同步至桌前版，保留桌前版独有的模型入口、场景表情与贴图。两版各有 13 组动作，已用 Cubism Core 5.1 离线解算。未实测 VTube Studio 摄像头、麦克风和快捷键。宣传片为离线渲染，含额外灯光和剪辑。

## 许可与致谢

原创 Python 代码使用 [MIT](LICENSE)。原创素材采用 [CC BY-NC 4.0](ASSETS.md)，署名后可非商业使用和改作。人物、节目和其他第三方权利不随本项目授权。感谢 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 项目。
