# 抽象奶龙桌宠

一个用 PySide6 写的 Windows 桌面宠物：无边框透明、始终置顶、可拖拽、会呼吸、会说话、会掉到桌面底部。
形象来自**奶龙抽象版**（那套“邪恶抽象变异奶龙”表情包），台词走抽象圈那套梗。

![六姿势预览](preview_six.png)

## 下载 / 直接使用

到 [Releases](https://github.com/duxinyan666/abstract-nailong/releases) 下载 `abstract-nailong-pet.exe`（约 46 MB，Windows x64），双击即用，无需装 Python。

- 单文件 exe，首次启动有 3–5 秒解压时间
- 若弹 SmartScreen，点「更多信息 → 仍要运行」
- 建议先放到固定目录（如 `D:\Tools\Nailong\`），「开机自启」会记录这个路径
- 运行时会在 `%APPDATA%\YellowPet\config.json` 记住位置、大小和姿势

## 操作方式

| 操作 | 效果 |
| --- | --- |
| 左键按住拖动 | 拖到屏幕任意位置，松手掉到屏幕底部 |
| 单击 | 摸摸头，挤压回弹 + 一句抽象台词 |
| 双击 | 换姿势（6 个循环） |
| 滚轮 | 放大缩小 |
| 右键 | 换姿势、大小、重力下落、说话气泡、总是最上层、隐藏到托盘、开机自启、退出 |
| 托盘图标双击 | 显示 / 隐藏 |

待机时它会呼吸、每 12–22 秒随机换姿势或嘀咕一句，偶尔触发一句稀有台词。

## 6 个姿势与台词

| 姿势 | 素材 | 台词示例 |
| --- | --- | --- |
| 托腮发呆 | pose1 | 我是奶龙 / 我才是奶龙 / 你才是奶龙 / 战术发呆，请勿打扰 |
| 思考人生 | pose2 | 我在思考一个很抽象的问题 / 安迪 / 卡脚先 / 无了 |
| 祈祷天使 | pose3 | 愿奥特曼今天休息 / 阿门，愿奶龙不被打 / 做你的小公主 |
| 双手比心 | pose4 | 今夜星光闪闪，我爱你的心暖暖 / 我是你的小美味 |
| 摊手啊？ | pose5 | 啊？ / 关我什么事 / 我看不懂，但我大受震撼 |
| 捧腹大笑 | pose6 | 哈哈哈哈哈哈 / 绷不住了 / 嘎嘎滴辣虾 |

- 摸头彩蛋：别摸，犯甲沟炎了 / 饿饿饿饿饿 / 摸我可以，别发我
- 稀有台词：爱发奶龙的小朋友你们好啊 / 贝利亚又来了，我先躲一下 / 此处应有水牛笑声

## 实现要点

- `QWidget` + `Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint` + `WA_TranslucentBackground` 做透明无边框置顶
- 呼吸、挤压回弹、抖动都是绘制时对 QPixmap 做缩放变换，脚下用 `QRadialGradient` 画接触阴影
- 拖拽用 `globalPosition` 与窗口偏移计算，松手后 16ms 定时器做重力 + 落地挤压
- 气泡是独立的透明 Tool 窗口，绘制圆角矩形 + 小尖角，跟随桌宠移动并在屏幕内自动收边
- 开机自启走 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- 单实例用 `CreateMutexW` 判断，避免重复启动

## 文件结构

```
abstract-nailong/
├── main.py                  # 桌宠主程序
├── assets/                  # 透明底素材 pose1-6 + icon.png
├── pet.ico                  # exe / 托盘图标
├── preview_six.png          # 六姿势预览图
├── prepare_assets.py        # 前三张：裁边、缩放、生成 ico
├── prepare_new_poses.py     # 后三张：处理抠图结果、裁边、底部淡出
├── 抽象奶龙桌宠.spec         # PyInstaller 配置
└── README.md
```

## 自己跑 / 重新打包

```powershell
python -m pip install PySide6 pillow pyinstaller
python main.py        # 直接跑源码

python -m PyInstaller --noconfirm --clean --onefile --windowed --icon pet.ico --add-data "assets;assets" --name "抽象奶龙桌宠" main.py
```

产物在 `dist/` 下。

## 加姿势 / 改台词

1. 新图抠成透明 PNG，缩放到高 420，存进 `assets/pose7.png`；
2. `main.py` 的 `POSES` 里加 `("pose7", "姿势名", "assets/pose7.png")`；
3. `LINES` 里加同名 key 的台词列表。

## 备注

- 前三个姿势是原作图；后三个（比心、摊手、捧腹大笑）以原作图为风格参考生成，材质配色对齐但不是原图。
- 原图三张是“身体被画面底边截断”的构图，所以素材底部做了 9px 淡出 + 脚下接触阴影，贴着任务栏很自然；拖到屏幕中间时底部是平口。
- 台词只取了抽象圈的常见梗，避开涉歧视与人身攻击的部分。
- 奶龙形象版权归原方所有，本仓库仅作个人学习与桌面玩具用途。
