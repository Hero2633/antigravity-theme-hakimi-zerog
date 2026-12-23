"""Build minimalist liquid-glass / mesh-aura SVG wallpapers for both presets."""
import base64
import io
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
PLUGIN = ROOT / 'stellar-atelier'
OUTPUTS = ROOT / 'outputs'
SVG_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
LIMIT = 512 * 1024
WIDTH, HEIGHT = 1600, 900


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def uri(im: Image.Image, kind: str = 'WEBP', q: int = 86, lossless: bool = False) -> str:
    stream = io.BytesIO()
    if kind == 'WEBP' and lossless:
        im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    else:
        im.save(stream, format=kind, quality=q, method=6)
    return 'data:image/' + kind.lower() + ';base64,' + base64.b64encode(stream.getvalue()).decode()


def add_fine_grain(im: Image.Image, sigma: float, seed: int) -> Image.Image:
    """叠加轻微单色磨砂微颗粒，消除大面积渐变色带并增强玻璃质感。"""
    rng = np.random.default_rng(seed)
    arr = np.asarray(im, dtype=np.float32)
    noise = rng.normal(0.0, sigma, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode='RGB')


def home_motion_css(extra: str = '') -> str:
    # 严格保留 prefers-reduced-motion:reduce 无空格写法以兼容 Preview.html 的 replaceAll 切换
    return f'''<style>
@keyframes orbDriftA{{0%,100%{{transform:translate(0px,0px) scale(1);opacity:.82}}50%{{transform:translate(46px,-30px) scale(1.09);opacity:1}}}}
@keyframes orbDriftB{{0%,100%{{transform:translate(0px,0px) scale(1.03);opacity:.76}}50%{{transform:translate(-52px,34px) scale(.94);opacity:.96}}}}
@keyframes orbDriftC{{0%,100%{{transform:translate(0px,0px) scale(.96);opacity:.66}}50%{{transform:translate(38px,26px) scale(1.08);opacity:.92}}}}
@keyframes ribbonFloatA{{0%,100%{{transform:translate(0px,0px) scaleY(1);opacity:.56}}50%{{transform:translate(-26px,14px) scaleY(1.08);opacity:.88}}}}
@keyframes ribbonFloatB{{0%,100%{{transform:translate(0px,0px) scaleY(1);opacity:.44}}50%{{transform:translate(22px,-16px) scaleY(.92);opacity:.76}}}}
@keyframes bokehPulse{{0%,100%{{transform:translateY(0px) scale(.9);opacity:.22}}50%{{transform:translateY(-14px) scale(1.18);opacity:.68}}}}
.orb-a{{animation:orbDriftA 14s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}
.orb-b{{animation:orbDriftB 19s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}
.orb-c{{animation:orbDriftC 24s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}
.ribbon-a{{animation:ribbonFloatA 16s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}
.ribbon-b{{animation:ribbonFloatB 22s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}
.bokeh{{animation:bokehPulse 9s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}}{extra}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.bokeh{{opacity:.28}}}}
</style>'''


def chat_motion_css() -> str:
    # 严格保留 prefers-reduced-motion:reduce 无空格写法以兼容 Preview.html 的 replaceAll 切换
    return '''<style>
@keyframes chatOrb1{0%,100%{transform:translate(0px,0px) scale(1);opacity:.8}50%{transform:translate(58px,32px) scale(1.1);opacity:1}}
@keyframes chatOrb2{0%,100%{transform:translate(0px,0px) scale(1.04);opacity:.72}50%{transform:translate(-52px,40px) scale(.93);opacity:.96}}
@keyframes chatOrb3{0%,100%{transform:translate(0px,0px) scale(.95);opacity:.68}50%{transform:translate(48px,-36px) scale(1.08);opacity:.94}}
@keyframes chatOrb4{0%,100%{transform:translate(0px,0px) scale(1.02);opacity:.64}50%{transform:translate(-44px,-30px) scale(1.12);opacity:.9}}
@keyframes chatRibbon{0%,100%{transform:translate(0px,0px);opacity:.42}50%{transform:translate(28px,-18px);opacity:.72}}
.corb1{animation:chatOrb1 22s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}
.corb2{animation:chatOrb2 27s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}
.corb3{animation:chatOrb3 31s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}
.corb4{animation:chatOrb4 34s ease-in-out infinite;transform-box:fill-box;transform-origin:center;will-change:transform,opacity}
.crib{animation:chatRibbon 26s ease-in-out infinite;will-change:transform,opacity}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>'''


