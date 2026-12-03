# 0.3.1 已知回归与字体回退修复记录（2026-12-02）

## 结论

`⿰亻包 → 佨`、`⿰扌包 → 抱`、`⿰亻报⿰亻包⿰扌包抱` 执行 `fold-all → ⿰亻报佨抱抱` 三项已知回归已修复，追加的两条来源记录来自已验收回传包。随后按用户实测反馈补齐 `贝 = ⿱冂人`、`貝 = ⿱目八`，使 `⿱⺊⿱冂人 → 贞`、`⿱⺊⿱目八 → 貞`。当前门禁 10/10、退出码 0，`releaseGate=known-regressions-pass-only`，`targetChanged=false`，`dependencyMismatches=[]`。引擎、解析器、断言、`expected-known.json` 及其 SHA 锁均未修改。未映射结构的矢量化组字已于 2026-12-02 后续实现，见下文。

## 变更

| 文件 | 变更 | 字节 | SHA-256 |
|---|---|---|---:|---|
| `app/recursive-ids.rows.json` | 表尾追加 `佨 → ⿰亻包`、`抱 → ⿰扌包`、`贝 → ⿱冂人`、`貝 → ⿱目八` 四条来源记录 | 489522 | `79cd2a837cadae7f3f38ebb5e8e858a0c5cab70ef18d757c0991ac7856e4ce6d` |
| `app/index.html` | 内嵌索引同步追加同样四行；数据说明同步为 11,337 行 / 11,009 字符。当前值还包含后续 300 项轮廓资产与矢量化组字引擎 | 2288419 | `23589d06f3a697c6fb79e51dfe2d6a7da21917df4ba1d45ce0ea26779bcbbcc7` |
| `app/document.md` | 数据总数说明同步为 11,337 行 / 11,009 字符，并注明新增来源待上游核对 | 71395 | `f91381a3e08f77864bd62d54e7a306aae9e4886516c04d522bc768e37cd3131f` |
| `app/recursive-ids-provenance.json` | 记录 6 条逐项审核定义；贝/貝标注为本地 ids_lv2 参考表来源 | 1482 | `a54809d12c26f762943b162fe7ee2f57170dd67c6b2d8d930875b40b2c16cf8d` |
| `tests/known-regressions/current-target.json` | 只替换数据表 SHA-256；引擎哈希仍为原有锁定值 | 248 | `99264b0ec1d6e2d3e9eb61120416988df14832a7ed78356e0f9959836754da90` |

- 佨/抱 两条来自已验收回传包的 `CHANGED-FILES`；数据表只追加、不改旧行。
- 贝/貝 两条来自本机 `ids_lv2` 参考表（`贝\t⿱冂人`、`貝\t⿱目八`），上游 commit 尚未核对，已在 provenance 中显式标注。加入前对旧表 11,333 个不同 IDS 逐条比较 lookup 结果，差异为 0；新增两条只增加 贝/貝 及其展开式的匹配。
- `app/index.html` 的内嵌数组与数据表逐项相同（11,337 行）。若只修数据表，known-gate 会通过，但真实应用仍会复现旧 bug。
- 未改 `app/recursive-engine/engine.cjs`（SHA-256 `42c8dcfdbedfe086892887dced6e64792fb9b3a205cd50dfcfece9a55fc9370a`）。
- 未改 `tests/known-regressions/regressions/expected-known.json`（SHA-256 `c22684a232de889faa369a7cfa51d6d64d58536f10971ec21744ba4c463a9321`）及其锁。

## 后续完成：未映射结构的矢量组字（2026-12-02）

原 `FontFallback` 的逐叶 `<text>` 回退已在光学引擎新增 `component-fit` 布局：未映射但资产齐全的 `⿰/⿱/⿲/⿳` 结构把部件字体轮廓装入槽位，沿压缩轴做方向性笔画膨胀，输出纯 `<path>`。`⿰亻报`、`⿰木尔` 已由文本回退升级为矢量组字；缺件、未支持布局和极端压缩仍回退带标注的字体/几何呈现，不猜映射。zi.tools/KAGE 调查、量化对照与许可边界见 [ZITOOLS-RENDERING-NOTES.md](ZITOOLS-RENDERING-NOTES.md)。原先的横向压缩畸变由“轮廓装入 + 方向性膨胀”取代，不再使用横向压缩文字冒充轮廓。

