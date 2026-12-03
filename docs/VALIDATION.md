# 当前验证状态

0.3.1基础330项加品牌11项、适配器40项是已有覆盖。当前已知回归门禁10项全部通过（required=10, passed=10, failed=0, releaseGate=known-regressions-pass-only），CI最后一步直接运行此门禁，无continue-on-error。

2026-12-02 本地复跑：`node scripts/test.mjs` 退出码0（19套应用测试与40项浏览器适配器）；`node tests/engine/run.cjs` 退出码0（52项、49通过、3跳过、0失败）；`node tests/known-regressions/tools/known_gate.cjs` 10/10、退出码0。分层52项/49通过/3跳过含历史host-v020，不能代替0.3.1完整验收。常用3500/CJK全量、真实浏览器/IME/视觉尚未完成。10000lookup基准只测映射索引，不能当全库绘制验证。详见KNOWN-ISSUES.md。

2026-12-02 矢量化组字增补：`⿰亻报`、`⿰木尔` 已在受控宿主与适配器中验证输出 `<path>`、无 `<text>`；`⿰亻报` 300×300 墨迹 22,347 px，对照 zi.tools 参考 22,085 px，包围盒 18–280/19–279 vs 17–282/19–282。像素 IoU 0.617，差异来自字体设计不同，不能当作字形等同。调查与证据见 [ZITOOLS-RENDERING-NOTES.md](ZITOOLS-RENDERING-NOTES.md)。
