"""Build local, self-contained SVG wallpapers for both native presets."""
import base64
import io
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'work'
# 优先加载 work/lib 中的本地依赖，确保系统 Python 即可稳定运行
if str(WORK/'lib') not in sys.path:
    sys.path.insert(0, str(WORK/'lib'))

import numpy as np
from PIL import Image, ImageFilter, ImageOps

PLUGIN = ROOT/'stellar-atelier'
ASSETS = PLUGIN/'assets'
SVG = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
LIMIT = 512 * 1024

def motion_css(night, extra=''):
    # 仅输出当前模式用到的关键帧，合并为单个 <style> 标签；
    # 严格保留 prefers-reduced-motion:reduce 无空格写法以兼容 Preview.html 的 replaceAll 切换
    kf = '@keyframes glint{0%,100%{opacity:.28}50%{opacity:.86}}' if night else '@keyframes drift{0%,100%{opacity:.3}50%{opacity:.8}}'
    return f'''<style>
{kf}
@keyframes meteor{{0%{{opacity:0;transform:translateX(0)}}3%{{opacity:1}}8%{{opacity:.87}}14%{{opacity:0;transform:translateX(-345px)}}100%{{opacity:0;transform:translateX(-345px)}}}}
.meteor{{animation:meteor 12s linear infinite;opacity:0}}
.particle{{opacity:.52;will-change:opacity}}{extra}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.particle{{opacity:.42}}}}
</style>'''

def uri(im, kind='WEBP', q=90, lossless=False):
    stream = io.BytesIO()
    if kind == 'WEBP' and lossless:
        im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    else:
        im.save(stream, format=kind, quality=q, method=6)
    return 'data:image/'+kind.lower()+';base64,'+base64.b64encode(stream.getvalue()).decode()

def sky_defs(night, home):
    # 将 halo、裁剪区、拖尾渐变和流星模板统一放入根级 <defs>，避免嵌套 <defs>
    tones = ('#B6DFFF','#E0D0FF','#FFE2AD') if night else ('#FFF9EB','#FFF1C7','#E1F8FF')
    bottom = 369 if home else 175
    parts = [
        '<radialGradient id="halo"><stop stop-color="#ffdc9b" stop-opacity=".72"/><stop offset=".45" stop-color="#ffdfaa" stop-opacity=".23"/><stop offset="1" stop-color="#ffcd82" stop-opacity="0"/></radialGradient>',
        f'<clipPath id="sky"><rect x="357" y="0" width="730" height="{bottom}"/></clipPath>',
    ]
    for i,c in enumerate(tones):
        parts.append(f'<linearGradient id="tail{i}"><stop stop-color="#fff"/><stop offset=".22" stop-color="{c}" stop-opacity=".76"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>')
        parts.append(f'<g id="m{i}"><path d="M0 -3L194 0L0 3Z" fill="url(#tail{i})" opacity=".28"/><path d="M0 -1.1L177 0L0 1.1Z" fill="url(#tail{i})"/><circle r="12" fill="url(#halo)"/><circle r="2.1" fill="#fff"/></g>')
    return ''.join(parts)

def shower(night, home):
    # Keep the trails behind the window frame, clear of the portrait and the reading area.
    # 将 clip-path 固定在外层不平移的 <g> 上，防止超宽屏 translateY 导致裁剪区下移越出窗框
    strength = (.96 if night else .72) if home else (.53 if night else .67)
    waves = [(0.05,1046,15,1.12),(.26,810,-16,.84),(.51,952,60,.92),
             (.79,698,19,.66),(1.1,1080,65,.81),(1.53,884,3,.56),
             (4.75,846,8,.82),(5.07,1030,47,.96),(5.4,720,-9,.7),
             (8.2,987,4,.95),(8.55,830,43,.7),(8.8,1094,31,1.12),(9.17,775,7,.66)]
    parts = [f'<g clip-path="url(#sky)"><g class="shower" opacity="{strength}">']
    for n,(delay,x,y,k) in enumerate(waves):
        angle = (24 if home else 17) + (n%4)*1.5
        parts.append(f'<g transform="translate({x} {y}) rotate(-{angle}) scale({k})"><g class="meteor" style="animation-delay:{delay-12:.2f}s"><use xlink:href="#m{n%3}"/></g></g>')
    return ''.join(parts)+'</g></g>'

