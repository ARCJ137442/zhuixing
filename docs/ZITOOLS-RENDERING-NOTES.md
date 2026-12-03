# zi.tools（字统网）IDS 组字渲染调查

调查日期：2026-12-02。只读联网研究与本地离线复算；没有登录、注册、发布或上传仓库数据。
仓库实现见 `app/optical-engine-source/optical.cjs` 与 `app/scripts/build_optical_assets.py`。

## 结论先行

1. **实际服务是 `http://zu.zi.tools/<IDS>.png`。** `⿰亻报.png`、`⿰木龘.png` 均返回 200（300×300 PNG）；与用户提供的两张参考图逐像素 **IoU = 1.0000**。此前用 https 请求时 schannel 证书校验失败（0x80096004），被误判为 404；该错误已更正。
2. 字统网的动态组字流程是：网页把 IDS 交给 `/api/ids/lookupidsasync/{IDS}`，未编码结构返回 `zuids`；再请求 `/api/ids/zu/{zuids}`，得到 `{kage, svg}`。`kage` 是 **KAGE 笔划数据**，`svg` 是 KAGE 引擎把笔划渲染成轮廓后的路径。
3. **已验证**：把接口返回的 `kage` 原样喂给开源 `@kurgm/kage-engine` 0.4.0（mincho、默认字号 100），得到的 26 个多边形路径与接口 `svg` 的 26 条路径逐坐标完全一致（最大坐标差 0）。因此 zi.tools 的组字输出确实是 KAGE 引擎渲染。
4. 字统网自己的組字帮助原文写明：动态组字引擎通过 KAGE 引擎组字，部件来自 GlyphWiki；若 IDS 在 GlyphWiki 有匹配字形则直接返回该字形。
5. 组字不是把字体轮廓整体缩放后贴在一起：KAGE 以“骨架 + 笔宽”描述笔划，组字把部件笔划变换到槽位后由 KAGE **重新绘制**笔宽，所以横向压缩不会像字体轮廓那样把竖笔压细。这是观感自然的关键。
6. 精确的槽位分配表在服务端，未公开。以下布局比例是从公开接口样本反推，不是官方文档。

## 1. 服务与接口证据

### 1.1 页面与帮助文本

- 站点：<https://zi.tools/>；IDS 页面：<https://zi.tools/zi/⿰亻报>（URL 编码后）。
- 主脚本：<https://zi.tools/js/app.f01c540e.js>（本次读取的构建）。
- 组字帮助文本（脚本内）：*“本動態組字引擎通過分析用戶所輸入IDS表達式組合字形，通過KAGE引擎組出字形。根據KAGE引擎的協議，您可自由使用所組字形。組字使用的各部件來自Glyphwiki平台…如果您輸入的IDS表達式在Glyphwiki平台上有匹配字形，將直接返回該字形。”*
- 页面直接打开 `⿰亻报` 时提示“未被本站收錄”，说明该 IDS 不在其已收字表中；但組字接口仍可即时组字。

### 1.2 接口

| 请求 | 结果 |
| --- | --- |
| `GET https://zi.tools/api/ids/lookupidsasync/%E2%BF%B0%E4%BA%BB%E6%8A%A5?replace_token` | JSON。`⿰亻报.lv1` 的 `match_u_list`/`external_match_list` 为空，`svg` 为 `"loading"`，`zuids` 为 `"⿰亻报"`；同响应带 66 个部件/相似结构的 `font` 路径表（另含 `_page_count`）。 |
| `GET https://zi.tools/api/ids/zu/%E2%BF%B0%E4%BA%BB%E6%8A%A5` | JSON `{kage, svg}`。`kage` 有 11 条 KAGE 笔划；`svg` 有 26 条 `M/L` 路径，坐标范围 0–200。 |
| `GET https://zi.tools/api/ids/lookupidsasync/⿰日月` | 直接解析为 `明`（`match_u_list`），不发生动态组字。 |
| `GET https://zi.tools/api/ids/lookupidsasync/⿰木尔` | 直接解析为 `𪱾`（U+2AC7E，CJK 扩展 C），不发生动态组字。 |
| `GET http://zu.zi.tools/⿰亻报.png` | HTTP 200，`image/png`，11,250 字节，300×300；与用户参考图逐像素 IoU 1.0000。 |
| `GET http://zu.zi.tools/⿰木龘.png` | HTTP 200，`image/png`，14,356 字节，300×300；与用户附图逐像素 IoU 1.0000。 |
| `GET https://zu.zi.tools/...` | schannel 证书校验失败（0x80096004）；不能据此判断服务不存在。 |
| `GET https://zi.tools/api/ids/zu/⿰木龘` | `{kage, svg}`；kage **61 条**笔划，无 `99:` 部件引用；`龘` 单独为 **57 条**。 |

