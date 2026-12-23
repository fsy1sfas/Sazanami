# 涟湖 · SAZANAMI

**从第四名追到第一只用了 4.075 秒。你能跑赢那台青色影子吗？**

[看 52 秒实机演示](https://www.bilibili.com/video/BV1nGUXzREHr/) · [下载 Windows 64 位游戏](https://github.com/fsy1sfas/Sazanami/releases/latest) · [驾驶说明](Distribution/驾驶说明.txt) · [实跑数据](docs/race.json) · [素材署名](NOTICE.md)

一条 3.93 公里的环湖赛道，两辆独立建模的赛车。按 **V** 在 Ferrari FXX K 和 McLaren P1 之间切换。晴天上山，雨后过桥，或在薄暮里追赶自己的最快圈。单机、中文界面，解压即可玩。

![P1 与 FXX K 车库](docs/p1-garage.jpg)

### v1.1 迈凯伦 P1

主菜单按 **V** 或点击左上角车型。P1 采用单独的车身与座舱模型，配有五种车漆和程序合成的 V8 声浪。直线大油门时自动减阻，高速刹车时尾翼翻起。按 **Shift** 释放电能。车辆数值与主动空气动力学为游戏内的简化调校。

两辆车各有自己的计时、最快圈和车漆设置。可以开 P1 挑战 FXX K 的参考圈。F6 仍使用原来的 FXX K 自动驾驶输入。

![P1 对战 FXX K 的 65.242 秒影子](docs/p1-duel.jpg)

<details><summary>更多游戏截图</summary>

![P1 座舱](docs/p1-cockpit.jpg)

![环湖公路实机画面](docs/lake.jpg)

</details>

## 从这里发车

从 Releases 下载 **Sazanami-Windows-x64.zip**，解压再运行 **Sazanami.exe**。请把同名的 PCK 文件留在程序旁边。需要支持 Vulkan 的显卡及驱动。首轮加载时会准备着色器。

| 主菜单 | 玩法 |
| --- | --- |
| **V** | 切换 FXX K / P1，按 X 换色。可用鼠标点击车型并拖动查看车身 |
| **F5** | 影子挑战。按住 W 发车，追赶 01:05.242 的青色影子。可以穿过它，左上角显示同一位置的用时差 |
| **F6** | 观看标准难度四车赛的自动驾驶。空格暂停，Tab 重跑，Esc 返回 |
| A / D、Enter | 在环湖竞速、个人计时和自由驾驶之间切换并开跑 |

W 加速，S 刹车，A / D 转向，Shift 释放电能，空格手刹，C 切换六个视角，L 切换光照，G 调画质，Tab 重跑。F1 显示操作。手柄映射尚未用实体控制器验证。

个人计时可以追赶自己的最快圈。F5 的目标始终固定。手动计时、固定影子与自动驾驶在 `%APPDATA%\SazanamiCommunity` 下分开保存。

## 这圈是怎么跑出来的

在同一套游戏物理下，离线求解器规划了行车线和速度。回放程序每秒输入 120 组油门、刹车、转向、手刹及电能指令。每一步还会对照独立模拟车辆，检查碰撞、擦栏和轨迹偏差。青色影子用 7,830 个位置样本重现这圈，包括起点。

| 标准四车赛，静止发车 | 结果 |
| --- | ---: |
| 赛道长度 / 含起跑区距离 | 3,933.024 m / 3,959.024 m |
| 首次取得领先 | 4.075 秒，约 97.6 米 |
| 完赛 | 7,829 ÷ 120 ≈ **65.242 秒** |
| 最高车速 | 308.15 km/h |
| 游戏判定的对手接触、撞栏、擦栏 | 0、0、0 |

这是一个已验证的可重复成绩。没有证明它是全局最优解。数值来自游戏里的简化车辆模型，不能代表实车性能。驾驶辅助在自动回放时关闭，手动驾驶可以用 T 开关。

## 从源码运行

用 **Godot 4.7.2** 导入 [Game/project.godot](Game/project.godot)。运行所需资源已包含在仓库中。也可以在项目根目录运行下列命令，使用与本项目相同的 Godot 版本和默认的双精度脚本浮点计算。

```powershell
godot --headless --path Game --import
godot --path Game
godot --headless --path Game --fixed-fps 30 --quit-after 4000 -- --replay --verify
```

最后一条应打印 `VERIFIED`，其中 `pass` 为 true 且 `input_frames` 为 7829。修改物理、赛道或物理频率后，需要重新计算输入。在根目录运行下列车库与影子回归测试，数据会写入独立的 TrackLab 目录。

~~~powershell
godot --headless --path Game --script ../tests/garage.gd --fixed-fps 24 --quit-after 4800 -- --road-test --p1
~~~

安装同版本导出模板后可构建 Windows 游戏。

```powershell
New-Item -Type Directory -Force build
godot --headless --path Game --export-release Windows ../build/Sazanami.exe
Copy-Item Distribution/*, LICENSE, NOTICE.md -Destination build
```

| 源码 | 内容 |
| --- | --- |
| [Game](Game) | 驾驶动力学、对手、镜头、天气、赛道与界面 |
| [Game/Pilot](Game/Pilot) | 回放、固定影子、输入和轨迹数据 |
| [Pilot/Solver](Pilot/Solver) | 可选的离线规划、仿真与校验工具 |
| [Studio](Studio) | Blender 5.2 工程与建模、地形、路牌生成脚本 |
| [Audio/Source](Audio/Source) | 原创配乐和音效脚本、声浪源录音 |

原创程序采用 [MIT](LICENSE)。引擎录音及其衍生声浪采用 CC BY-SA 3.0，环境素材采用 CC0。详见 [许可范围与第三方说明](NOTICE.md)。非官方爱好者项目，与汽车厂商无隶属或合作关系。

---

**English** · A single-player, Chinese-language Godot racing game with a 3.93 km lake circuit, three race modes and a 120 Hz verified ghost. Download the [Windows build](https://github.com/fsy1sfas/Sazanami/releases/latest), extract it and launch Sazanami.exe. Press **V** to switch between the FXX K and P1. Press **F5** to race the ghost or **F6** to watch the input replay.