def motes(night, home):
    rng = random.Random(314)
    parts = []
    for n in range(14 if home else 12):
        x = rng.randrange(386,1028) if home else rng.choice([rng.randrange(35,306),rng.randrange(1290,1550)])
        y = rng.randrange(38,384 if home else 732)
        dur = rng.randrange(5,8) if night else rng.randrange(9,14)
        delay = rng.randrange(1,dur*10)/10
        css = f'animation:{"glint" if night else "drift"} {dur}s ease-in-out -{delay}s infinite'
        radius = rng.choice([1.2,1.65,2.1])
        if n%6==0:
            parts.append(f'<g class="particle" style="{css}"><circle cx="{x}" cy="{y}" r="7" fill="url(#halo)"/><path d="M{x} {y-5}q.5 4 3.5 5q-3 1-3.5 5q-.5-4-3.5-5q3-.5 3.5-5Z"/></g>')
        else:
            parts.append(f'<circle class="particle" cx="{x}" cy="{y}" r="{radius}" style="{css}"/>')
    parts.append(shower(night, home))
    return '<g fill="#fff6cf">'+''.join(parts)+'</g>'

def home_orbits_def(night):
    ink = '#ffda94' if night else '#58347c'
    return f'<g id="dial" stroke="{ink}" fill="none"><path d="M-141 -126C-273 -145 -362 -63 -322 7" stroke-width="1.6" opacity=".52"/><circle cx="-319" cy="-119" r="3.2" fill="{ink}" opacity=".7"/></g>'

def home_orbits():
    return '<svg x="50%" y="75%" width="1" height="1" overflow="visible"><use xlink:href="#dial"/><use xlink:href="#dial" transform="scale(-1 1)"/></svg>'

def scene(cfg, home):
    night = cfg['mode']=='dark'
    if home:
        title = 'Midnight-Orbit' if night else 'Morning-Mist'
        im = Image.open(ROOT/'outputs'/(title+'.jpg')).convert('RGB')
        # Preserve sharp details on the character while suppressing fine JPEG grain.
        im = im.filter(ImageFilter.GaussianBlur(.38))
    else:
        src = WORK/('room-night.webp' if night else 'room-day.webp')
        im = Image.open(src).convert('RGB')
        # A single soft focus field across the whole room, independent of column width.
        y,x = np.mgrid[-1:1:450j,-1:1:800j]
        if night:
            f = np.clip((x*x+.49*(y+.16)**2-.13)/.83,0,1)
            f = f*f*(3-2*f)
            opacity = .27+.51*f
        else:
            # 浅色模式向下延展柔雾阅读区，确保全部语义色与语法色稳过 WCAG AA >= 4.5:1
            f = np.clip((x*x+.34*(y+.02)**2-.16)/.80,0,1)
            f = f*f*(3-2*f)
            opacity = .14+.41*f
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(.65)),
                             im.filter(ImageFilter.GaussianBlur(4.2)),
                             Image.fromarray(np.uint8(f*255)).resize(im.size))
        mask = Image.fromarray(np.uint8(opacity*255)).resize(im.size)
        im = Image.composite(im,Image.new('RGB',im.size,cfg['seeds']['background']),mask)
    path = PLUGIN/cfg['wallpapers']['home' if home else 'chat']['src']
    home_extra = '\n#banner{display:none}\n@media(max-width:935px){#dials{display:none}}\n@media(max-aspect-ratio:5/4){#wide{display:none}#banner{display:inline}}\n@media(min-aspect-ratio:2/1){#wide{transform:translateY(-9%)}.shower{transform:translateY(60px)}}'
    for quality in ([88,86,84,82,80] if home else [91,86]):
        data = uri(im,q=quality)
        if home:
            # A narrow pane gets a shallow banner above the greeting.
            svg = f'''{SVG} width="100%" height="100%">
{motion_css(night, home_extra)}
<defs>
 <linearGradient id="dissolve" x1="0" x2="0" y1="0" y2="1">
  <stop offset=".65" stop-color="white"/><stop offset="1" stop-color="black"/>
 </linearGradient>
 <mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="900"><rect width="1600" height="900" fill="url(#dissolve)"/></mask>
 {sky_defs(night, True)}
 {home_orbits_def(night)}
 <g id="art"><image width="1600" height="900" xlink:href="{data}"/>{motes(night,True)}</g>
</defs>
<rect width="100%" height="100%" fill="{cfg['seeds']['background']}"/>
<svg id="wide" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMaxYMin slice">
 <use xlink:href="#art"/>
</svg>
<svg id="banner" width="100%" height="100%" viewBox="185 0 1415 900" preserveAspectRatio="xMaxYMin meet">
 <use xlink:href="#art" mask="url(#edge)"/>
</svg>
<g id="dials">{home_orbits()}</g>
</svg>'''
        else:
            # 将底图与星尘、流星雨放入同一个 viewBox 和 slice 策略中，修复不同宽高比下的坐标系错位
            svg = f'''{SVG} width="100%" height="100%">
{motion_css(night)}
<defs>
 {sky_defs(night, False)}
</defs>
<svg width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
 <image width="1600" height="900" xlink:href="{data}"/>
 {motes(night,False)}
</svg>
</svg>'''
        if len(svg.encode()) < LIMIT-1024:
            path.write_bytes(svg.encode())
            print(path.name,quality,path.stat().st_size,flush=True)
            return
    raise ValueError('Wallpaper size limit exceeded')