def home_aura_defs(night: bool) -> str:
    if night:
        o1 = ('#8B7BFF', .34, '#5E4AE8', .12)
        o2 = ('#38BDF8', .26, '#1D74C8', .09)
        o3 = ('#D896FF', .24, '#8F52D4', .08)
        r1 = ('#A79BFF', '#38BDF8')
        r2 = ('#D896FF', '#8AC4FF')
        bokeh_c = '#D8E2FF'
    else:
        o1 = ('#8E7DFF', .24, '#B9ADFF', .09)
        o2 = ('#60C6FF', .20, '#B8E5FF', .07)
        o3 = ('#F2A4D8', .20, '#FAD5EE', .07)
        r1 = ('#7C6CF5', '#38BDF8')
        r2 = ('#E68AC8', '#8AB8FF')
        bokeh_c = '#FFFFFF'
    return f'''<radialGradient id="orbA" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{o1[0]}" stop-opacity="{o1[1]}"/>
  <stop offset=".48" stop-color="{o1[2]}" stop-opacity="{o1[3]}"/>
  <stop offset="1" stop-color="{o1[2]}" stop-opacity="0"/>
 </radialGradient>
 <radialGradient id="orbB" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{o2[0]}" stop-opacity="{o2[1]}"/>
  <stop offset=".5" stop-color="{o2[2]}" stop-opacity="{o2[3]}"/>
  <stop offset="1" stop-color="{o2[2]}" stop-opacity="0"/>
 </radialGradient>
 <radialGradient id="orbC" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{o3[0]}" stop-opacity="{o3[1]}"/>
  <stop offset=".52" stop-color="{o3[2]}" stop-opacity="{o3[3]}"/>
  <stop offset="1" stop-color="{o3[2]}" stop-opacity="0"/>
 </radialGradient>
 <linearGradient id="ribA" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{r1[0]}" stop-opacity="0"/>
  <stop offset=".32" stop-color="{r1[0]}" stop-opacity="{'.34' if night else '.22'}"/>
  <stop offset=".68" stop-color="{r1[1]}" stop-opacity="{'.28' if night else '.18'}"/>
  <stop offset="1" stop-color="{r1[1]}" stop-opacity="0"/>
 </linearGradient>
 <linearGradient id="ribB" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{r2[0]}" stop-opacity="0"/>
  <stop offset=".38" stop-color="{r2[0]}" stop-opacity="{'.24' if night else '.16'}"/>
  <stop offset=".7" stop-color="{r2[1]}" stop-opacity="{'.20' if night else '.14'}"/>
  <stop offset="1" stop-color="{r2[1]}" stop-opacity="0"/>
 </linearGradient>
 <radialGradient id="bkG" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{bokeh_c}" stop-opacity="{'.72' if night else '.85'}"/>
  <stop offset=".45" stop-color="{bokeh_c}" stop-opacity="{'.18' if night else '.26'}"/>
  <stop offset="1" stop-color="{bokeh_c}" stop-opacity="0"/>
 </radialGradient>'''


def home_aura_layer(night: bool) -> str:
    # 将流体光晕与散景微光集中在左中留白和上部过渡带，避开右侧角色面部
    bokeh_pts = [
        (165, 220, 26, 8.6, -1.2),
        (330, 145, 18, 10.4, -3.8),
        (510, 280, 32, 11.8, -5.1),
        (690, 128, 22, 9.4, -2.4),
        (248, 430, 24, 12.2, -6.7),
        (855, 165, 20, 10.0, -4.3),
    ]
    bk_xml = ''.join(
        f'<circle class="bokeh" cx="{x}" cy="{y}" r="{r}" fill="url(#bkG)" '
        f'style="animation-duration:{d:.1f}s;animation-delay:{dl:.1f}s"/>'
        for x, y, r, d, dl in bokeh_pts
    )
    rib_w1 = 2.2 if night else 1.8
    rib_w2 = 1.6 if night else 1.4
    return (
        '<ellipse class="orb-a" cx="290" cy="240" rx="430" ry="300" fill="url(#orbA)"/>'
        '<ellipse class="orb-b" cx="690" cy="180" rx="400" ry="260" fill="url(#orbB)"/>'
        '<ellipse class="orb-c" cx="460" cy="540" rx="380" ry="230" fill="url(#orbC)"/>'
        f'<path class="ribbon-a" d="M-80 390C240 240 620 490 1120 265" fill="none" stroke="url(#ribA)" stroke-width="{rib_w1}" stroke-linecap="round"/>'
        f'<path class="ribbon-b" d="M-40 270C290 420 680 185 1160 355" fill="none" stroke="url(#ribB)" stroke-width="{rib_w2}" stroke-linecap="round"/>'
        f'<g>{bk_xml}</g>'
    )


def build_home_raster(night: bool, bg_hex: str) -> Image.Image:
    src = WORK / ('aura-dark-home-raw.png' if night else 'aura-light-home-raw.png')
    if not src.exists():
        raise FileNotFoundError(f'Missing generated home wallpaper: {src}')
    raw = Image.open(src).convert('RGB')
    # 居中偏向右侧裁切以完整保留右侧角色，再缩放到 1600x900
    im = ImageOps.fit(raw, (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS, centering=(0.72, 0.50))

    # 对左侧边缘和底边做极其平滑的过渡，无缝衔接界面底色
    arr = np.asarray(im, dtype=np.float32)
    bg = np.array(hex_to_rgb(bg_hex), dtype=np.float32)
    xx = np.linspace(0.0, 1.0, WIDTH, dtype=np.float32)[None, :]
    yy = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]

    # 左侧 0~10% 柔和淡入底色，底部 76~100% 平滑沉淀到底色
    left_fade = np.clip((0.09 - xx) / 0.09, 0.0, 1.0)
    left_fade = left_fade * left_fade * (3.0 - 2.0 * left_fade) * 0.62
    bottom_fade = np.clip((yy - 0.74) / 0.26, 0.0, 1.0)
    bottom_fade = bottom_fade * bottom_fade * (3.0 - 2.0 * bottom_fade) * 0.90
    alpha = np.clip(np.maximum(left_fade, bottom_fade), 0.0, 1.0)[:, :, None]
    blended = arr * (1.0 - alpha) + bg[None, None, :] * alpha

    im = Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode='RGB')
    im = add_fine_grain(im, sigma=1.8 if night else 1.4, seed=2026 if night else 2027)

    # 同步保存高清成品至 outputs/
    out_jpg = OUTPUTS / ('Midnight-Orbit.jpg' if night else 'Morning-Mist.jpg')
    im.save(out_jpg, format='JPEG', quality=95, subsampling=0)
    return im


