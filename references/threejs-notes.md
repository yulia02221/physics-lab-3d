# three.js r170 / WebGL2 注意点

以下均在 three@0.170.0 + 内置浏览器上实测过。

## 引入与启动

- 用 `<script type="importmap">` 把 `three` 指向 jsDelivr 的 `build/three.module.js`，`three/addons/` 指向同版本的 `examples/jsm/`。版本必须钉死，不写范围。
- 模块脚本用 `type="module"`。three 加载失败时调用 `window.__labFatal(msg)` 显示错误层；经典脚本里注册 `window.addEventListener('error', ...)` 收集到 `window.__errs`，并写入 `<html data-errs>` 方便自动化检查。
- 显式创建 WebGL2 上下文再交给渲染器：
  ```js
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
  const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true });
  ```
  拿不到 `webgl2` 时直接走致命错误提示。
- 加一个内联 data URI 的 favicon，避免请求 favicon.ico 报 404。

## 常见坑

1. **启动时布局在过渡**：面板有 CSS transition 时，首帧 ResizeObserver 读到的是过渡中间宽度，相机会被算歪。做法：启动时给根元素加 `.boot{transition:none}`，首帧渲染后用两次 `requestAnimationFrame` 再校正一次相机。
2. **`hidden` 被作者样式盖掉**：`#fatal{display:grid}` 会覆盖 `hidden` 属性的 `display:none`，空白错误层会一直盖住舞台。凡是给带 `hidden` 的元素写了 `display`，都要补 `#xxx[hidden]{display:none}`。
3. **重置后立刻又发射**：`resetSim()` 要把 `playing` 置 false。
4. **表格漏行**：阶段切换（落地、完成）时记得置 `tableDirty = true`，否则渲染循环会跳过更新。
5. **按钮状态判断用了不存在的类**：演示模式的按钮逻辑应基于实际状态（如左右栏都隐藏），不要依赖从不设置的 class。

## 画布与相机

- `renderer.setSize(w, h, false)`，CSS 让 canvas 撑满舞台；用 `ResizeObserver` 监听舞台。
- 竖直视场随宽高比换算，保持水平视场约 46°：`fov = 2·atan(tan(23°)/aspect)`，再夹到 28°–62°，避免窄高窗口下画面畸变。
- 相机预设用"位置 + 目标点"成对保存，切换视角时平滑过渡；跟随视角用固定偏移量。

## 线条与标签

- 粗线用 `Line2` + `LineMaterial`（`linewidth` 为像素）+ `LineGeometry`。部分显示可用 `geometry.instanceCount` 截断；更新点集时给 `instanceStart`/`instanceEnd` 置 `needsUpdate`。
- 标签用 Canvas 贴图的 `Sprite`：`depthTest:false`、设 `renderOrder`，文字变了才重画贴图。

## 画质与性能

- 像素比 `Math.min(devicePixelRatio, 2)`；支持 `?q=low|medium|high` 手动指定。
- r170 没有 `transmissionResolutionScale` 属性；玻璃球帧率低就靠降档（阴影贴图尺寸、像素比、关闭软阴影）解决。
- 阴影贴图尺寸和像素比在降档时改完要 `shadow.map.dispose(); shadow.map = null` 让它重建。

## 公式

- KaTeX：`<link>` 引 CSS，脚本里用动态 `import('https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.mjs')` 加载，`katex.renderToString(tex, { throwOnError: false })`。加载失败退回 `textContent = tex`。

## 声音

- Web Audio 合成音效（短促滴答、落地闷响），`AudioContext` 在第一次用户点击时创建；提供开关。

## 可测试性

- 每帧把关键状态（阶段、t、T、参数、相机、帧数、错误数、画质档位）写到 `document.documentElement.dataset.lab`。自动化测试只能读 DOM（见 verification.md），这是最省事的检查入口。
