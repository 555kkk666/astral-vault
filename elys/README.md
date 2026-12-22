# 白露 · 艾莉丝 05 ｜ 回眸

## 播放与对比

浏览器直接打开 Elys-05.html。文件内置模型、约束参数、动作锚点、求解器及渲染代码。左键旋转，滚轮缩放，右键平移。初始定格在第 92 帧，首次播放从头开始。支持逐帧拖动、四分之一速度和多机位。适合开启硬件加速的桌面浏览器。

右下角菜单提供四种状态。「物理关」仅保留基础动作和蒙皮。「无风」有惯性和重力。「微风」与 Blender 和 GLB 的默认烘焙一致。「阵风」加大风力。切换时浏览器按所选参数对原动作重新求解，随后复用该段 180 帧的结果。建议在第 55–92 帧从正面观察前发与袖子，再切到背面观察长发。

Elys-05.mp4 是 60 帧/秒的无声主片。Showcase.mp4 是 14 秒的固定姿势转台影片，前 8 秒展示全身，之后是脸部和服装近景。Views.jpg 是多角度预览。查看器的「影棚」可切换背景，「转台」可自动环绕，拖动或切换视角可停止。shade.py 通过静态多尺度体素采样把局部遮挡色调写入顶点。V5 也修改了头发、手、首饰、抽绳、鞋带、龙翼和尾巴。

## 模拟与工程

Blender 4.3.2 工程为 1–180 帧，每秒 60 帧。空格回放。姿态骨骼和物理控制骨骼都在 Elys • Greeting 上。默认隐藏物理骨骼集合以方便观察身体骨架。需要编辑模拟时请在骨架数据中显示名称带 simulation 的集合，并开启视图叠加。微风已烘焙为子骨骼局部位移，修改身体动作后需相应重算。GLB 含相同的动画和顶点颜色。Blender 材质含织物凹凸和光泽。网页另有程序化针织纹、发丝光带、描边和背景，二者观感不同。

cages.py 负责 314 个控制点和 1270 条距离、剪切、抗弯约束。由 74 个头发控制点、84 个衣身控制点、144 个袖子控制点和 12 个抽绳控制点构成。dynamics.cjs 是 Node 和网页共用的 PBD 求解器，每秒 240 步，每步迭代 6 次。发根、肩部与袖口设定固定点。限制部分发束与抽绳的向内位移并限制最大偏移。没有逐三角形碰撞、全身自碰撞或真实逐根发丝模拟。尾巴、翅膀和耳坠沿用关键帧。插兜侧没有独立手指。

## 从源码生成

在空项目的 work/v5 下解压本包并在此目录执行。使用 Python 3、Blender 4.3.2、Node.js、Chrome。Blender 子进程需要能在 PATH 中找到 node。如果 blender 未加入 PATH，使用实际可执行文件的路径。生成文件写入项目 outputs/V5，重复运行会覆盖同名输出。

    python -m pip install numpy scipy pillow av
    npm ci
    python paint.py
    blender -b -t 6 --python-exit-code 1 -P rig.py
    node build.cjs video
    python movie.py
    node reel.cjs
    python reel.py
    node test.cjs
    node check.cjs

geometry.py 绘制参数化网格，paint.py 写出 pieces.npz。rig.py 先生成基础姿态，调用 cages.py 计算锚点并通过 Node 求解，再生成形态键和蒙皮，保存 .blend 与 .glb。要改变动作，请先改 rig.py 的 pose 段，再从 Blender 步骤运行。要修改弹性、阻尼与风载系数，可调整 cages.py 的各组参数。

此目录只提供生成脚本。请先按源码生成步骤构建。Original code is MIT licensed. Character artwork and generated assets are excluded.