def build_chat_raster(night: bool, bg_hex: str) -> Image.Image:
    """纯程序化生成极简流体网格渐变 + 细腻微颗粒底图，中心阅读区保持高可读性。"""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    u = xx / WIDTH
    v = yy / HEIGHT
    base = np.array(hex_to_rgb(bg_hex), dtype=np.float32)
    img = np.broadcast_to(base, (HEIGHT, WIDTH, 3)).copy()

    if night:
        # 四角与左右外围布置柔和紫/青/粉/蓝极光晕，中心自然保持纯净深曜石
        blobs = [
            (0.08, 0.14, 0.34, 0.36, hex_to_rgb('#7B6BFF'), 0.30),
            (0.92, 0.18, 0.33, 0.38, hex_to_rgb('#38BDF8'), 0.22),
            (0.12, 0.86, 0.34, 0.34, hex_to_rgb('#4F46E5'), 0.22),
            (0.88, 0.84, 0.32, 0.34, hex_to_rgb('#C084FC'), 0.24),
            (0.52, -0.05, 0.42, 0.24, hex_to_rgb('#3B82F6'), 0.14),
        ]
    else:
        # 浅色珍珠云白底 + 柔和薰衣草紫/晴空蓝/浅樱粉外围晕染
        blobs = [
            (0.07, 0.14, 0.36, 0.38, hex_to_rgb('#9D8CFF'), 0.20),
            (0.93, 0.16, 0.36, 0.38, hex_to_rgb('#68CAFF'), 0.18),
            (0.11, 0.86, 0.34, 0.36, hex_to_rgb('#A7C5FF'), 0.17),
            (0.89, 0.85, 0.34, 0.36, hex_to_rgb('#F4AED9'), 0.18),
            (0.50, -0.04, 0.45, 0.22, hex_to_rgb('#C4B8FF'), 0.10),
        ]

    # 中心阅读区抑制因子，确保正文和代码块背景干净通透
    center_dist = ((u - 0.5) / 0.30) ** 2 + ((v - 0.48) / 0.44) ** 2
    center_guard = 0.26 + 0.74 * np.clip(center_dist, 0.0, 1.0)
    center_guard = np.sqrt(np.clip(center_guard, 0.0, 1.0))

    for cx, cy, rx, ry, col, strength in blobs:
        d2 = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
        w = np.exp(-d2 * 1.45) * strength * center_guard
        c = np.array(col, dtype=np.float32)
        img = img * (1.0 - w[:, :, None]) + c[None, None, :] * w[:, :, None]

    # 叠加柔和双层低频流体丝波光带（纯数学计算，零外部素材）
    wave = np.sin(u * 5.2 + v * 2.1 + 0.4) * np.cos(u * 2.4 - v * 3.8 + 1.1)
    edge_mask = np.clip(((u - 0.5) / 0.42) ** 2 + ((v - 0.5) / 0.48) ** 2, 0.0, 1.0)
    tint = np.array(hex_to_rgb('#9BAEFF' if night else '#8C9CF5'), dtype=np.float32)
    wave_w = np.clip(wave * 0.5 + 0.5, 0.0, 1.0) * edge_mask * (0.045 if night else 0.032)
    img = img * (1.0 - wave_w[:, :, None]) + tint[None, None, :] * wave_w[:, :, None]

    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode='RGB')
    im = im.filter(ImageFilter.GaussianBlur(radius=1.2))
    im = add_fine_grain(im, sigma=2.1 if night else 1.5, seed=31415 if night else 27182)
    return im