接口返回的 `font` 表是“字符/IDS → 若干 SVG 路径”的缓存，路径坐标同样是 0–200；例如 `⿰月报`、`⿰犭报` 等相似结构都在表内。它用于页面局部替换显示，不是组字 API 的输入。

### 1.3 KAGE 复算

开源实现：<https://github.com/kurgm/kage-engine>，npm `@kurgm/kage-engine`。本次使用的 `kage.js v0.4.0` 文件头写明 **GPL-3.0**。仅本地只读复算，没有把 GPL 代码或 GlyphWiki 数据复制进缀形仓库。

复算方法：`new Kage(100)` → `makeGlyph3(kage)` → 每个 `Polygons` 的 `array` 展开为 26 个多边形 → 与接口 `svg` 的 26 条路径逐点比较。结果：26/26 完全一致，最大坐标差 0。由此可确认接口 `svg` 是 KAGE mincho 渲染结果，而不是另一套轮廓拼合。

KAGE 数据格式（引擎源码与 <https://glyphwiki.org/wiki/GlyphWiki:KAGEデータ仕様>）：

- 每条笔划 11 列：`type:a1:a2:x1:y1:x2:y2:x3:y3:x4:y4`，`$` 分隔；
- `type=1/2/3` 为直线/曲线/圆点类笔划；
- `type=99` 为部件引用：`99:sx:sy:x1:y1:x2:y2:部件名:sx2:sy2`，把部件笔划按放置框和分段 stretch 映射到当前字形；
- 引擎先展开部件，再按 mincho/gothic 参数把骨架绘成带笔宽的轮廓。

接口返回的 `kage` 已经被服务端展开（没有 `99` 引用），说明“IDS → 部件放置 → 展开笔划”发生在服务端；客户端只拿展开后的笔划。

### 1.4 参考图像素证据

参考图：`G:\ai_manage\output\zhuixing-0.3.1-preview\reference\zitools-bao-report.png`，300×300，白底黑字。

| 指标 | 用户参考图 | `http://zu.zi.tools/⿰亻报.png` |
| --- | --- | --- |
| 墨迹像素 | 22,087 | 22,087 |
| 墨迹包围盒 | x 17–282，y 19–282 | 同左 |
| 与参考 IoU | — | **1.0000** |
| 结论 | 参考图就是 zu.zi.tools 的原图 | — |

（此前把 API SVG 栅格化得到 IoU 0.949，差异来自栅格化/抗锯齿，不是源不同。）

### 1.5 `⿰木龘` 为什么能组，而我们目前不能

- `http://zu.zi.tools/⿰木龘.png` 返回 300×300 PNG；`/api/ids/zu/⿰木龘` 的 `kage` 有 **61 条笔划**，lookup 没有 Unicode 匹配，`zuids` 为 `⿰木龘`。
- 单独请求 `龘` 的 `zu` 也有 **57 条笔划**；说明 zi.tools 的数据源里有 `龘` 本身的字形数据，组字时把 `木` 与 `龘` 装入槽位并展开为笔划。
- `龘`、`龍` **不在**当前 0.4.0 分支的 11,338 行递归数据中，也不在现有 479 项轮廓资产中；所以缀形对 `⿰木龘` 只能回退文本。
- 结论：**差距在数据覆盖，不在槽位/笔宽算法**。zi.tools 的部件数据来自 GlyphWiki/KAGE（GlyphWiki 的 `u9f98.svg` 可公开取得；KAGE 引擎为 GPL-3.0，未复制进本仓库）。
- 要把 `⿰木龘` 之类任意未收录字做成矢量，需要扩大字形数据源（GlyphWiki/KAGE、完整 OFL 字体或更大子集），并评估许可与单文件体积；该策略待对端 GPT 排查。

## 2. 从公开样本反推的布局

以下坐标均为 KAGE 的 200×200 字面空间，数值来自接口返回的 `kage` 骨架包围盒（不含笔宽外扩）。

