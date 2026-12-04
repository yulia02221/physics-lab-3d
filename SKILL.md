---
name: physics-lab-3d
description: 用 three.js + WebGL2 搭建 3D 可交互、可演示、可调参数的物理实验页面（单文件 HTML），器材材质尽量逼真，带公式讲解、频闪数据与 CSV 导出，便于学生理解。用于用户要求制作、新增或修改 3D 物理实验、虚拟仿真实验、教学演示页面（如平抛运动、自由落体、斜面、单摆、碰撞、电磁学等），或要求沿用已有实验页面的风格与模板时。
---

# 3D 物理实验

交付物是**单文件 HTML**：左栏调参数、中间 3D 舞台、右栏公式与数据、底部播放控制。页面外壳（布局、画质档位、播放控制、公式/数据面板、状态镜像）已经在模板和范例里做好，新实验只需要替换"物理模型 + 场景器材 + 公式内容"。

## 资源

| 文件 | 用途 |
|---|---|
| `assets/experiment-template.html` | 最小可运行骨架（匀速直线运动示例）。用 `scripts/new_experiment.py` 生成新页面 |
| `assets/reference-projectile.html` | 完整范例：探索平抛运动的特点（4 种模式、矢量分解、频闪数据表、公式实时代入）。需要多模式对比、频闪残影、标签时照它改 |
| `references/teaching-design.md` | 模式/参数/可视化/公式卡片/数据表的设计约定。**动手前先读** |
| `references/realism.md` | 光照、材质配方、程序化贴图、性能。搭场景时读 |
| `references/threejs-notes.md` | r170/WebGL2 的引入方式与已踩过的坑。写代码前读 |
| `references/verification.md` | 浏览器实测方法与检查清单。**交付前必读并执行** |
| `scripts/new_experiment.py` | 从模板生成新实验页面 |
| `scripts/check_experiment.py` | 发布前静态检查（结构、依赖、常见 bug） |

## 步骤

### 1. 写实验规格

先用一小段文字定下：实验要让学生看到什么结论；有几个模式（单一演示 + 控制变量的对比模式）；可调参数及范围（受器材尺寸限制的要做限幅和提示）；涉及的公式；数据表列。核心目标不明确时先问用户，其余细节按 `references/teaching-design.md` 自行决定。

### 2. 起页面

```powershell
python <skill目录>/scripts/new_experiment.py "实验标题" --out <项目目录>
```

生成后通读模板，保留外壳，按 `references/teaching-design.md` 和 `references/realism.md` 替换物理模型、场景和公式面板。若实验需要范例里的能力（多模式、频闪、矢量分解、标签），把 `assets/reference-projectile.html` 复制到项目目录再改，不要从空文件重写。

### 3. 实现时守住的几条

- 物理用解析解逐帧计算；数值积分只用于观感部分。单位统一用米和秒。
- 参数、读数、公式代入、数据表全部来自同一个状态对象，不要各算各的。
- 相机预设要保证器材完整入镜；读数条贴舞台底部，不遮挡器材。
- 状态每帧镜像到 `document.documentElement.dataset.lab`，错误收集到 `data-errs`。
- 细节和坑见 `references/threejs-notes.md`。

### 4. 检查

先静态检查（必须 0 FAIL）：

```powershell
python <skill目录>/scripts/check_experiment.py <实验页面.html>
```

再按 `references/verification.md` 在浏览器里实测：功能、数值手算对照、四种视角、窄屏、帧率。静态检查通过不等于页面可用。

### 5. 发布与交付

页面确认无误后，完整读取 `html` 技能，按其中的发布流程发布成在线链接并交付；不要在回复里粘贴本地路径。

## 已有实验

- 探索平抛运动的特点（`assets/reference-projectile.html`）：水平匀速 + 竖直自由落体；公式含 x = v₀t、y = ½gt²、T = √(2h/g)、X = v₀T、v = √(v₀² + (gt)²)、tan θ = gt/v₀、速度反向延长线过抛出点。
