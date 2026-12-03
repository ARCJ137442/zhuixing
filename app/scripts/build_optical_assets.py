'''构建有限部件轮廓资产（光学组字）。
- 🎯只从本机已安装的 OFL Source Han Serif 字体提取缺失部件；不联网、不下载。
- 📌既有 Noto Serif CJK SC 资产逐字保留；新增字逐字记录来源字体与 SHA-256。
- 📌生成 100×100 非零环绕墨迹掩码；供旧 equal-box 控制路径与新排版共用。
- 🤖【2026-12-02】Agent 实现，尚未经人类逐行审核。
'''
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'optical-engine-source' / 'assets.json'
PROVENANCE = ROOT / 'optical-engine-source' / 'provenance.json'
ROWS = ROOT / 'recursive-ids.rows.json'
REPORT = ROOT / 'optical-engine-source' / 'generated-assets-report.json'

PRIMARY_FONT = Path(r'C:\Users\56506\AppData\Local\Microsoft\Windows\Fonts\SourceHanSerifCN-Regular.otf')
'''📌本机已安装的 OFL 字体；构建前校验 SHA-256。'''
PRIMARY_SHA256 = '8c475e5cad6e836ddead05e73da7c184b0e11f13ddeef679348e784875426030'
SECONDARY_FONT = Path(r'H:\A137442\Develop\Typst\thesis\sysu-thesis-typst\fonts\SourceHan\SourceHanSerifSC-Regular.otf')
'''📌补足 CN 版缺字的同族 SC 字体；逐字记录实际来源。'''
SECONDARY_SHA256 = '9207aaa7dbfbb7e32e78ec45e4614ae19a43811f19601a7d64764d3e5bc5fccc'
PRIORITY = '报尔冂⺊儿贝貝页頁'
'''📌验收与用户点名的缺失部件优先；其余按递归IDS数据中的出现频次补足。'''
TARGET_NEW = 300
'''📌体积与覆盖的折中；覆盖率写入报告，不宣称全字库。'''
CURVE_STEPS = 16
'''📌与既有掩码说明一致：曲线细分为16段。'''
OPS = set('⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻⿼⿽⿾⿿㇯')


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fmt(value: float) -> str:
    text = f'{value:.2f}'.rstrip('0').rstrip('.')
    return '0' if text in ('-0', '') else text