def build_scene(cfg: dict, home: bool) -> None:
    night = cfg['mode'] == 'dark'
    bg_hex = cfg['seeds']['background']
    path = PLUGIN / cfg['wallpapers']['home' if home else 'chat']['src']

    if home:
        im = build_home_raster(night, bg_hex)
        extra = (
            '\n#banner{display:none}'
            '\n@media(max-aspect-ratio:5/4){#wide{display:none}#banner{display:inline}}'
            '\n@media(min-aspect-ratio:2/1){#wide{transform:translateY(-6%)}}'
        )
        qualities = [86, 82, 78, 74, 70, 66, 62]
    else:
        im = build_chat_raster(night, bg_hex)
        qualities = [88, 84, 78, 72]

    for q in qualities:
        data = uri(im, q=q)
        if home:
            svg = f'''{SVG_HEAD} width="100%" height="100%">
{home_motion_css(extra)}
<defs>
 <linearGradient id="dissolve" x1="0" x2="0" y1="0" y2="1">
  <stop offset=".68" stop-color="white"/><stop offset="1" stop-color="black"/>
 </linearGradient>
 <mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="900"><rect width="1600" height="900" fill="url(#dissolve)"/></mask>
 {home_aura_defs(night)}
 <g id="art">
  <image width="1600" height="900" xlink:href="{data}"/>
  {home_aura_layer(night)}
 </g>
</defs>
<rect width="100%" height="100%" fill="{bg_hex}"/>
<svg id="wide" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMaxYMin slice">
 <use xlink:href="#art"/>
</svg>
<svg id="banner" width="100%" height="100%" viewBox="160 0 1440 900" preserveAspectRatio="xMaxYMin meet">
 <use xlink:href="#art" mask="url(#edge)"/>
</svg>
</svg>'''
        else:
            if night:
                c1 = ('#8B7BFF', .24, '#5E4AE8', .08)
                c2 = ('#38BDF8', .20, '#1D74C8', .06)
                c3 = ('#818CF8', .18, '#4F46E5', .05)
                c4 = ('#D896FF', .20, '#9333EA', .05)
                r1, r2 = '#A79BFF', '#38BDF8'
                rop = '.20'
            else:
                c1 = ('#8E7DFF', .16, '#C4B8FF', .05)
                c2 = ('#5AC2FF', .15, '#BCE7FF', .05)
                c3 = ('#7BA8FF', .14, '#C8DAFF', .04)
                c4 = ('#F09DD4', .15, '#FAD2EC', .04)
                r1, r2 = '#7C6CF5', '#38BDF8'
                rop = '.15'
            svg = f'''{SVG_HEAD} width="100%" height="100%">
{chat_motion_css()}
<defs>
 <radialGradient id="cg1" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{c1[0]}" stop-opacity="{c1[1]}"/><stop offset=".52" stop-color="{c1[2]}" stop-opacity="{c1[3]}"/><stop offset="1" stop-color="{c1[2]}" stop-opacity="0"/></radialGradient>
 <radialGradient id="cg2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{c2[0]}" stop-opacity="{c2[1]}"/><stop offset=".52" stop-color="{c2[2]}" stop-opacity="{c2[3]}"/><stop offset="1" stop-color="{c2[2]}" stop-opacity="0"/></radialGradient>
 <radialGradient id="cg3" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{c3[0]}" stop-opacity="{c3[1]}"/><stop offset=".52" stop-color="{c3[2]}" stop-opacity="{c3[3]}"/><stop offset="1" stop-color="{c3[2]}" stop-opacity="0"/></radialGradient>
 <radialGradient id="cg4" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{c4[0]}" stop-opacity="{c4[1]}"/><stop offset=".52" stop-color="{c4[2]}" stop-opacity="{c4[3]}"/><stop offset="1" stop-color="{c4[2]}" stop-opacity="0"/></radialGradient>
 <linearGradient id="cr1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{r1}" stop-opacity="0"/><stop offset=".4" stop-color="{r1}" stop-opacity="{rop}"/><stop offset=".75" stop-color="{r2}" stop-opacity="{rop}"/><stop offset="1" stop-color="{r2}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="100%" height="100%" fill="{bg_hex}"/>
<svg width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
 <image width="1600" height="900" xlink:href="{data}"/>
 <ellipse class="corb1" cx="150" cy="140" rx="430" ry="300" fill="url(#cg1)"/>
 <ellipse class="corb2" cx="1450" cy="175" rx="410" ry="290" fill="url(#cg2)"/>
 <ellipse class="corb3" cx="195" cy="765" rx="420" ry="290" fill="url(#cg3)"/>
 <ellipse class="corb4" cx="1420" cy="755" rx="400" ry="285" fill="url(#cg4)"/>
 <path class="crib" d="M-80 230C240 60 540 310 860 110" fill="none" stroke="url(#cr1)" stroke-width="1.6" stroke-linecap="round"/>
 <path class="crib" style="animation-delay:-13s" d="M760 800C1060 630 1340 830 1680 650" fill="none" stroke="url(#cr1)" stroke-width="1.4" stroke-linecap="round"/>
</svg>
</svg>'''
        encoded = svg.encode('utf-8')
        if len(encoded) < LIMIT - 2048:
            path.write_bytes(encoded)
            print(f'{path.name} q={q} size={len(encoded)}B', flush=True)
            return
    raise ValueError(f'Wallpaper size limit exceeded for {path.name}')


def chibi_strip_uri() -> str:
    strip_im = Image.open(WORK / 'chibi-strip.png').convert('RGBA')
    assert strip_im.size == (1024, 128), f'Unexpected sprite size: {strip_im.size}'
    stream = io.BytesIO()
    strip_im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    data = stream.getvalue()
    if len(base64.b64encode(data)) > 260 * 1024:
        stream = io.BytesIO()
        strip_im.save(stream, format='WEBP', quality=92, alpha_quality=100, method=6)
        data = stream.getvalue()
    print(f'  chibi-strip WebP raw={len(data)}B b64={len(base64.b64encode(data))}B', flush=True)
    return 'data:image/webp;base64,' + base64.b64encode(data).decode()