## 字节与换行

仓库以 `core.autocrlf=true` 检出时，工作树中的文本文件为 CRLF，而既有 SHA 锁按 LF 字节登记。为使门禁与 `tests/engine` 指纹按原锁复跑，本次将 157 个被 Git 标记为 `i/lf w/crlf` 的已跟踪文本文件规范化为 LF；只删除 CR 字节，不改变文本内容。`git diff` 对这些文件为空，但默认 `git status` 可能因 autocrlf 的 stat 预期显示 `M`。`tests/known-regressions/current-target.json` 保持 248 字节 CRLF 表示；门禁只读取其 JSON 内容。

## 验证

环境：Windows，Node v22.23.4。

| 命令 | 结果 |
|---|---|
| `node tests/known-regressions/tools/known_gate.cjs` | 退出码 0；`{"required":10,"failed":0,"releaseGate":"known-regressions-pass-only"}`；报告 `targetChanged=false`、`dependencyMismatches=[]` |
| `node scripts/test.mjs` | 退出码 0；19 套应用测试与 40 项浏览器适配器通过（含后续新增的部件装入与部首叶测试） |
| `node tests/engine/run.cjs` | 退出码 0；52 项，49 通过、3 跳过、0 失败；报告 `status=completed` |
| `node app/recursive-engine/tests.cjs` | 退出码 0；13 项通过 |
| `node app/recursive-engine/independent-review-tests.cjs` | 退出码 0；8 项独立反例检查通过 |
| `node app/recursive-audit-tests.cjs` | 退出码 0；24/24 通过；统计 11,009 字符 / 11,335 直接结构 / 11,988 规范形 |

应用真实处理链（从 `app/index.html` 抽取 `core`、`unicode-matches`、`inline-model`、`selection-commands`，调用与「选区递归合字」相同的 `SelectionCommands.transaction` 与 `RecursiveIndex.transform`）：

| 输入（全选后合字） | 实际输出 |
|---|---|
| `⿰亻包` | `佨` |
| `⿰扌包` | `抱` |
| `⿰亻报⿰亻包⿰扌包抱` | `⿰亻报佨抱抱` |
| `⿰亻报` | 保持原文，不产生事务 |

内嵌索引 lookup：

| 输入 | 结果 |
|---|---|
| `⿱⺊⿱冂人` | `matched`，唯一候选 `贞` |
| `⿱⺊⿱目八` | `matched`，唯一候选 `貞` |
| `⿱冂人` | `matched`，唯一候选 `贝` |
| `⿱目八` | `matched`，唯一候选 `貝` |

## 未验收

- 未映射 IDS 的矢量化组字：已实现 `⿰亻报`/`⿰木尔` 等资产齐全结构；真实浏览器视觉与更大范围覆盖仍未验收。
- 真实浏览器中的键盘输入、原生选区、中文 IME、剪贴板与下载。
- 常用 3500 字与更广 CJK 覆盖；全量 SVG、跨字体质量与最终视觉验收。
- 辅助技术与跨设备行为。

## 回滚

恢复 `app/recursive-ids.rows.json` 与 `tests/known-regressions/current-target.json` 的原字节，并删除 `app/index.html` 内嵌数组末尾的四项，即可回到本轮回传包之前的修前状态。只回滚贝/貝两条时，仅删除这两行并重算 target 哈希。原始失败报告保留在 `tests/known-regressions/reports/original-strict-pre-fix-known-regressions.json`。

## 本地验收页

自包含预览页：`G:\ai_manage\output\zhuixing-0.3.1-preview\preview.html`。该页复用 `app/index.html` 的内嵌递归引擎、光学组字引擎与当前数据，打开即显示三个原回归、两个贞展开式与负例的自动结果（6/6），并展示 `⿰亻报`、`⿰木尔` 的矢量 `<path>` 组字与 `⿰木龘` 的缺轮廓回退，以及真实应用验收步骤。该文件在仓库外，验收后可删除；同目录的 `build-preview.cjs` 与 `preview-template.html` 仅用于重新生成。
