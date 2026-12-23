"""重建护眼低眩光浅色模式（morning-mist · #E5E9F2）首页与对话 SVG 壁纸（绝不改动暗色模式）。"""
from pathlib import Path

from build_themes import add_fine_grain, build_chat_raster, build_home_raster, uri
from corner_pet import corner_pet_parts

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'stellar-atelier' / 'assets'
SVG_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
BG_LIGHT = '#E5E9F2'


def upgrade_light_home() -> None:
    path = ASSETS / 'morning-mist-home.svg'
    # 从刚刚降亮质检过的 work/aura-light-home-raw.png 缩放并柔和融合至 #E5E9F2，同步更新 outputs/Morning-Mist.jpg
    im = build_home_raster(night=False, bg_hex=BG_LIGHT)
    data = uri(im, q=86)
    svg = f'''{SVG_HEAD} width="100%" height="100%">
<style>
@keyframes brTopCore{{0%,100%{{opacity:.06}}50%{{opacity:.90}}}}
@keyframes brTopHalo{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brLeft{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brMid{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brLow{{0%,100%{{opacity:.05}}50%{{opacity:.94}}}}
.br-top-core{{animation:brTopCore 4.6s ease-in-out infinite;will-change:opacity}}
.br-top-halo{{animation:brTopHalo 4.6s ease-in-out -.55s infinite;will-change:opacity}}
.br-left{{animation:brLeft 5.6s ease-in-out -1.5s infinite;will-change:opacity}}
.br-mid{{animation:brMid 6.6s ease-in-out -3.1s infinite;will-change:opacity}}
.br-low{{animation:brLow 6.2s ease-in-out -2.2s infinite;will-change:opacity}}
#banner{{display:none}}
@media(max-aspect-ratio:5/4){{#wide{{display:none}}#banner{{display:inline}}}}
@media(min-aspect-ratio:2/1){{#wide{{transform:translateY(-6%)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.br-top-core,.br-top-halo,.br-left,.br-mid,.br-low{{opacity:.45}}}}
</style>
<defs>
 <linearGradient id="dissolve" x1="0" x2="0" y1="0" y2="1">
  <stop offset=".68" stop-color="white"/><stop offset="1" stop-color="black"/>
 </linearGradient>
 <mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="900"><rect width="1600" height="900" fill="url(#dissolve)"/></mask>
 <linearGradient id="topLine" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#4F56E5" stop-opacity="0"/><stop offset="30%" stop-color="#4F56E5" stop-opacity=".78"/><stop offset="68%" stop-color="#3B82F6" stop-opacity=".74"/><stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/></linearGradient>
 <radialGradient id="topHalo" cx="50%" cy="0%" r="55%"><stop offset="0%" stop-color="#4F56E5" stop-opacity=".36"/><stop offset="50%" stop-color="#3B82F6" stop-opacity=".16"/><stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/></radialGradient>
 <radialGradient id="leftG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#4F56E5" stop-opacity=".34"/><stop offset="52%" stop-color="#A5B4FC" stop-opacity=".14"/><stop offset="100%" stop-color="#A5B4FC" stop-opacity="0"/></radialGradient>
 <radialGradient id="midG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#3B82F6" stop-opacity=".30"/><stop offset="52%" stop-color="#BFDBFE" stop-opacity=".12"/><stop offset="100%" stop-color="#BFDBFE" stop-opacity="0"/></radialGradient>
 <radialGradient id="lowG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#7C6CF5" stop-opacity=".26"/><stop offset="52%" stop-color="#C4B5FD" stop-opacity=".10"/><stop offset="100%" stop-color="#C4B5FD" stop-opacity="0"/></radialGradient>
 <g id="art">
  <image width="1600" height="900" xlink:href="{data}"/>
 </g>
</defs>
<rect width="100%" height="100%" fill="{BG_LIGHT}"/>
<svg id="wide" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMaxYMin slice">
 <use xlink:href="#art"/>
</svg>
<svg id="banner" width="100%" height="100%" viewBox="160 0 1440 900" preserveAspectRatio="xMaxYMin meet">
 <use xlink:href="#art" mask="url(#edge)"/>
</svg>
<ellipse class="br-left" cx="20%" cy="24%" rx="46%" ry="42%" fill="url(#leftG)"/>
<ellipse class="br-mid" cx="58%" cy="18%" rx="44%" ry="38%" fill="url(#midG)"/>
<ellipse class="br-low" cx="26%" cy="56%" rx="42%" ry="34%" fill="url(#lowG)"/>
<ellipse class="br-top-halo" cx="44%" cy="0%" rx="66%" ry="34%" fill="url(#topHalo)"/>
<rect class="br-top-core" x="0" y="0" width="100%" height="2.5" fill="url(#topLine)"/>
</svg>'''
    path.write_bytes(svg.encode('utf-8'))
    print(f'{path.name} size={path.stat().st_size}B ({path.stat().st_size/1024:.1f} KiB)')