| IDS | 左/上部件包围盒 | 右/下部件包围盒 | 观察 |
| --- | --- | --- | --- |
| `⿰亻报` | x 11–71，y 12–189 | x 94–189，y 15–185 | 左窄右宽；两部件在 x 上几乎相接 |
| `⿰氵报` | x 11–62，y 19–184 | x 64–181，y 15–185 | 左更窄 |
| `⿰扌报` | x 14–70，y 15–181 | x 72–181，y 15–185 | 左约 28% |
| `⿰木报` | x 12–70，y 15–184 | x 74–181，y 15–185 | 左约 29% |
| `⿰呆木` | x 11–95，y 26–185 | x 105–184，y 14–185 | 左是复杂整字，约 42–52% |
| `⿰森木` | x 12–109，y 13–184 | x 107–184，y 14–185 | 左更宽，且允许轻微交叠 |
| `⿱木木` | y 13–98，x 20–180 | y 96–185，x 17–181 | 上下各约 42–44% 高，宽度基本不改 |
| `⿱呆呆` | y 18–92，x 18–182 | y 97–181，x 18–181 | 上略小于下 |
| `⿴囗呆` | 外框 x 22–177，y 25–177 | 内部 x 36–161，y 41–170 | 内部缩进约占 20% |
| `⿵冂呆` | 外框 x 30–170，y 25–184 | 内部 x 44–156，y 41–171 | 上三包 |
| `⿲木呆木` | 12–63 / 65–123 / 123–184 | 三列全高 | 约 1/3 分栏 |
| `⿳木呆木` | 13–72 / 69–129 / 130–185 | 三行全宽 | 约 1/3 分行 |

由此得到的可检验推断：

- 分栏轴上的部件会被**非等比压缩**（KAGE 坐标被压窄），另一轴基本保持满高/满宽；
- 槽位比例与部件自身宽度/复杂度有关，不是固定对半。简单部件作左旁时约 30–36%；复杂整字作左部时可到 50–56%；
- 部件之间通常只有 0–2 单位间隙，甚至允许轻微交叠；
- 外围约 7–12 单位（字面 3.5–6%）；
- 笔划不是轮廓整体缩放：KAGE 在变换后仍以设计笔宽重绘，因此窄化的部件不会“变细”。

### 未能验证的部分

- 服务端槽位分配的具体公式或查表数据：未公开，未找到可验证实现。上述比例是从样本反推。
- zi.tools 使用的 KAGE 引擎具体构建版本：接口输出与 `@kurgm/kage-engine` 0.4.0 逐点一致，但不能排除其他同输出实现。
- GlyphWiki 数据许可：`https://glyphwiki.org/wiki/GlyphWiki:License` 本次返回 Cloudflare 403，未能取得原文。**不把 GlyphWiki 数据用于缀形资产**；仅将其作为 zi.tools 的部件来源事实记录。
- zi.tools 对组字结果的缓存/生成策略：观察到先 `"loading"` 再 `/api/ids/zu/`，无法区分按需生成与缓存命中。

## 3. 开源实现对照

| 项目 | 许可 | 可借鉴 | 不适用 |
| --- | --- | --- | --- |
| `kurgm/kage-engine` | GPL-3.0 | KAGE 笔划格式、mincho 笔宽模型、部件 99 引用的分段 stretch | 不能把 GPL 代码或数据复制进本仓库；本次仅离线复算 |
| `g0v/idskage` | 见仓库 | IDS→KAGE 的“字框”思路；README 明确说明初版只是对半切 | 对半切达不到 zi.tools 观感；未直接采用 |
| `yi-bai/ids` | MIT | 字统网所用的 IDS 数据源；本项目既有映射数据也来自该系 | 只提供 IDS 文本，不提供组字渲染 |
| `mkpoli/ids-input` | MIT | 现代 IDS 语法/注记/变体解析；记录了 zi.tools 的操作符别名与 `INSIDE` 近似比例 | 其组字依赖未公开的 `@han-compose/composer`；不直接采用 |
| fontTools 组字脚本 | MIT/BSD 系 | 字形轮廓提取、组件变换 | 只做字体轮廓变换，不做笔宽重建 |

## 4. 缀形的实现映射

