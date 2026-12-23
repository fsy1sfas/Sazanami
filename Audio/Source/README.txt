P1 另使用 python p1_v8.py，从程序合成 8 条 V8 引擎循环和泄压阀音效，直接输出到 Game/Audio。
Python 3.12，numpy、scipy、soundfile，FFmpeg 需支持 libvorbis。依次运行 python sound.py、python fx.py、python music.py、python preview.py、python check.py。生成音效、配乐、模拟试驾 drive.wav、配乐循环接口 seam.wav。源录音 312.ogg 和引擎改作许可见上级 CREDITS.txt，预听中引擎同样遵循该许可。
配乐 128 BPM，48 小节，循环 90 秒。环绕延迟和混响尾音折回开场。分段为前奏、两次展开、间奏及再现，最后一小节抽去节拍。
Godot 将 score、wind、road、skid 和八个 v12 层设为循环，其他单次播放。八轨按基准转速设 pitch，采用等功率交叉淡化，参数见 preview.py。预听为模拟油门与车速，实际由游戏引擎控制。
