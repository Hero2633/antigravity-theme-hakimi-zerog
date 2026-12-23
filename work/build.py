"""星屿工坊 · Stellar Atelier 统一构建、校验、打包与安装入口。

用法：
    python work/build.py                      # 仅从源码编译全部壁纸与 Preview.html
    python work/build.py --verify             # 编译并校验全部 SVG 与双模式 WCAG AA 对比度
    python work/build.py --verify --package   # 额外打包发布产物至 dist/
    python work/build.py --verify --install   # 额外安装到 ~/.gemini/config/plugins/stellar-atelier
"""
import argparse
import base64
import json
import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
if str(WORK) not in sys.path:
    sys.path.insert(0, str(WORK))

import build_dark_prism
import make_hd_act_strip
import make_light_home
import upgrade_light_breathing

PLUGIN = ROOT / 'stellar-atelier'
ASSETS = PLUGIN / 'assets'
DIST = ROOT / 'dist'
PREVIEW_TEMPLATE = WORK / 'preview_template.html'
PREVIEW_OUT = ROOT / 'Preview.html'
LIMIT = 512 * 1024


def build_preview() -> None:
    """将最新双模式主题配置与编译后的 SVG 以 base64 注入离线预览页。"""
    presets = []
    for tf in sorted((PLUGIN / 'themes').glob('*.json')):
        cfg = json.loads(tf.read_text(encoding='utf-8'))
        for key in list(cfg['wallpapers'].keys()):
            src = PLUGIN / cfg['wallpapers'][key]['src']
            b64 = base64.b64encode(src.read_bytes()).decode('ascii')
            cfg['wallpapers'][key]['src'] = 'data:image/svg+xml;base64,' + b64
        presets.append(cfg)
    template = PREVIEW_TEMPLATE.read_text(encoding='utf-8')
    payload = json.dumps(presets, ensure_ascii=False, separators=(',', ':'))
    PREVIEW_OUT.write_text(template.replace('/*__PRESETS_JSON__*/', payload), encoding='utf-8')
    print(f'Generated {PREVIEW_OUT.name} ({PREVIEW_OUT.stat().st_size} B)')


def build_all() -> None:
    """按固定顺序从输入原图编译全部衍生资源与 Preview.html。"""
    print('=== [1/5] 生成 2x Retina 4 帧高清精灵表 ===')
    make_hd_act_strip.main()
    print('=== [2/5] 合成护眼云雾柔蓝浅色首页底图 ===')
    make_light_home.main()
    print('=== [3/5] 编译暗色丝绒午夜曜蓝壁纸 ===')
    build_dark_prism.main()
    print('=== [4/5] 编译浅色云雾柔蓝壁纸 ===')
    upgrade_light_breathing.upgrade_light_home()
    upgrade_light_breathing.upgrade_light_chat()
    print('=== [5/5] 生成离线交互预览页 Preview.html ===')
    build_preview()


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _hex_rgba(h: str) -> tuple[int, int, int, float]:
    h = h.lstrip('#')
    if len(h) == 6:
        return (*_hex_rgb(h), 1.0)
    return (*_hex_rgb(h[:6]), int(h[6:8], 16) / 255.0)


def _blend(fg: tuple[int, int, int, float], bg: tuple[int, int, int]) -> tuple[float, float, float]:
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1.0 - a) for i in range(3))