class FlattenPen(BasePen):
    '''把字形轮廓展平为 0..100、y 向下的折线轮廓。'''

    def __init__(self, glyph_set, scale: float):
        super().__init__(glyph_set)
        self.scale = scale
        self.contours: list[list[tuple[float, float]]] = []
        self.current: list[tuple[float, float]] = []

    def _pt(self, point):
        x, y = point
        return (x * self.scale, 88 - y * self.scale)

    def _moveTo(self, point):
        if len(self.current) >= 3:
            self.contours.append(self.current)
        self.current = [self._pt(point)]

    def _lineTo(self, point):
        self.current.append(self._pt(point))

    def _curveToOne(self, p1, p2, p3):
        start = self.current[-1]
        p1, p2, p3 = self._pt(p1), self._pt(p2), self._pt(p3)
        for step in range(1, CURVE_STEPS + 1):
            t = step / CURVE_STEPS
            u = 1 - t
            self.current.append((
                u * u * u * start[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
                u * u * u * start[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
            ))

    def _qCurveToOne(self, p1, p2):
        start = self.current[-1]
        p1, p2 = self._pt(p1), self._pt(p2)
        for step in range(1, CURVE_STEPS + 1):
            t = step / CURVE_STEPS
            u = 1 - t
            self.current.append((
                u * u * start[0] + 2 * u * t * p1[0] + t * t * p2[0],
                u * u * start[1] + 2 * u * t * p1[1] + t * t * p2[1],
            ))

    def _closePath(self):
        if len(self.current) >= 3:
            self.contours.append(self.current)
        self.current = []

    def _endPath(self):
        self._closePath()

    def finish(self) -> list[list[tuple[float, float]]]:
        self._closePath()
        return self.contours


def mask_runs(contours) -> list[list[int]]:
    '''按 100×100 单元中心做非零环绕扫描，返回 [y,x0,x1]，x1 不含。'''
    runs: list[list[int]] = []
    for row in range(100):
        y = row + 0.5
        crossings: list[tuple[float, int]] = []
        for contour in contours:
            count = len(contour)
            for index in range(count):
                x0, y0 = contour[index]
                x1, y1 = contour[(index + 1) % count]
                if y0 <= y < y1:
                    direction = 1
                elif y1 <= y < y0:
                    direction = -1
                else:
                    continue
                crossings.append((x0 + (y - y0) * (x1 - x0) / (y1 - y0), direction))
        if not crossings:
            continue
        crossings.sort()
        winding = 0
        start = None
        for x, direction in crossings:
            before = winding
            winding += direction
            if before == 0 and winding != 0:
                start = x
            elif before != 0 and winding == 0 and start is not None:
                x0 = max(0, min(100, math.ceil(start - 0.5)))
                x1 = max(0, min(100, math.ceil(x - 0.5)))
                if x1 > x0:
                    runs.append([row, x0, x1])
                start = None
    return runs


def font_meta(font: TTFont, path: Path, sha: str) -> dict:
    names = font['name']
    return {
        'family': names.getDebugName(1),
        'subfamily': names.getDebugName(2),
        'version': names.getDebugName(5),
        'postscriptName': names.getDebugName(6),
        'source': 'https://github.com/adobe-fonts/source-han-serif',
        'license': 'SIL Open Font License 1.1',
        'fontSha256': sha,
        'fileName': path.name,
        'copyright': names.getDebugName(0),
    }


def main() -> None:
    existing = json.loads(ASSETS.read_text(encoding='utf-8'))
    provenance = json.loads(PROVENANCE.read_text(encoding='utf-8'))
    rows = json.loads(ROWS.read_text(encoding='utf-8'))
    assert sha256(PRIMARY_FONT) == PRIMARY_SHA256, '主字体 SHA-256 变化；请复核后更新常量'
    assert sha256(SECONDARY_FONT) == SECONDARY_SHA256, '补字字体 SHA-256 变化；请复核后更新常量'
    fonts = []
    primary = TTFont(PRIMARY_FONT)
    secondary = TTFont(SECONDARY_FONT)
    fonts.append((PRIMARY_FONT, PRIMARY_SHA256, primary))
    fonts.append((SECONDARY_FONT, SECONDARY_SHA256, secondary))
    font_meta_list = [font_meta(font, path, sha) for path, sha, font in fonts]
    font_objs = [font for _, _, font in fonts]
    cmaps = [font.getBestCmap() or {} for font in font_objs]
    glyph_sets = [font.getGlyphSet() for font in font_objs]
    upms = [font['head'].unitsPerEm for font in font_objs]

    counts: Counter[str] = Counter()
    for row in rows:
        for char in row.get('ids', ''):
            if char not in OPS:
                counts[char] += 1
    missing = [char for char, _ in counts.most_common() if char not in existing]
    candidates = list(dict.fromkeys(PRIORITY + ''.join(missing)))
    selected: list[str] = []
    source_of: dict[str, int] = {}
    for char in candidates:
        if len(selected) >= TARGET_NEW:
            break
        if char in existing:
            continue
        for index, cmap in enumerate(cmaps):
            if ord(char) in cmap:
                selected.append(char)
                source_of[char] = index
                break
    selected.sort(key=ord)

    added: dict[str, dict] = {}
    bboxes: dict[str, list[float]] = {}
    for char in selected:
        index = source_of[char]
        glyph_set, cmap, upm = glyph_sets[index], cmaps[index], upms[index]
        scale = 100 / upm
        glyph = glyph_set[cmap[ord(char)]]
        pen = SVGPathPen(glyph_set, ntos=fmt)
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 88)))
        paths = [pen.getCommands()]
        bounds_pen = BoundsPen(glyph_set)
        glyph.draw(bounds_pen)
        x0, y0, x1, y1 = bounds_pen.bounds
        bbox = [x0 * scale, 88 - y1 * scale, x1 * scale, 88 - y0 * scale]
        flatten = FlattenPen(glyph_set, scale)
        glyph.draw(flatten)
        runs = mask_runs(flatten.finish())
        assert paths and runs, f'空轮廓：{char}'
        added[char] = {'paths': paths, 'runs': runs}
        bboxes[char] = [round(value, 3) for value in bbox]

    assets = dict(existing)
    assets.update(added)
    assets_text = json.dumps(assets, ensure_ascii=False, separators=(',', ':'))
    ASSETS.write_text(assets_text, encoding='utf-8', newline='\n')
    assets_sha = hashlib.sha256(assets_text.encode('utf-8')).hexdigest()

    covered_occurrences = sum(weight for char, weight in counts.items() if char in assets)
    total_occurrences = sum(counts.values())
    report = {
        'schemaVersion': 1,
        'fonts': font_meta_list,
        'existingCount': len(existing),
        'addedCount': len(added),
        'totalCount': len(assets),
        'targetNew': TARGET_NEW,
        'selection': 'priority characters first, then missing leaves by descending frequency in recursive-ids.rows.json; unavailable glyphs skipped',
        'addedCharacters': selected,
        'characterSource': {char: font_meta_list[source_of[char]]['fileName'] for char in selected},
        'inkBboxes': bboxes,
        'coverage': {
            'distinctLeafCharacters': len(counts),
            'leafOccurrences': total_occurrences,
            'coveredOccurrences': covered_occurrences,
            'coveredRatio': round(covered_occurrences / total_occurrences, 4),
            'note': 'Coverage is over distinct leaf occurrences in the bundled 11,337-row IDS subset; it is not a whole-Unicode claim.',
        },
        'mask': '100x100 nonzero winding at cell centers; curves subdivided 16 times',
        'note': 'Existing Noto entries are byte-preserved; added entries come from Source Han Serif according to characterSource.',
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8', newline='\n')
    provenance = {
        **provenance,
        'fonts': font_meta_list,
        'mixedFonts': True,
        'mixedFontsBoundary': 'Existing entries remain Noto Serif CJK SC; added entries are Source Han Serif (CN primary, SC secondary for glyphs absent from CN). Both are OFL-1.1.',
        'count': len(assets),
        'assetsSha256': assets_sha,
        'generatedAssetsReport': 'generated-assets-report.json',
        'generationScript': 'scripts/build_optical_assets.py',
    }
    PROVENANCE.write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({
        'added': len(added),
        'total': len(assets),
        'assetsBytes': len(assets_text.encode('utf-8')),
        'assetsSha256': assets_sha,
        'coverage': report['coverage'],
        'fonts': [meta['postscriptName'] for meta in font_meta_list],
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()
