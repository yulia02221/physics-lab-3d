# 真实感与材质

目标是"一眼像真实器材"，但不加后处理和外部贴图（贴图全部用 Canvas 程序化生成）。下面是平抛实验里验证过的做法。

## 光照与渲染器

- 环境光：用 `RoomEnvironment` 经 `PMREMGenerator` 生成 `scene.environment`（`scene.environmentIntensity` 0.5–0.6）。金属、玻璃的反射全靠它，不要再加 `AmbientLight`（会把画面洗平）。
- 主光：一盏 `DirectionalLight`（强度约 2.5），开 `castShadow`，阴影相机紧贴器材包围盒（`left/right/top/bottom` 约 ±2.5，`near` 0.1、`far` 12），`bias = -0.0004`、`normalBias = 0.02`。阴影类型 `PCFSoftShadowMap`。
- 色调映射：`ACESFilmicToneMapping`，`toneMappingExposure` 1.0 左右。背景色不走色调映射，选与页面协调的浅灰蓝。
- 阴影贴图按画质档位：high 4096、medium 2048、low 1024。只给"大件"开 `castShadow`（台面、支架、坐标板、球）；频闪残影、标签、轨迹线一律不开。

## 材质配方（MeshPhysicalMaterial / MeshStandardMaterial）

| 器材 | 关键参数 |
|---|---|
| 钢球（镀铬） | `metalness 1, roughness 0.08–0.15, color #dfe3e8` |
| 玻璃球 | `transmission 1, thickness ≈ 直径, ior 1.5, roughness 0.02, attenuationColor 淡青` |
| 橡胶球 | `metalness 0, roughness 0.85, color #c2410c` |
| 木球 | 程序化木纹贴图，`roughness 0.6, clearcoat 0.2` |
| 烤漆金属（铁架台） | `metalness 0.6, roughness 0.35, color 深灰` |
| 塑料 / 橡胶垫 | `metalness 0, roughness 0.4–0.6` |
| 纸（落点记录纸） | `roughness 0.9, color #fdfdf8`，略带网格 |
| 实木台面 | 木纹贴图 + `roughness 0.5, clearcoat 0.3`；边缘用 `RoundedBoxGeometry` 倒圆角 |
| 水泥地面 / 墙面 | `roughness 0.9–0.95` + 轻微噪点贴图，颜色偏冷灰 |
| 刻度板 / 标尺 | 白底 Canvas 网格贴图，`anisotropy = maxAnisotropy`，`roughness 0.6` |

金属和玻璃的观感来自环境反射，所以器材旁边要有"东西"可反射（墙面、地面、灯具），不要把场景清成一片空白。

## 程序化贴图

- 统一封装 `canvasTex(w, h, draw)`：建 canvas → 画 → `new THREE.CanvasTexture`，`colorSpace = SRGBColorSpace`，`anisotropy` 设为渲染器的最大值。
- 网格板需要 1 cm 细网格时，用 4096 宽的贴图（2 m 板宽 → 1 cm ≈ 20 px），线宽 1–2 px，整数像素对齐，文字刻度用 `fillText` 画在边缘。
- 木纹：底色渐变 + 多条半透明细长随机曲线 + 少量噪点，一次生成 1024–2048 宽即可，可复用于多个面。

## 性能

- `transmission` 会多渲染一遍场景，独显/核显上帧率明显下降（实测玻璃球约 20 fps，其他材质 60+）。只在"玻璃"这类材质上用，并让自适应降档兜底。
- 像素比上限 2；软件渲染器（读 `WEBGL_debug_renderer_info` 含 SwiftShader/llvmpipe）直接用 low 档。
- 自适应降档用"连续两个窗口的帧时间中位数 > 1/24 s"，不要用单帧或平均值（截图、偶发卡顿会误判）。

## 真实感检查（截图后逐条看）

1. 金属件上有环境反射，不是纯色块。
2. 物体落点处有接触阴影，没有"悬浮感"。
3. 刻度/网格清晰可读，斜视不糊。
4. 不同材质一眼能分清（钢、玻璃、木、橡胶）。
5. 画面不过曝、不过暗；白色坐标板上的黑字看得清。
