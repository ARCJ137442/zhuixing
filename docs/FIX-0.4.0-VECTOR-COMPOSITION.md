# 0.4.0 矢量组字移植记录（2026-12-04）

## 结论

基于 `origin/main`（0.4.0，`d645515`）新开 `fix/0.4.0-vector-composition`，移植两条增量：`贝 = ⿱冂人`、`貝 = ⿱目八` 数据，以及 `component-fit` 矢量化组字（479 项混合 OFL 轮廓资产）。0.4.0 已有的佨/抱修复、logo、UI/输入功能、3500/20,992 全量审计工具全部保留。门禁 10/10、`known-regressions-pass-only`；应用 19 套 + 40 项适配器通过；引擎 52 项（49 通过、3 跳过、0 失败）。

## 与 0.3.1 分支的关系

- 0.3.1 分支（`feature/0.3.1-branding`，`4b9b087`）保留为历史，不合并回 main。
- 0.4.0 已含 `佨/抱` 与 `衫`，因此本分支只新增 `贝/貝` 两行：11,336 → **11,338** 行，11,008 → **11,010** 字符。
- 0.3.1 分支的 `哔/哔` 类测试改动没有整文件覆盖；只按行移植了与矢量组字相关的期望，保留 0.4.0 的系统 reduced-motion 语义与新增输入功能测试。

## 变更

| 文件 | 变更 |
|---|---|
| `app/recursive-ids.rows.json` | 追加 `贝 → ⿱冂人`、`貝 → ⿱目八`；现 11,338 行 / 11,010 字符 |
| `app/index.html` | 内嵌递归索引同步两行；`optical-engine` 块替换为 0.3.1 矢量组字 bundle（1,364,016 字节） |
| `app/optical-engine-source/optical.cjs` | `component-fit` 槽位布局 + 方向性笔画膨胀；VERSION `0.3.1` |
| `app/optical-engine-source/assets.json` | 179 Noto + 300 Source Han = **479** 项（1,333,601 字节） |
| `app/optical-engine-source/provenance.json` | 记录 Source Han CN/SC 字体、SHA 与混用边界 |
| `app/optical-engine-source/generated-assets-report.json`、`app/scripts/build_optical_assets.py`、`FONT-LICENSE-SourceHanSerif.txt` | 逐字来源、生成脚本与 OFL 许可 |
| `app/optical-browser.js`、`browser/optical-browser.js`、`bundle-provenance.json` | 由 0.4.0 树重新构建的浏览器 bundle |
| `app/input-flow-host-tests.cjs`、`app/render-integration-tests.cjs`、`browser/browser-tests.cjs`、`build-browser.cjs` | 矢量组字相关期望；保留 0.4.0 其余测试 |
| `app/unicode-edit-tests.cjs` | 行数断言 11,336 → 11,338 |
| `tests/engine/target-lock.json` | 按理由重录；旧锁归档到 `reports/target-lock-*.json` |
| `tests/known-regressions/current-target.json` | 只替换数据表 SHA-256 |
| `docs/ZITOOLS-RENDERING-NOTES.md` | 从 0.3.1 分支移植，行数改为 0.4.0 语境 |
| `docs/source-0.4.0-vector-manifest.json` | 本分支变化文件的 SHA-256 清单 |

## 字节与换行

Windows `core.autocrlf=true` 检出会把被 SHA 锁引用的文件变成 CRLF。本次将 `expected-known.json`、`tests/engine` 目标/语料、`engine.cjs`、两份 coverage fixture 规范化为 LF；只删 CR，不改文本。`current-target.json` 保持 248 字节 CRLF 表示（门禁只读 JSON）。

## 验证

| 命令 | 结果 |
|---|---|
| `node tests/known-regressions/tools/known_gate.cjs` | exit 0；`required=10, passed=10, failed=0`；`targetChanged=false`；`dependencyMismatches=[]` |
| `node scripts/test.mjs` | exit 0；19 套应用测试 + 40 项浏览器适配器 |
| `node tests/engine/run.cjs` | exit 0；52 项，49 通过、3 跳过、0 失败 |
| `node tests/full-coverage-tools/tools/audit-current.cjs` | exit 2（预期，覆盖不完整）；核心 20,992：唯一 2,067、歧义 60、缺失 18,865；TGH 3,500：唯一 413、歧义 17、缺失 3,070；`dataCoverageComplete=false`；`noDegradation=true` |

内嵌引擎探针：`⿰亻报`、`⿰木尔` 各 6 条 `<path>`、0 条 `<text>`；`⿰木龘` 仍为字体回退（`龘` 无轮廓资产）。

## 未完成

- `⿰木龘` 等未收录字的矢量组字：需扩大字形数据源（GlyphWiki/KAGE 许可核查 + 静态分片/缓存方案），已投递对端 job `ZHUIXING-GLYPH-COVERAGE-20261203`。
- 常见 3500 字部件基线：尚未生成，待对端结论。
- 真实浏览器视觉/性能/IME、包围/叠加操作符、完整 CJK 覆盖。
- 应用单文件由 1,412,210 字节增至约 2,336,787 字节（479 项内嵌资产）。