def chibi_strip_uri():
    strip_im = Image.open(WORK/'chibi-strip.png').convert('RGBA')
    assert strip_im.size == (1024, 128)
    # 优先使用无损 WebP 保证像素锐利；若体积过大则降级至高质量透明 WebP
    stream = io.BytesIO()
    strip_im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    data = stream.getvalue()
    if len(base64.b64encode(data)) > 260 * 1024:
        stream = io.BytesIO()
        strip_im.save(stream, format='WEBP', quality=92, alpha_quality=100, method=6)
        data = stream.getvalue()
    print(f'  chibi-strip WebP raw={len(data)}B b64={len(base64.b64encode(data))}B', flush=True)
    return 'data:image/webp;base64,' + base64.b64encode(data).decode()

def column(cfg):
    seed = cfg['seeds']
    night = cfg['mode'] == 'dark'
    fg = seed['primary']
    gold = '#FFDA94' if night else '#8E531C'
    ink = '#221B3D' if night else '#293245'
    accent = '#C5B8FF' if night else '#56458E'
    pink = '#FF9EB5' if night else '#B83D5E'
    cyan = '#7DDCC5' if night else '#146B5A'
    blue = '#85C8FF' if night else '#2A63A8'
    paper = '#F4F6FF' if night else '#FFFDF9'
    bub_bg = '#24223D' if night else '#F9F5EE'
    bub_stroke = '#C5B8FF' if night else '#6E5AA8'
    rail_col = '#FFDA94' if night else '#9A5C1F'
    sprite = chibi_strip_uri()
    # 纯 ASCII、单个 <style>、严格保留 prefers-reduced-motion:reduce 无空格写法以兼容 Preview.html
    # 展示框升级为 128x128（1:1 源图无损像素，有效人高 ~114px），脚底固定 y=124 配合 translate(-186px,-222px) 锁死距底 98px；
    # 同步放大并重算小跟宠、阴影、星尘喷泉与全部彩蛋锚点
    svg = f'''{SVG} width="100%" height="100%" preserveAspectRatio="none">
<style>
:root{{--period:96s;--rare:192s}}
@media(max-width:700px){{:root{{--period:74s;--rare:148s}}}}
@media(max-width:520px){{:root{{--period:54s;--rare:108s}}}}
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
#fx-ring{{animation:rarePlanet var(--rare) ease-in-out infinite}}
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
 0%,14%,64%,71%,100%{{transform:scaleX(1);opacity:.26}}
 40%,52.4%{{transform:scaleX(1.1);opacity:.30}}
 64.8%,70.2%{{transform:scaleX(1.12);opacity:.32}}
 67.4%,69.2%{{transform:scaleX(.62);opacity:.11}}
 94.5%{{transform:scaleX(.82);opacity:.16}}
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
 69.8%{{opacity:.92;transform:translateY(-12px) scaleY(1)}}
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
 7%,29%,57%,77%{{opacity:.72;transform:translate(22px,108px)}}
 10.5%,32.5%,60.5%,80.5%{{opacity:0;transform:translate(12px,100px)}}
}}
@keyframes stepDust2{{
 0%,4.2%,14%,26.2%,39%,54.2%,64%,74.2%,87%,100%{{opacity:0;transform:translate(92px,118px)}}
 9.5%,33%,59.5%,82%{{opacity:.68;transform:translate(102px,108px)}}
 13%,36.5%,63%,85.5%{{opacity:0;transform:translate(112px,100px)}}
}}
@keyframes rarePlanet{{
 0%,80.5%,87.8%,100%{{opacity:0;transform:translate(-30px,4px) scale(.8)}}
 82%{{opacity:1;transform:translate(12px,-14px) scale(1)}}
 85.2%{{opacity:1;transform:translate(82px,-16px) scale(1.05)}}
 87.2%{{opacity:0;transform:translate(126px,2px) scale(.8)}}
}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.fx{{display:none}}}}
</style>
<defs>
 <linearGradient id="rail" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{rail_col}" stop-opacity="0"/>
  <stop offset=".12" stop-color="{rail_col}" stop-opacity="0"/>
  <stop offset=".24" stop-color="{rail_col}" stop-opacity=".35"/>
  <stop offset=".5" stop-color="{accent}" stop-opacity=".55"/>
  <stop offset=".76" stop-color="{rail_col}" stop-opacity=".35"/>
  <stop offset=".88" stop-color="{rail_col}" stop-opacity="0"/>
  <stop offset="1" stop-color="{rail_col}" stop-opacity="0"/>
 </linearGradient>
 <linearGradient id="pStarG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#FFF2A8"/>
  <stop offset=".5" stop-color="#F7B2D9"/>
  <stop offset="1" stop-color="#8FD4FF"/>
 </linearGradient>
 <linearGradient id="pBlobG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#A8E6FF" stop-opacity=".92"/>
  <stop offset=".5" stop-color="#C9B4FF" stop-opacity=".92"/>
  <stop offset="1" stop-color="#FFC2DC" stop-opacity=".92"/>
 </linearGradient>
 <linearGradient id="sparkRay" gradientUnits="userSpaceOnUse" x1="0" y1="120" x2="0" y2="40">
  <stop offset="0" stop-color="{gold}" stop-opacity="0"/>
  <stop offset=".65" stop-color="{accent}" stop-opacity=".75"/>
  <stop offset="1" stop-color="{paper}" stop-opacity="1"/>
 </linearGradient>
 <path id="curve" d="M0 -44Q32 -28 61 -8" fill="none"/>
 <g id="trim" fill="none">
  <use xlink:href="#curve" stroke="{gold}" stroke-opacity=".52"/>
  <path d="M2 -12Q56 -43 111 -10" stroke="{fg}" stroke-opacity=".36"/>
  <circle cx="110" cy="-10" r="2" fill="{gold}" stroke="none"/>
 </g>
 <image id="sheet" xlink:href="{sprite}" width="1024" height="128"/>
</defs>
<svg x="0" y="100%" width="100%" height="1" overflow="visible">
 <rect x="0" y="-99" width="100%" height="2" rx="1" fill="url(#rail)"/>
</svg>
<svg y="100%" overflow="visible" width="1" height="1">
 <use xlink:href="#trim" transform="translate(0 -12)"/>
</svg>
<svg x="100%" y="100%" overflow="visible" width="1" height="1">
 <use xlink:href="#trim" transform="translate(0 -12) scale(-1 1)"/>
</svg>
<svg x="100%" y="100%" overflow="visible" width="1" height="1">
 <g id="portrait">
  <g id="route">
   <ellipse id="shadow" cx="64" cy="124" rx="34" ry="4" fill="{fg}" opacity=".26"/>
   <g id="fx-dust1" class="fx" shape-rendering="crispEdges">
    <rect x="0" y="0" width="2.5" height="2.5" fill="{gold}"/>
    <rect x="5" y="-2.5" width="2.5" height="2.5" fill="{accent}"/>
   </g>
   <g id="fx-dust2" class="fx" shape-rendering="crispEdges">
    <rect x="0" y="0" width="2.5" height="2.5" fill="{accent}"/>
    <rect x="-5" y="-2.5" width="2.5" height="2.5" fill="{gold}"/>
   </g>
   <g id="fx-burst" class="fx">
    <rect x="16" y="66" width="2" height="54" rx="1" fill="url(#sparkRay)"/>
    <rect x="33.9" y="54" width="2.2" height="66" rx="1.1" fill="url(#sparkRay)"/>
    <rect x="61.7" y="40" width="2.6" height="80" rx="1.3" fill="url(#sparkRay)"/>
    <rect x="89.9" y="56" width="2.2" height="64" rx="1.1" fill="url(#sparkRay)"/>
    <rect x="108" y="70" width="2" height="50" rx="1" fill="url(#sparkRay)"/>
    <circle cx="17" cy="66" r="2.2" fill="{paper}"/>
    <circle cx="35" cy="54" r="2.7" fill="{gold}"/>
    <circle cx="63" cy="40" r="3.2" fill="{paper}"/>
    <circle cx="91" cy="56" r="2.7" fill="{accent}"/>
    <circle cx="109" cy="70" r="2.2" fill="{paper}"/>
    <circle cx="49" cy="80" r="2" fill="{cyan}"/>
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
       <circle cx="7.4" cy="6.2" r="1" fill="{paper}" opacity=".85"/>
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
     <rect x="0" y="6" width="3" height="2" fill="{gold}"/>
     <rect x="2" y="1" width="1.5" height="6" fill="{gold}"/>
     <rect x="3" y="1" width="3" height="1.5" fill="{gold}"/>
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
     <path d="M6 0Q7 5 12 6Q7 7 6 12Q5 7 0 6Q5 5 6 0Z" fill="{gold}" stroke="{ink}" stroke-width=".8"/>
     <circle cx="13" cy="2" r="1.3" fill="{paper}"/>
    </g>
   </g>
   <g id="fx-think" class="fx">
    <g transform="scale(1.3)">
     <rect x="0" y="0" width="26" height="12" rx="4" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width="1"/>
     <circle cx="22" cy="13.5" r="1.6" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width=".9"/>
     <circle id="fx-d1" cx="7" cy="6" r="1.5" fill="{gold}"/>
     <circle id="fx-d2" cx="13" cy="6" r="1.5" fill="{accent}"/>
     <circle id="fx-d3" cx="19" cy="6" r="1.5" fill="{cyan}"/>
    </g>
   </g>
   <g id="fx-idea" class="fx">
    <g transform="scale(1.3)">
     <path d="M7 0Q8.2 5.8 14 7Q8.2 8.2 7 14Q5.8 8.2 0 7Q5.8 5.8 7 0Z" fill="{gold}" stroke="{ink}" stroke-width="1"/>
    </g>
   </g>
   <g id="fx-heart" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.35)">
     <path d="M2 0h2v1h1V0h2v1h1v2H7v1H6v1H5v1H4V5H3V4H2V3H1V1h1z" fill="{blue}"/>
     <rect x="2" y="1" width="1" height="1" fill="{paper}"/>
    </g>
   </g>
   <g id="fx-tea" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="6" width="8" height="6" rx="1" fill="{paper}" stroke="{ink}" stroke-width="1"/>
     <path d="M8 7h2v3H8" fill="none" stroke="{ink}" stroke-width="1"/>
     <rect x="-1" y="12" width="10" height="1.5" fill="{gold}"/>
     <g id="fx-steam">
      <rect x="2" y="1" width="1.2" height="4" fill="{accent}"/>
      <rect x="5" y="0" width="1.2" height="4" fill="{gold}"/>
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
     <path d="M0 0h6v1.2L1.5 5H6v1.2H0V5l4.5-3.8H0z" fill="{gold}"/>
    </g>
   </g>
   <g id="fx-wake" class="fx" shape-rendering="crispEdges">
    <g transform="scale(1.3)">
     <rect x="0" y="0" width="4" height="8" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/>
     <rect x="0" y="10" width="4" height="3.5" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/>
    </g>
   </g>
   <g id="fx-ring" class="fx">
    <g transform="scale(1.3)">
     <ellipse cx="14" cy="10" rx="13" ry="3.8" fill="none" stroke="{gold}" stroke-width="1.6" transform="rotate(-18 14 10)"/>
     <circle cx="14" cy="10" r="6" fill="url(#pStarG)" stroke="{ink}" stroke-width="1"/>
     <circle cx="2" cy="15" r="1.2" fill="{paper}"/>
     <circle cx="26" cy="5" r="1.2" fill="{gold}"/>
     <circle cx="20" cy="16" r="1" fill="{cyan}"/>
    </g>
   </g>
  </g>
 </g>
</svg>
</svg>'''
    out = PLUGIN/cfg['wallpapers']['chatColumn']['src']
    out.write_bytes(svg.encode('ascii'))
    print(out.name, out.stat().st_size, flush=True)

for file in sorted((PLUGIN/'themes').glob('*.json')):
    cfg = json.loads(file.read_text(encoding='utf8'))
    scene(cfg, True)
    scene(cfg, False)
    column(cfg)

