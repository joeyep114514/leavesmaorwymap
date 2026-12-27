# LeavesMao & Neko 铁路查询系统

## 概述
单文件 HTML 网页应用，地图图片由根目录中的 SVG 自动同步嵌入，支持站点选择、路线导航、多语言（中文 / English / 日本語 / 한국어）、拖动及滚轮缩放。

顶部“反馈新线路”按钮会在新标签页打开 [GitHub Issues](https://github.com/joeyep114514/leavesmaorwymap/issues)。

## 文件
- `index.html` — 页面、内嵌 SVG 地图、样式与脚本，无外部依赖，浏览器直接打开即可
- `map.svg` — 当前地图的 SVG 源文件
- `sync-map.py` — 扫描根目录 SVG 并同步到 `index.html` 的脚本

## 更新地图

1. 把新的 SVG 放到项目根目录
2. 运行 `python3 sync-map.py`
3. 刷新页面

默认使用修改时间最新的 `.svg`。存在多个 SVG 时，可先运行 `python3 sync-map.py --list` 查看候选，再用 `python3 sync-map.py --file 文件名.svg` 指定。

脚本会校验 SVG、自动补齐 `id="canvas"`，并检查 SVG 站点 ID 是否与页面中的 `stations` 一致。嵌入时会移除 SVG 内嵌的 base64 字体以控制页面体积，显示时回退到系统字体。图片会自动更新，但站点名称和路线连接仍以 `index.html` 中的数据为准；如果 ID 不一致，脚本会给出警告，需要另外同步路线数据。

## 当前地图
共 16 个站点：

| 中文名 | 英文名 | SVG 站点 ID |
|--------|--------|-------------|
| 樱花林 | Sakura | `stn_BxtZ7ajABI` |
| 工业区 | Industrial Zone | `stn_A31c4u40hL` |
| 马铃薯 | NEW-POTATO | `stn_R1q-NXWNXM` |
| 旧站 | Old Sta | `stn_ZVrNKD7ZTV` |
| 猫叶Neko | LeavesMao & Neko | `stn_x20OoUAcAM` |
| 蘑二岛 | 2 Mushroom | `stn_-eNwdMIxfp` |
| 蘑一岛 | 1 Mushroom | `stn_NZY7X1I5Zx` |
| 秋季空岛 | Autumn Island | `stn_XnQLLxI6z0` |
| kkk | kkk | `stn_a5GnM0ET54` |
| 双群系村 | Two Biome Village | `stn_J9B4Azrpuu` |
| Unknown家 | Unknown‘s House | `stn_dJswN0Yr17` |
| 粉猫小窝 | Pinkcat’s House | `stn_yqp1LeV9Gh` |
| 马斯克/苦力怕/CRMIN家 | Musk/Crepper/CRMIN‘s home | `stn_YUs4NXxdsx` |
| 雨秋家 | YqiuqiuM home | `stn_uPxcLIwDM2` |
| 出生地 | X0Y107Z0 | `stn_DHPK0x3Njf` |
| 马铃薯第一个家 | NEW_POTATO FIRST HOME | `stn_gA5km_3_8F` |

### 路线连接
线路名称来自 RMP 工程文件：

| 线路 | 编号 | 英文名 | 颜色 | 状态 | 站点顺序 |
|------|------|--------|------|------|----------|
| 马铃薯线 | 1 | Potato Line | `#fcd600` | 运营 | 猫叶Neko — 旧站 — 马铃薯 — 樱花林 |
| 工业区线 | 2 | Industry Line | `#007b61` | 运营 | 樱花林 — 工业区 |
| 秋季空岛线 | 3 | Autumn Island Line | `#461d84` | 运营 | 旧站 — 蘑二岛 — 蘑一岛 — 秋季空岛 |
| MRT短线 | M | MRT | `#82bf25` | 运营 | 樱花林 — 雨秋家；樱花林 — 马斯克/苦力怕/CRMIN家 |
| 粉猫快铁 | E1R | Pinkcat Express Railway | `#5e5c64` | 运营 | 樱花林 — Unknown家 — 双群系村 — kkk — 粉猫小窝 |
| 观光线 | — | Sightseeing Line | `#E3002B` | 运营 | 出生地 — 马铃薯第一个家 |
| 在建 | — | Building | `#fcd600` | 在建 | 猫叶Neko — 樱花林（图中点状段） |

猫叶Neko—樱花林的点状路段在工程文件中为“在建”（planned），地图保留显示，但不参与寻路；其余运营线路按可通行路段计算。

观光线（红色）连接出生地—马铃薯第一个家。出生地与马斯克/苦力怕/CRMIN家之间设有虚拟换乘（灰色虚线），可换乘 MRT短线；虚拟换乘按步行区计费一次。

## 技术结构
- `stations` — 站点定义，与 SVG 站点 ID 一一对应
- `edges` — 双向线路连接关系
- `findRoute(start, end)` — 加权 Dijkstra 最短路径，保留换乘成本计算
- `showRoute(path)` — 显示路线、途经站点和线路
- SVG 初始 `viewBox` 自动读取，支持后续替换不同尺寸的地图

## Changelog

| 日期 | 内容 |
|------|------|
| 2026-12-27 | 地图更新为 `RMP_1798344223802.svg`：红色线路更名“观光线”，新增出生地—马斯克/苦力怕/CRMIN家虚拟换乘 |
| 2026-12-27 | 地图更新为 `RMP_1798341925961.svg`：新增出生地、马铃薯第一个家 2 个站点和红色线路（暂名），加入 3 张内嵌游戏截图，站点增至 16 个 |
| 2026-12-26 | 线路改为 RMP 工程文件中的正式名称与编号（马铃薯线、工业区线、秋季空岛线、MRT短线、粉猫快铁）；“在建”路段不计入可乘路线 |
| 2026-12-26 | 地图更新为 `RMP_1798275502231.svg`，站点增至 14 个，新增紫线、黄绿线、灰线并更新黄线与绿线连接；`sync-map.py` 自动移除内嵌 base64 字体，避免 `index.html` 膨胀 |
| 2026-12-10 | 新增 `map.svg` 与 `sync-map.py`：自动识别根目录中的 SVG（默认取最新文件），校验后嵌入 `index.html`，并提示站点 ID 不一致 |
| 2026-12-06 | 新增“反馈新线路”按钮及四语言文字，链接至 GitHub Issues |
| 2026-12-06 | 从原铁路查询项目创建独立版本；地图替换为 `RMP_1796518474707.svg`；站点、下拉列表、多语言站名和路线连接同步更新为新图的 6 个站点 |