def upgrade_light_chat() -> None:
    path = ASSETS / 'morning-mist-chat.svg'
    chat_im = build_chat_raster(night=False, bg_hex=BG_LIGHT)
    data = uri(chat_im, q=88)
    pet_css, pet_defs, pet_node = corner_pet_parts(night=False)
    svg = f'''{SVG_HEAD} width="100%" height="100%">
<style>
@keyframes brTop{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brLine{{0%,100%{{opacity:.06}}50%{{opacity:.88}}}}
@keyframes brL{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brR{{0%,100%{{opacity:.05}}50%{{opacity:1}}}}
@keyframes brB{{0%,100%{{opacity:.05}}50%{{opacity:.90}}}}
.br-top{{animation:brTop 5.0s ease-in-out -.55s infinite;will-change:opacity}}
.br-line{{animation:brLine 5.0s ease-in-out infinite;will-change:opacity}}
.br-l{{animation:brL 6.0s ease-in-out -1.7s infinite;will-change:opacity}}
.br-r{{animation:brR 6.6s ease-in-out -3.3s infinite;will-change:opacity}}
.br-b{{animation:brB 7.2s ease-in-out -4.6s infinite;will-change:opacity}}
{pet_css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.br-top,.br-line,.br-l,.br-r,.br-b{{opacity:.45}}.fx{{display:none}}}}
</style>
<defs>
 <linearGradient id="cLine" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#4F56E5" stop-opacity="0"/><stop offset="30%" stop-color="#4F56E5" stop-opacity=".76"/><stop offset="70%" stop-color="#3B82F6" stop-opacity=".72"/><stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/></linearGradient>
 <radialGradient id="cTop" cx="50%" cy="0%" r="55%"><stop offset="0%" stop-color="#4F56E5" stop-opacity=".30"/><stop offset="52%" stop-color="#3B82F6" stop-opacity=".12"/><stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/></radialGradient>
 <radialGradient id="cL" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#4F56E5" stop-opacity=".32"/><stop offset="52%" stop-color="#A5B4FC" stop-opacity=".12"/><stop offset="100%" stop-color="#A5B4FC" stop-opacity="0"/></radialGradient>
 <radialGradient id="cR" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#3B82F6" stop-opacity=".30"/><stop offset="52%" stop-color="#BFDBFE" stop-opacity=".11"/><stop offset="100%" stop-color="#BFDBFE" stop-opacity="0"/></radialGradient>
 <radialGradient id="cBL" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#8B5CF6" stop-opacity=".26"/><stop offset="52%" stop-color="#C4B5FD" stop-opacity=".09"/><stop offset="100%" stop-color="#C4B5FD" stop-opacity="0"/></radialGradient>
 <radialGradient id="cBR" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#3B82F6" stop-opacity=".26"/><stop offset="52%" stop-color="#BFDBFE" stop-opacity=".09"/><stop offset="100%" stop-color="#BFDBFE" stop-opacity="0"/></radialGradient>
 {pet_defs}
</defs>
<rect width="100%" height="100%" fill="{BG_LIGHT}"/>
<svg width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
 <image width="1600" height="900" xlink:href="{data}"/>
</svg>
<ellipse class="br-l" cx="0%" cy="32%" rx="32%" ry="46%" fill="url(#cL)"/>
<ellipse class="br-r" cx="100%" cy="30%" rx="32%" ry="46%" fill="url(#cR)"/>
<ellipse class="br-b" cx="10%" cy="96%" rx="34%" ry="30%" fill="url(#cBL)"/>
<ellipse class="br-b" cx="90%" cy="96%" rx="34%" ry="30%" fill="url(#cBR)"/>
<ellipse class="br-top" cx="50%" cy="0%" rx="70%" ry="22%" fill="url(#cTop)"/>
<rect class="br-line" x="0" y="0" width="100%" height="2.5" fill="url(#cLine)"/>
{pet_node}
</svg>'''
    path.write_bytes(svg.encode('utf-8'))
    print(f'{path.name} size={path.stat().st_size}B ({path.stat().st_size/1024:.1f} KiB)')


if __name__ == '__main__':
    upgrade_light_home()
    upgrade_light_chat()