| zi.tools 观察 | 缀形实现 |
| --- | --- |
| IDS → 部件槽位 → KAGE 笔划 | IDS → 部件槽位 → 字体轮廓仿射装入 |
| 分栏轴非等比压缩 | 按槽位宽/高与部件墨迹包围盒计算 `sx/sy`；单轴扩展上限 1.25，压缩下限 0.08 |
| KAGE 重绘笔宽 | 沿压缩轴做方向性膨胀：复制路径并左右/上下平移，恢复竖笔/横笔厚度；默认 `compensation=0.4`，竖笔基准 7、横笔基准 3.2（100 字面单位） |
| 槽位比例随部件复杂度变化 | 左旁份额 `min(自然宽度比, 复杂?0.55:0.36)`；上下份额 `clamp(自然高度比×0.96, 0.42, 0.58)`；三栏/三行等分 |
| 边距约 6%，部件间隙 0–2 | `margin=7`、`gap=1`（100 单位） |
| 已编码 IDS 直接返回字形 | 仅保留六个已审阅精确映射；不把任意 IDS 猜成编码字 |
| 未编码结构矢量组字 | 未映射结构输出 `<path>`；缺轮廓时回退带标注的 `<text>`，不强行畸变 |

### 资产与许可

- 既有 179 个部件：Noto Serif CJK SC Regular，OFL-1.1，`fontSha256 5d9c31a0…`（与旧记录一致，逐字未改）。
- 新增 300 个部件：Source Han Serif CN Regular（OFL-1.1，SHA-256 `8c475e5c…`）为主；CN 缺失的 `𧾷`、`𠮟`、`𠂤`、`𠃍` 用 Source Han Serif SC Regular（OFL-1.1，SHA-256 `9207aaa7…`）补足。
- 逐字来源、墨迹包围盒与覆盖率见 `app/optical-engine-source/generated-assets-report.json`；字体边界见 `provenance.json` 的 `mixedFontsBoundary`。
- 新增部件按 `recursive-ids.rows.json` 中叶子出现频次选取；300 个新增覆盖当时 11,337 行子集 75.06% 的叶子出现次数（0.4.0 分支现为 11,338 行）。不是全 Unicode 覆盖率声明。
- **覆盖边界**：只有落入 479 项资产的字符才能矢量组字；`龘`、`龍` 等未收录字仍回退。zi.tools 能组 `⿰木龘` 是因为其 GlyphWiki/KAGE 数据覆盖该字（见 §1.5），不是槽位/笔宽算法差异。

### 量化对照（`⿰亻报`，300×300）

| 指标 | zi.tools 参考 | 缀形新输出 |
| --- | --- | --- |
| 墨迹像素 | 22,085 | 22,347 |
| 墨迹包围盒 | 17–282 / 19–282 | 18–280 / 19–279 |
| 与参考 IoU | 1.0 | 0.617 |
| 与参考召回率 | 1.0 | 0.768 |
| 输出类型 | SVG `<path>` | SVG `<path>` |

IoU 低于接口 SVG 的 0.949，原因是字体设计不同：参考来自 GlyphWiki/KAGE mincho，缀形新增部件来自 Source Han Serif。两者不是同一字形设计，不能以像素 IoU 作为唯一验收；本次以“部件完整、无轮廓压缩畸变、满高槽位、边距/间隙接近、纯 `<path>`”为验收口径。

## 5. 本地证据

- `G:\ai_manage\output\zhuixing-0.3.1-preview\evidence\zhuixing-bao-report.svg`
- `G:\ai_manage\output\zhuixing-0.3.1-preview\evidence\zhuixing-mu-er.svg`
- `G:\ai_manage\output\zhuixing-0.3.1-preview\evidence\compare-bao-report-zitools-vs-zhuixing.png`
- `G:\ai_manage\output\zhuixing-0.3.1-preview\evidence\zitools-http\`：`zu-bao-report-http.png`、`zu-mu-da-http.png`、`zu-mu-da.json`、`zu-da.json`、`lookup-mu-da.json`、`glyphwiki-u9f98.svg`
- `app/optical-engine-source/generated-assets-report.json`
- `app/optical-engine-source/provenance.json`

## 6. 下一步（2026-12-03 用户要求）

- **静态优先**：不为字形数据单独上后端；采用本地内置基线 + 按需分片 + 本地缓存（Cache Storage / IndexedDB / HTTP cache）。`file://` 与 `http(s)` 的 CORS、完整性与版本清单差异需评估。
- **最低覆盖目标**：常见 3500 字中的偏旁部首简单组合不落下；统计其部件集合、数量与体积，生成轮廓并验证 `⿰/⿱` 简单组合可矢量组字。
- 已投递对端 job：`ZHUIXING-GLYPH-COVERAGE-20261203`（`G:\ai_manage\output\relay\outbox`），包 SHA-256 `7bf983019922f2b3aafc42ba5353272a6a575d7e8a008a359b98c4ae981216f9`。