def _rel_lum(rgb: tuple[float, float, float]) -> float:
    def ch(x: float) -> float:
        x /= 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    l1, l2 = _rel_lum(a), _rel_lum(b)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def verify_all() -> None:
    """校验全部 SVG 安全性/体积/结构，以及深浅双模式 WCAG AA 对比度。"""
    print('=== 校验 SVG 资源 ===')
    svgs = sorted(ASSETS.glob('*.svg'))
    if len(svgs) != 5:
        raise AssertionError(f'期望 5 个 SVG，实际找到 {len(svgs)}: {[p.name for p in svgs]}')
    for p in svgs:
        raw = p.read_bytes()
        if len(raw) > LIMIT:
            raise AssertionError(f'{p.name} 超过 512 KiB 上限: {len(raw)} B')
        text = raw.decode('utf-8')
        el = ET.fromstring(text)
        if not (el.tag.endswith('}svg') or el.tag == 'svg'):
            raise AssertionError(f'{p.name} 根节点不是 svg')
        for bad in ['<!DOCTYPE', '<!ENTITY', '<script', '<filter', 'mix-blend-mode', 'transform-box', 'http://', 'https://']:
            if bad in ('http://', 'https://'):
                cleaned = text.replace('http://www.w3.org/2000/svg', '').replace('http://www.w3.org/1999/xlink', '')
                if bad in cleaned:
                    raise AssertionError(f'{p.name} 含有外部链接标记 {bad}')
            elif bad.lower() in text.lower():
                raise AssertionError(f'{p.name} 含有禁用标记 {bad}')
        if p.name != 'observatory.svg':
            if '@media(prefers-reduced-motion:reduce)' not in text:
                raise AssertionError(f'{p.name} 缺少 prefers-reduced-motion:reduce')
        if p.name.endswith('-chat.svg'):
            if 'translateX(min(-68px,calc(-25vw + 192px)))' not in text:
                raise AssertionError(f'{p.name} 缺少居中定位公式')
            if 'width="512" height="128"' not in text:
                raise AssertionError(f'{p.name} 缺少 2x Retina 精灵表尺寸')
            hits = re.findall(r'xlink:href="data:image/webp;base64,([^"]+)"', text)
            if len(hits) != 2 or sorted(len(h) for h in hits)[0] >= 30000:
                raise AssertionError(f'{p.name} 内嵌 WebP 异常: {[len(h) for h in hits]}')
        print(f'  OK {p.name:28s} {len(raw):7d} B ({len(raw)/1024:5.1f} KiB)')

    print('=== 校验双模式 WCAG AA 对比度 ===')
    for tf in sorted((PLUGIN / 'themes').glob('*.json')):
        cfg = json.loads(tf.read_text(encoding='utf-8'))
        s = cfg['seeds']
        bg = _hex_rgb(s['background'])
        sb = _hex_rgb(s['sidebar'])
        card = _blend(_hex_rgba(s['card']), bg)
        checks = [
            ('fg/bg', _contrast(_hex_rgb(s['foreground']), bg), 4.5),
            ('fg/sidebar', _contrast(_hex_rgb(s['foreground']), sb), 4.5),
            ('fg/card', _contrast(_hex_rgb(s['foreground']), card), 4.5),
            ('pfg/primary', _contrast(_hex_rgb(s['primaryForeground']), _hex_rgb(s['primary'])), 4.5),
            ('codeFg/bg', _contrast(_hex_rgb(s['codeForeground']), bg), 4.5),
            ('link/bg', _contrast(_hex_rgb(s['link']), bg), 3.0),
            ('link/card', _contrast(_hex_rgb(s['link']), card), 3.0),
            ('success/bg', _contrast(_hex_rgb(s['success']), bg), 3.0),
            ('warning/bg', _contrast(_hex_rgb(s['warning']), bg), 3.0),
            ('error/bg', _contrast(_hex_rgb(s['error']), bg), 3.0),
            ('comment/bg', _contrast(_hex_rgb(cfg['syntax']['comment']), bg), 3.0),
            ('comment/card', _contrast(_hex_rgb(cfg['syntax']['comment']), card), 3.0),
        ]
        print(f'  -- {tf.name} --')
        for name, val, thr in checks:
            if val < thr:
                raise AssertionError(f'{tf.name} {name} 未达标: {val:.2f}:1 < {thr}:1')
            print(f'    PASS {name:14s} {val:5.2f}:1 (>= {thr:.1f}:1)')
    print('全部校验通过！')


def package_dist() -> Path:
    """将纯净的 stellar-atelier 插件打包为 dist/stellar-atelier-v<version>.zip 并附带 Preview.html。"""
    meta = json.loads((PLUGIN / 'plugin.json').read_text(encoding='utf-8'))
    version = meta['version']
    DIST.mkdir(parents=True, exist_ok=True)
    zip_path = DIST / f'stellar-atelier-v{version}.zip'
    with zipfile.ZipFile(zip_path, mode='w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file in sorted(PLUGIN.rglob('*')):
            if file.is_file():
                arcname = Path('stellar-atelier') / file.relative_to(PLUGIN)
                zf.write(file, arcname=arcname.as_posix())
    shutil.copy2(PREVIEW_OUT, DIST / 'Preview.html')
    print(f'已打包: {zip_path} ({zip_path.stat().st_size} B)')
    print(f'已复制: {DIST / "Preview.html"}')
    return zip_path


def install_local() -> Path:
    """将插件覆盖安装至全局目录 ~/.gemini/config/plugins/stellar-atelier（绝不触碰 config.json）。"""
    dst = Path.home() / '.gemini' / 'config' / 'plugins' / 'stellar-atelier'
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(PLUGIN, dst)
    print(f'已安装至: {dst}')
    return dst


def main() -> None:
    parser = argparse.ArgumentParser(description='星屿工坊 · Stellar Atelier 构建与打包工具')
    parser.add_argument('--verify', action='store_true', help='校验 SVG 安全性、体积与双模式 WCAG AA 对比度')
    parser.add_argument('--package', action='store_true', help='打包分发 zip 与 Preview.html 到 dist/')
    parser.add_argument('--install', action='store_true', help='安装插件到 ~/.gemini/config/plugins/stellar-atelier')
    args = parser.parse_args()

    build_all()
    if args.verify:
        verify_all()
    if args.package:
        package_dist()
    if args.install:
        install_local()


if __name__ == '__main__':
    main()