def build_column(cfg: dict) -> None:
    """保留 Q 版像素 Gemini 娘互动剧场，去除天文行星彩蛋与土金色曲线边饰，升级为冷紫/冰青极简光带。"""
    seed = cfg['seeds']
    night = cfg['mode'] == 'dark'
    fg = seed['primary']
    # 新版冷紫 + 冰青 + 柔粉极简配色（取代旧版土金色）
    spark = '#DCE8FF' if night else '#4F46E5'
    ink = '#151226' if night else '#1E2942'
    accent = '#B8ADFF' if night else '#5B4CE0'
    pink = '#F59AC8' if night else '#C23B72'
    cyan = '#6EE7D8' if night else '#0E7A6D'
    blue = '#7CC6FF' if night else '#2563EB'
    paper = '#F5F7FF' if night else '#FFFFFF'
    bub_bg = '#1A1F33' if night else '#FFFFFF'
    bub_stroke = '#9EA8FF' if night else '#6E78C8'
    rail_a = '#A79BFF' if night else '#5B4CE0'
    rail_b = '#5CE1E6' if night else '#38BDF8'
    sprite = chibi_strip_uri()

    svg = f'''{SVG_HEAD} width="100%" height="100%" preserveAspectRatio="none">
<style>
:root{{--period:96s}}
@media(max-width:700px){{:root{{--period:74s}}}}
@media(max-width:520px){{:root{{--period:54s}}}}
#portrait{{transform:translate(-186px,-222px)}}
#route{{animation:patrol var(--period) linear infinite}}
#flip{{transform-origin:64px 64px;animation:turn var(--period) step-end infinite}}
#body{{transform-origin:64px 124px;animation:bodyBob var(--period) ease-in-out infinite}}
#shadow{{transform-origin:64px 124px;animation:shadowBeat var(--period) ease-in-out infinite}}
#walk-wrap{{opacity:0;animation:showWalk var(--period) step-end infinite}}
#act-wrap{{opacity:1;animation:showAct var(--period) step-end infinite}}
#walk-strip{{animation:stride .72s steps(4) infinite}}
#act-strip{{transform:translateX(-512px);animation:actPose var(--period) step-end infinite}}
#pet{{transform:translate(106px,34px);animation:petMove var(--period) ease-in-out infinite}}
#pet-bob{{animation:petFloat 2.8s ease-in-out infinite}}
#pet-star{{opacity:1;animation:showStar var(--period) step-end infinite}}
#pet-blob{{opacity:0;animation:showBlob var(--period) step-end infinite}}
.fx{{opacity:0}}
#fx-note1{{animation:note1 var(--period) ease-out infinite}}
#fx-note2{{animation:note2 var(--period) ease-out infinite}}
#fx-spark{{animation:winkSpark var(--period) ease-in-out infinite}}
#fx-think{{animation:thinkBub var(--period) ease-in-out infinite}}
#fx-d1{{animation:dot1 var(--period) step-end infinite}}
#fx-d2{{animation:dot2 var(--period) step-end infinite}}
#fx-d3{{animation:dot3 var(--period) step-end infinite}}
#fx-idea{{animation:ideaStar var(--period) ease-out infinite}}
#fx-heart{{animation:petHeart var(--period) ease-out infinite}}
#fx-burst{{animation:burstUp var(--period) ease-out infinite}}
#fx-tea{{animation:teaCup var(--period) ease-in-out infinite}}
#fx-steam{{animation:steamUp 1.8s ease-in-out infinite}}
#fx-zzz1{{animation:zzz1 var(--period) ease-out infinite}}
#fx-zzz2{{animation:zzz2 var(--period) ease-out infinite}}
#fx-wake{{animation:wakeBang var(--period) ease-out infinite}}
#fx-dust1{{animation:stepDust1 var(--period) ease-out infinite}}
#fx-dust2{{animation:stepDust2 var(--period) ease-out infinite}}
@keyframes patrol{{
 0%,4%{{transform:translateX(0);animation-timing-function:ease-in-out}}
 14%,26%{{transform:translateX(calc(min(0px,260px - 100vw) * 0.24));animation-timing-function:ease-in-out}}
 39%,54%{{transform:translateX(calc(min(0px,260px - 100vw) * 0.66));animation-timing-function:ease-in-out}}
 64%,74%{{transform:translateX(calc(min(0px,260px - 100vw) * 0.44));animation-timing-function:ease-in-out}}
 87%,100%{{transform:translateX(0)}}
}}
@keyframes turn{{
 0%,14%,39%,54%,64%,74%,87%,100%{{transform:scaleX(1)}}
 4%,26%{{transform:scaleX(-1)}}
}}
@keyframes showWalk{{
 0%,14%,39%,64%,87%,100%{{opacity:0}}
 4%,26%,54%,74%{{opacity:1}}
}}
@keyframes showAct{{
 0%,14%,39%,64%,87%,100%{{opacity:1}}
 4%,26%,54%,74%{{opacity:0}}
}}
@keyframes stride{{from{{transform:translateX(0)}}to{{transform:translateX(-512px)}}}}
@keyframes actPose{{
 0%,14%,22.5%,39%,53%,64%,70.5%,87%,100%{{transform:translateX(-512px)}}
 16%{{transform:translateX(-640px)}}
 40%{{transform:translateX(-768px)}}
 66%{{transform:translateX(-896px)}}
}}
@keyframes bodyBob{{
 0%,14%,22.5%,39%,53%,64%,70.5%,87%,96%,100%{{transform:translateY(0) scale(1,1)}}
 16.8%{{transform:translateY(-3px) scale(1.02,.98)}}
 18.2%{{transform:translateY(0) scale(1,1)}}
 19.6%{{transform:translateY(-3px) scale(1.01,.99)}}
 21.2%{{transform:translateY(0) scale(1,1)}}
 40%,52.4%{{transform:translateY(5px) scale(1,1)}}
 64.8%{{transform:translateY(3px) scale(1.05,.94)}}
 66%{{transform:translateY(0) scale(.96,1.04)}}
 67.4%{{transform:translateY(-16px) scale(1,1)}}
 69.2%{{transform:translateY(-12px) scale(1,1)}}
 70.2%{{transform:translateY(0) scale(1.05,.95)}}
 71%{{transform:translateY(0) scale(1,1)}}
 89.5%,93.8%{{transform:translateY(2px) scale(1,.98)}}
 94.5%{{transform:translateY(-7px) scale(.98,1.02)}}
 95.4%{{transform:translateY(0) scale(1,1)}}
}}
@keyframes shadowBeat{{
 0%,14%,64%,71%,100%{{transform:scaleX(1);opacity:.22}}
 40%,52.4%{{transform:scaleX(1.1);opacity:.26}}
 64.8%,70.2%{{transform:scaleX(1.12);opacity:.28}}
 67.4%,69.2%{{transform:scaleX(.62);opacity:.10}}
 94.5%{{transform:scaleX(.82);opacity:.14}}
}}
@keyframes petMove{{
 0%,4%{{transform:translate(106px,34px)}}
 14%,21.8%{{transform:translate(106px,28px)}}
 23%,38.5%{{transform:translate(86px,-4px)}}
 40%,52.8%{{transform:translate(106px,60px)}}
 54.5%,64%{{transform:translate(-12px,36px)}}
 65.8%{{transform:translate(106px,52px)}}
 67.6%{{transform:translate(110px,12px)}}
 69.6%{{transform:translate(106px,24px)}}
 71%,74%{{transform:translate(106px,34px)}}
 76%,87%{{transform:translate(-12px,36px)}}
 88.5%,100%{{transform:translate(106px,34px)}}
}}
@keyframes petFloat{{
 0%,100%{{transform:translateY(0)}}
 50%{{transform:translateY(-4.5px)}}
}}
@keyframes showStar{{
 0%,39.5%,53.2%,65%,71.2%,100%{{opacity:1}}
 39.8%,65.3%{{opacity:0}}
}}
@keyframes showBlob{{
 0%,39.5%,53.2%,65%,71.2%,100%{{opacity:0}}
 39.8%,65.3%{{opacity:1}}
}}
@keyframes note1{{
 0%,5.8%,11.2%,100%{{opacity:0;transform:translate(96px,14px)}}
 6.8%{{opacity:1;transform:translate(102px,4px)}}
 10.6%{{opacity:0;transform:translate(110px,-6px)}}
}}
@keyframes note2{{
 0%,7.8%,13.2%,100%{{opacity:0;transform:translate(20px,16px)}}
 8.8%{{opacity:1;transform:translate(26px,6px)}}
 12.6%{{opacity:0;transform:translate(32px,-4px)}}
}}
@keyframes winkSpark{{
 0%,15.8%,22.4%,100%{{opacity:0;transform:translate(96px,10px) scale(.6)}}
 17.2%,19.6%{{opacity:1;transform:translate(100px,6px) scale(1.1)}}
 21.8%{{opacity:0;transform:translate(104px,0px) scale(.7)}}
}}
@keyframes thinkBub{{
 0%,40.4%,51.6%,100%{{opacity:0;transform:translate(-6px,12px) scale(.8)}}
 41.4%,50.6%{{opacity:1;transform:translate(-6px,12px) scale(1)}}
}}
@keyframes dot1{{0%,40.4%,49.2%,100%{{opacity:0}}41.8%{{opacity:1}}}}
@keyframes dot2{{0%,42.6%,49.2%,100%{{opacity:0}}43.2%{{opacity:1}}}}
@keyframes dot3{{0%,44.6%,49.2%,100%{{opacity:0}}45%{{opacity:1}}}}
@keyframes ideaStar{{
 0%,48.2%,52.2%,100%{{opacity:0;transform:translate(8px,8px) scale(.4)}}
 49.4%,50.8%{{opacity:1;transform:translate(8px,4px) scale(1.2)}}
}}
@keyframes petHeart{{
 0%,45.6%,52.6%,100%{{opacity:0;transform:translate(114px,46px) scale(.6)}}
 46.8%{{opacity:1;transform:translate(114px,36px) scale(1.15)}}
 51.8%{{opacity:0;transform:translate(114px,24px) scale(.85)}}
}}
@keyframes burstUp{{
 0%,65.8%,71.2%,100%{{opacity:0;transform:translateY(0) scaleY(.5)}}
 66.8%{{opacity:1;transform:translateY(-3px) scaleY(1.05)}}
 69.8%{{opacity:.9;transform:translateY(-12px) scaleY(1)}}
 71%{{opacity:0;transform:translateY(-15px) scaleY(.75)}}
}}
@keyframes teaCup{{
 0%,88.2%,94%,100%{{opacity:0;transform:translate(2px,72px) scale(.85)}}
 89.2%,93%{{opacity:1;transform:translate(2px,66px) scale(1)}}
}}
@keyframes steamUp{{
 0%{{opacity:.2;transform:translateY(0)}}
 50%{{opacity:.9;transform:translateY(-3.5px)}}
 100%{{opacity:0;transform:translateY(-7px)}}
}}
@keyframes zzz1{{
 0%,88.6%,94.2%,100%{{opacity:0;transform:translate(96px,14px)}}
 89.8%{{opacity:.95;transform:translate(102px,4px)}}
 93.6%{{opacity:0;transform:translate(108px,-6px)}}
}}
@keyframes zzz2{{
 0%,90%,94.6%,100%{{opacity:0;transform:translate(106px,8px)}}
 91.2%{{opacity:.95;transform:translate(112px,-2px)}}
 94.2%{{opacity:0;transform:translate(116px,-10px)}}
}}
@keyframes wakeBang{{
 0%,94%,96.4%,100%{{opacity:0;transform:translate(96px,8px) scale(.5)}}
 94.6%,95.6%{{opacity:1;transform:translate(100px,2px) scale(1.15)}}
}}
@keyframes stepDust1{{
 0%,4.2%,14%,26.2%,39%,54.2%,64%,74.2%,87%,100%{{opacity:0;transform:translate(32px,118px)}}
 7%,29%,57%,77%{{opacity:.7;transform:translate(22px,108px)}}
 10.5%,32.5%,60.5%,80.5%{{opacity:0;transform:translate(12px,100px)}}
}}
@keyframes stepDust2{{
 0%,4.2%,14%,26.2%,39%,54.2%,64%,74.2%,87%,100%{{opacity:0;transform:translate(92px,118px)}}
 9.5%,33%,59.5%,82%{{opacity:.66;transform:translate(102px,108px)}}
 13%,36.5%,63%,85.5%{{opacity:0;transform:translate(112px,100px)}}
}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.fx{{display:none}}}}
</style>
<defs>
 <linearGradient id="rail" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{rail_a}" stop-opacity="0"/>
  <stop offset=".16" stop-color="{rail_a}" stop-opacity="0"/>
  <stop offset=".36" stop-color="{rail_a}" stop-opacity="{'.38' if night else '.26'}"/>
  <stop offset=".5" stop-color="{rail_b}" stop-opacity="{'.52' if night else '.34'}"/>
  <stop offset=".64" stop-color="{rail_a}" stop-opacity="{'.38' if night else '.26'}"/>
  <stop offset=".84" stop-color="{rail_a}" stop-opacity="0"/>
  <stop offset="1" stop-color="{rail_a}" stop-opacity="0"/>
 </linearGradient>
 <linearGradient id="pStarG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#DCE8FF"/>
  <stop offset=".5" stop-color="#C6B4FF"/>
  <stop offset="1" stop-color="#6EE7D8"/>
 </linearGradient>
 <linearGradient id="pBlobG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#8DE6FF" stop-opacity=".92"/>
  <stop offset=".5" stop-color="#B9A6FF" stop-opacity=".92"/>
  <stop offset="1" stop-color="#F7B8DE" stop-opacity=".92"/>
 </linearGradient>
 <linearGradient id="sparkRay" gradientUnits="userSpaceOnUse" x1="0" y1="120" x2="0" y2="40">
  <stop offset="0" stop-color="{rail_b}" stop-opacity="0"/>
  <stop offset=".65" stop-color="{accent}" stop-opacity=".75"/>
  <stop offset="1" stop-color="{paper}" stop-opacity="1"/>
 </linearGradient>
 <image id="sheet" xlink:href="{sprite}" width="1024" height="128"/>
</defs>
<svg x="0" y="100%" width="100%" height="1" overflow="visible">
 <rect x="0" y="-98.5" width="100%" height="1.5" rx=".75" fill="url(#rail)"/>
</svg>
<svg x="100%" y="100%" overflow="visible" width="1" height="1">
 <g id="portrait">
  <g id="route">
   <ellipse id="shadow" cx="64" cy="124" rx="34" ry="4" fill="{fg}" opacity=".22"/>
   <g id="fx-dust1" class="fx" shape-rendering="crispEdges">
    <rect x="0" y="0" width="2.5" height="2.5" fill="{cyan}"/>
    <rect x="5" y="-2.5" width="2.5" height="2.5" fill="{accent}"/>
   </g>
   <g id="fx-dust2" class="fx" shape-rendering="crispEdges">
    <rect x="0" y="0" width="2.5" height="2.5" fill="{accent}"/>
    <rect x="-5" y="-2.5" width="2.5" height="2.5" fill="{cyan}"/>
   </g>
   <g id="fx-burst" class="fx">
    <rect x="16" y="66" width="2" height="54" rx="1" fill="url(#sparkRay)"/>
    <rect x="33.9" y="54" width="2.2" height="66" rx="1.1" fill="url(#sparkRay)"/>
    <rect x="61.7" y="40" width="2.6" height="80" rx="1.3" fill="url(#sparkRay)"/>
    <rect x="89.9" y="56" width="2.2" height="64" rx="1.1" fill="url(#sparkRay)"/>
    <rect x="108" y="70" width="2" height="50" rx="1" fill="url(#sparkRay)"/>
    <circle cx="17" cy="66" r="2.2" fill="{paper}"/>
    <circle cx="35" cy="54" r="2.7" fill="{cyan}"/>
    <circle cx="63" cy="40" r="3.2" fill="{paper}"/>
    <circle cx="91" cy="56" r="2.7" fill="{accent}"/>
    <circle cx="109" cy="70" r="2.2" fill="{paper}"/>
    <circle cx="49" cy="80" r="2" fill="{blue}"/>
    <circle cx="77" cy="86" r="2" fill="{pink}"/>
   </g>
   <g id="body">
    <g id="flip">
     <svg width="128" height="128" overflow="hidden">
      <g id="walk-wrap"><use id="walk-strip" xlink:href="#sheet"/></g>
      <g id="act-wrap"><use id="act-strip" xlink:href="#sheet"/></g>
     </svg>
    </g>
   </g>
   <g id="pet">
    <g id="pet-bob">
     <g transform="scale(1.42)">
      <g id="pet-star">
       <path d="M10 0 Q12.2 7.8 20 10 Q12.2 12.2 10 20 Q7.8 12.2 0 10 Q7.8 7.8 10 0 Z" fill="url(#pStarG)" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round"/>
       <circle cx="8" cy="9.6" r="1.1" fill="{ink}"/>
       <circle cx="12" cy="9.6" r="1.1" fill="{ink}"/>
       <circle cx="7.4" cy="6.2" r="1" fill="{paper}" opacity=".88"/>
       <ellipse cx="6.2" cy="11.4" rx="1.2" ry=".7" fill="{pink}" opacity=".75"/>
       <ellipse cx="13.8" cy="11.4" rx="1.2" ry=".7" fill="{pink}" opacity=".75"/>
      </g>
      <g id="pet-blob">
       <path d="M2 14 Q2 5 10 5 Q18 5 18 14 Q18 18 14 17.5 Q10 18.8 6 17.5 Q2 18 2 14 Z" fill="url(#pBlobG)" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round"/>
       <circle cx="7.6" cy="11.2" r="1.1" fill="{ink}"/>
       <circle cx="12.4" cy="11.2" r="1.1" fill="{ink}"/>
       <path d="M9 13 Q10 14 11 13" fill="none" stroke="{ink}" stroke-width=".9" stroke-linecap="round"/>
       <ellipse cx="5.8" cy="12.8" rx="1.2" ry=".7" fill="{pink}" opacity=".75"/>
       <ellipse cx="14.2" cy="12.8" rx="1.2" ry=".7" fill="{pink}" opacity=".75"/>
      </g>
     </g>
    </g>
   </g>
   <g id="fx-note1" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="6" width="3" height="2" fill="{cyan}"/>
     <rect x="2" y="1" width="1.5" height="6" fill="{cyan}"/>
     <rect x="3" y="1" width="3" height="1.5" fill="{cyan}"/>
    </g>
   </g>
   <g id="fx-note2" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="6" width="3" height="2" fill="{accent}"/>
     <rect x="2" y="1" width="1.5" height="6" fill="{accent}"/>
     <rect x="3" y="1" width="3" height="1.5" fill="{accent}"/>
    </g>
   </g>
   <g id="fx-spark" class="fx">
    <g transform="scale(1.3)">
     <path d="M6 0Q7 5 12 6Q7 7 6 12Q5 7 0 6Q5 5 6 0Z" fill="{cyan}" stroke="{ink}" stroke-width=".8"/>
     <circle cx="13" cy="2" r="1.3" fill="{paper}"/>
    </g>
   </g>
   <g id="fx-think" class="fx">
    <g transform="scale(1.3)">
     <rect x="0" y="0" width="26" height="12" rx="4" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width="1"/>
     <circle cx="22" cy="13.5" r="1.6" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width=".9"/>
     <circle id="fx-d1" cx="7" cy="6" r="1.5" fill="{cyan}"/>
     <circle id="fx-d2" cx="13" cy="6" r="1.5" fill="{accent}"/>
     <circle id="fx-d3" cx="19" cy="6" r="1.5" fill="{pink}"/>
    </g>
   </g>
   <g id="fx-idea" class="fx">
    <g transform="scale(1.3)">
     <path d="M7 0Q8.2 5.8 14 7Q8.2 8.2 7 14Q5.8 8.2 0 7Q5.8 5.8 7 0Z" fill="{spark}" stroke="{ink}" stroke-width="1"/>
    </g>
   </g>
   <g id="fx-heart" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.35)">
     <path d="M2 0h2v1h1V0h2v1h1v2H7v1H6v1H5v1H4V5H3V4H2V3H1V1h1z" fill="{pink}"/>
     <rect x="2" y="1" width="1" height="1" fill="{paper}"/>
    </g>
   </g>
   <g id="fx-tea" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="6" width="8" height="6" rx="1" fill="{paper}" stroke="{ink}" stroke-width="1"/>
     <path d="M8 7h2v3H8" fill="none" stroke="{ink}" stroke-width="1"/>
     <rect x="-1" y="12" width="10" height="1.5" fill="{accent}"/>
     <g id="fx-steam">
      <rect x="2" y="1" width="1.2" height="4" fill="{accent}"/>
      <rect x="5" y="0" width="1.2" height="4" fill="{cyan}"/>
     </g>
    </g>
   </g>
   <g id="fx-zzz1" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <path d="M0 0h5v1L1 4h4v1H0V4l4-3H0z" fill="{accent}"/>
    </g>
   </g>
   <g id="fx-zzz2" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <path d="M0 0h6v1.2L1.5 5H6v1.2H0V5l4.5-3.8H0z" fill="{cyan}"/>
    </g>
   </g>
   <g id="fx-wake" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="0" width="4" height="8" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/>
     <rect x="0" y="10" width="4" height="3.5" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/>
    </g>
   </g>
  </g>
 </g>
</svg>
</svg>'''
    out = PLUGIN / cfg['wallpapers']['chatColumn']['src']
    out.write_bytes(svg.encode('ascii'))
    print(f'{out.name} size={out.stat().st_size}B', flush=True)


def main() -> None:
    for file in sorted((PLUGIN / 'themes').glob('*.json')):
        cfg = json.loads(file.read_text(encoding='utf-8'))
        build_scene(cfg, home=True)
        build_scene(cfg, home=False)
        build_column(cfg)


if __name__ == '__main__':
    main()
