# LeavesMao & Neko 铁路查询系统

## 概述
单文件 HTML 网页应用，使用 `RMP_1796518474707.svg` 作为地图，支持站点选择、路线导航、多语言（中文 / English / 日本語 / 한국어）、拖动及滚轮缩放。

顶部“反馈新线路”按钮会在新标签页打开 [GitHub Issues](https://github.com/joeyep114514/leavesmaorwymap/issues)。

## 文件
- `index.html` — 页面、内嵌 SVG 地图、样式与脚本，无外部依赖，浏览器直接打开即可

## 当前地图
共 6 个站点：

| 中文名 | 英文名 | SVG 站点 ID |
|--------|--------|-------------|
| 樱花林 | Sakura | `stn_BxtZ7ajABI` |
| 工业区 | Industrial Zone | `stn_A31c4u40hL` |
| 马铃薯 | NEW-POTATO | `stn_R1q-NXWNXM` |
| 灯塔 | Lighthouse | `stn_TVHE8C1F3l` |
| 旧站 | Old Sta | `stn_ZVrNKD7ZTV` |
| 猫叶Neko | LeavesMao & Neko | `stn_x20OoUAcAM` |

### 路线连接
SVG 未提供正式线路名称，因此按颜色命名：

| 名称 | 颜色 | 站点顺序 |
|------|------|----------|
| 黄线 | `#fcd600` | 樱花林 — 马铃薯 — 灯塔 — 旧站 — 猫叶Neko |
| 绿线 | `#007b61` | 樱花林 — 工业区 |

图中的虚线路段目前也按可通行路段参与路线计算。

## 技术结构
- `stations` — 站点定义，与 SVG 站点 ID 一一对应
- `edges` — 双向线路连接关系
- `findRoute(start, end)` — 加权 Dijkstra 最短路径，保留换乘成本计算
- `showRoute(path)` — 显示路线、途经站点和线路
- SVG 初始 `viewBox` 自动读取，支持后续替换不同尺寸的地图

## Changelog

| 日期 | 内容 |
|------|------|
| 2026-12-06 | 新增“反馈新线路”按钮及四语言文字，链接至 GitHub Issues |
| 2026-12-06 | 从原铁路查询项目创建独立版本；地图替换为 `RMP_1796518474707.svg`；站点、下拉列表、多语言站名和路线连接同步更新为新图的 6 个站点 |
