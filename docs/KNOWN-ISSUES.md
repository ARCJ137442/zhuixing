# 建仓接续的已知问题

## 已修复：三项已知回归（2026-12-02 本地复核）

0.3.1 的三项已知回归已修复并通过当前门禁。修复方式为在 `app/recursive-ids.rows.json` 末尾追加四条来源记录（佨/抱/贝/貝），并同步 `app/index.html` 的内嵌索引；没有修改 `app/recursive-engine/engine.cjs`、解析器、断言或期望文件。

1. bao-person：`⿰亻包` 必须匹配 `佨`。当前通过。
2. bao-hand：`⿰扌包` 必须匹配 `抱`。当前通过。
3. user-full-bao-string：`⿰亻报⿰亻包⿰扌包抱` 执行 `fold-all` 必须得到 `⿰亻报佨抱抱`。当前通过；字面 `报` 保留，未被猜改。

当前 `node tests/known-regressions/tools/known_gate.cjs` 返回 0：`required=10, passed=10, failed=0, releaseGate=known-regressions-pass-only`，`targetChanged=false`、`dependencyMismatches=[]`。`tests/known-regressions/regressions/expected-known.json` 及其 SHA 锁未改动；原始失败报告仍保留在 `tests/known-regressions/reports/original-strict-pre-fix-known-regressions.json`。复现口径与修复细节见 [FIX-0.3.1-KNOWN-REGRESSIONS.md](FIX-0.3.1-KNOWN-REGRESSIONS.md)。

## 2026-12-02 追加修复（实测反馈）

- **数据覆盖**：追加 `贝 = ⿱冂人`、`貝 = ⿱目八` 两条逐项审核定义，使 `⿱⺊⿱冂人` 递归归一为 `贞`、`⿱⺊⿱目八` 归一为 `貞`。来源为本机 `ids_lv2` 参考表，上游 commit 尚未核对，已在 `app/recursive-ids-provenance.json` 中标注。加入前对旧表 11,333 个不同 IDS 的 lookup 逐条比较，差异为 0。
- **未映射结构的矢量组字（2026-12-02 已实现，待真实浏览器验收）**：未映射但资产齐全的 `⿰/⿱/⿲/⿳` 结构改为部件轮廓装入槽位并输出 `<path>`，不再逐叶 `<text>`。以 `⿰亻报` 对照 zi.tools 参考图：墨迹 22,347 vs 22,085、包围盒 18–280/19–279 vs 17–282/19–282；因字体设计不同，像素 IoU 0.617，不以像素等同作为验收。缺轮廓、未支持布局、极端压缩仍回退带标注的字体/几何呈现，不猜映射、不强行畸变。
  - 资产：既有 179 项 Noto Serif CJK SC 逐字未改；新增 300 项 Source Han Serif CN/SC（均 OFL-1.1），覆盖 `recursive-ids.rows.json` 叶子出现次数的 75.06%，不是全字库声明。
  - **覆盖边界**：只有落入 479 项资产的字符才能矢量组字；`龘`、`龍` 等未收录字仍回退。zi.tools 能组 `⿰木龘` 是因为其 GlyphWiki/KAGE 数据覆盖该字（`zu.zi.tools` 的 http 服务可返回该图；此前 https 证书失败被误判 404，已更正），不是槽位/笔宽算法差异。扩大字形数据源（GlyphWiki/KAGE、完整 OFL 字体或更大子集）的策略待对端 GPT 排查。
  - 调查与算法证据见 [ZITOOLS-RENDERING-NOTES.md](ZITOOLS-RENDERING-NOTES.md)；生成脚本 `app/scripts/build_optical_assets.py`，逐字来源 `app/optical-engine-source/generated-assets-report.json`。
  - 仍缺：真实浏览器视觉/性能、包围/嵌套等更多操作符、完整 CJK 覆盖。

## 仍未验收

常用3500字与CJK完整覆盖、全量SVG/跨字体质量、真实浏览器/中文IME/原生选区/剪贴板/下载、辅助技术和跨设备行为。没有把未测、缺数据、缺字体、超时或缺参考算通过。

基础18套330项属于更早版本门禁，品牌另11项，只能证明各自覆盖的行为；本次门禁通过也不等于全库或真实浏览器验收完成。

软件许可仍待维护者选择。仓库当前仅供接续开发，不是正式发布包。
