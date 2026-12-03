# 缀形

《缀形成象——品六书之精髓，析汉字之形趣》

## 当前是已修复三项已知回归的未发布候选

0.3.1-branding 是未发布候选，起步于品牌命名更新；不是正式 release。三项已知回归已修复并通过当前门禁：`app/recursive-ids.rows.json` 追加 `佨 → ⿰亻包`、`抱 → ⿰扌包`、`贝 → ⿱冂人`、`貝 → ⿱目八` 四条来源记录，`app/index.html` 的嵌入式索引同步到 11,337 行（`⿱⺊⿱冂人` 现归一为 `贞`）。未映射的 `⿰/⿱/⿲/⿳` 结构已改为部件轮廓矢量化组字（`⿰亻报`、`⿰木尔` 输出 `<path>`，缺件仍回退并标注）；真实浏览器视觉/性能仍未验收。当前 `known_gate` 为 10/10、退出码 0、`releaseGate=known-regressions-pass-only`。已上线的 0.3.0 仍含旧回归，不能据此回推 0.3.0 已修。

- ⿰亻包 应匹配佨：通过。
- ⿰扌包 应匹配抱：通过。
- 混排 ⿰亻报⿰亻包⿰扌包抱 应合为 ⿰亻报佨抱抱：通过；字面“报”未被猜改。

详见 [已知问题](docs/KNOWN-ISSUES.md) 与 [本次修复记录](docs/FIX-0.3.1-KNOWN-REGRESSIONS.md)。常用3500字/CJK全量、跨浏览器、IME及视觉验收仍未完成。

## 启动

直接打开 app/index.html，无需构建或联网。IDS是权威源文本；Unicode呈现不自动改源文，明确拆合命令才创建可撤销事务。所有功能纯键盘可达是产品原则，动效不得成为基本功能前提。

## 测试

    node scripts/test.mjs
    node tests/engine/run.cjs
    node tests/known-regressions/tools/known_gate.cjs

前两项是基础/历史兼容测试。第三项是当前应用回归门禁；修复后应退出码 0 并报告 `known-regressions-pass-only`，仍不得删除失败样例、降低期望或设置 continue-on-error 来“修绿”。CI已加入该门禁。

2026-12-02 本地复跑：`node scripts/test.mjs` 退出码 0（19 套应用测试与 40 项浏览器适配器）；`node tests/engine/run.cjs` 退出码 0（52 项，49 通过、3 跳过、0 失败）；`node tests/known-regressions/tools/known_gate.cjs` 10/10、退出码 0。真实浏览器、中文 IME、视觉与 3500/CJK 全量仍未验收。

## 建仓接续

建议仓库名 zhuixing，仅供参考，名称由你决定。包内Git bundle保留0.1.6、0.2.0、0.2.1、0.3.0及独立feature/0.3.1-branding历史。没有GitHub远端，也未代建仓库或推送。

- app/：离线应用、数据、许可、当前测试。
- docs/：[文档索引](docs/README.md)、版本来源和已知问题。
- tests/：分层回归与当前失败门禁。
- private-reference/、release/：本地忽略目录，不属于Git源码。

软件LICENSE仍待决定，不宣称MIT开源软件。第三方MIT数据、OFL字体及Unicode数据许可分别保留，见 [许可待决](LICENSE-DECISION.md)。不包含用户截图、私有技能或其他项目。
