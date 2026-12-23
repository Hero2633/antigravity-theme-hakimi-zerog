"""生成固定在对话窗口最右下角纯净空白区的 Q 版像素 Gemini 娘原地互动 SVG 片段（零遮挡文字、零 transform-box）。"""
import base64
import io
from pathlib import Path

from PIL import Image

WORK = Path(__file__).resolve().parents[1] / 'work'


def sprite_data_uri() -> str:
    strip_im = Image.open(WORK / 'chibi-act-hd.png').convert('RGBA')
    assert strip_im.size == (1024, 256), f'Unexpected HD sprite size: {strip_im.size}'
    stream = io.BytesIO()
    strip_im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    data = stream.getvalue()
    if len(base64.b64encode(data)) > 260 * 1024:
        stream = io.BytesIO()
        strip_im.save(stream, format='WEBP', quality=94, alpha_quality=100, method=6)
        data = stream.getvalue()
    print(f'  HD act WebP raw={len(data)}B b64={len(base64.b64encode(data))}B', flush=True)
    return 'data:image/webp;base64,' + base64.b64encode(data).decode('ascii')


def corner_pet_parts(night: bool) -> tuple[str, str, str]:
    """返回 (css_snippet, defs_snippet, node_snippet)，供 chat.svg 直接挂载于根级最末尾。"""
    sprite = sprite_data_uri()
    if night:
        fg = '#7DA2FF'
        spark = '#F1F3F9'
        ink = '#0E1015'
        accent = '#A78BFA'
        pink = '#F472B6'
        cyan = '#60A5FA'
        blue = '#5464F4'
        paper = '#F1F3F9'
        bub_bg = '#161A24'
        bub_stroke = '#7DA2FF'
        star_stops = ('#F1F3F9', '#7DA2FF', '#A78BFA')
        blob_stops = ('#60A5FA', '#5464F4', '#A78BFA')
        shadow_op = '.26'
    else:
        fg = '#4F56E5'
        spark = '#4F46E5'
        ink = '#1E2942'
        accent = '#4F56E5'
        pink = '#C23B72'
        cyan = '#0E7A6D'
        blue = '#2563EB'
        paper = '#F5F7FC'
        bub_bg = '#EEF1F8'
        bub_stroke = '#6E78C8'
        star_stops = ('#DCE8FF', '#C6B4FF', '#6EE7D8')
        blob_stops = ('#8DE6FF', '#B9A6FF', '#F7B8DE')
        shadow_op = '.20'

    # 64s 原地慢节奏互动循环（4 帧 2× Retina 超高清精灵表，1024x256 -> 以 512x128 渲染于 128x128 框内）
    # 外层 #pet-pos 基于真实 CSS 输入框宽度 768px 自适应对齐右侧空白带正中（适配 100%/125%/150%/200% 全 DPI）
    css = '''#pet-pos{transform:translateX(min(-68px,calc(-25vw + 192px)))}
#pet-scale{transform:translate(-64px,-142px)}
#body{transform-origin:64px 124px;animation:cpBob 64s ease-in-out infinite}
#shadow{transform-origin:64px 124px;animation:cpShadow 64s ease-in-out infinite}
#act-strip{transform:translateX(0px);animation:cpPose 64s step-end infinite}
#pet{transform:translate(86px,34px);animation:cpPetMove 64s ease-in-out infinite}
#pet-bob{animation:cpPetFloat 2.8s ease-in-out infinite}
#pet-star{opacity:1;animation:cpStar 64s step-end infinite}
#pet-blob{opacity:0;animation:cpBlob 64s step-end infinite}
.fx{opacity:0}
#fx-note1{animation:cpNote1 64s ease-out infinite}
#fx-note2{animation:cpNote2 64s ease-out infinite}
#fx-spark{animation:cpSpark 64s ease-in-out infinite}
#fx-think{animation:cpThink 64s ease-in-out infinite}
#fx-d1{animation:cpD1 64s step-end infinite}
#fx-d2{animation:cpD2 64s step-end infinite}
#fx-d3{animation:cpD3 64s step-end infinite}
#fx-idea{animation:cpIdea 64s ease-out infinite}
#fx-heart{animation:cpHeart 64s ease-out infinite}
#fx-burst{animation:cpBurst 64s ease-out infinite}
#fx-tea{animation:cpTea 64s ease-in-out infinite}
#fx-steam{animation:cpSteam 1.8s ease-in-out infinite}
#fx-zzz1{animation:cpZzz1 64s ease-out infinite}
#fx-zzz2{animation:cpZzz2 64s ease-out infinite}
#fx-wake{animation:cpWake 64s ease-out infinite}
@keyframes cpPose{
 0%,12%,24%,36%,58%,62%,72%,82%,100%{transform:translateX(0px)}
 14%{transform:translateX(-128px)}
 37%{transform:translateX(-256px)}
 63%{transform:translateX(-384px)}
}
@keyframes cpBob{
 0%,6%,12%,24%,36%,58%,62%,72%,82%,94%,100%{transform:translateY(0) scale(1,1)}
 8%{transform:translateY(-5px) scale(.98,1.02)}
 10%{transform:translateY(0) scale(1,1)}
 16%{transform:translateY(-3px) scale(1.02,.98)}
 18%{transform:translateY(0) scale(1,1)}
 20%{transform:translateY(-3px) scale(1.01,.99)}
 22%{transform:translateY(0) scale(1,1)}
 37%,57%{transform:translateY(5px) scale(1,1)}
 62.5%{transform:translateY(3px) scale(1.05,.94)}
 63%{transform:translateY(0) scale(.96,1.04)}
 65.5%{transform:translateY(-15px) scale(1,1)}
 68.5%{transform:translateY(-11px) scale(1,1)}
 70.5%{transform:translateY(0) scale(1.05,.95)}
 71.5%{transform:translateY(0) scale(1,1)}
 84%,91.5%{transform:translateY(2px) scale(1,.98)}
 92.6%{transform:translateY(-7px) scale(.98,1.02)}
 93.8%{transform:translateY(0) scale(1,1)}
}
@keyframes cpShadow{
 0%,36%,62%,72%,100%{transform:scaleX(1);opacity:.26}
 37%,57%{transform:scaleX(1.1);opacity:.30}
 62.5%,70.5%{transform:scaleX(1.12);opacity:.32}
 65.5%,68.5%{transform:scaleX(.62);opacity:.12}
 92.6%{transform:scaleX(.82);opacity:.16}
}
@keyframes cpPetMove{
 0%,12%{transform:translate(86px,34px)}
 14%,23%{transform:translate(86px,26px)}
 25%,36%{transform:translate(84px,-4px)}
 37%,57.5%{transform:translate(88px,52px)}
 59%,62.5%{transform:translate(86px,42px)}
 65.5%{transform:translate(88px,10px)}
 69%{transform:translate(86px,22px)}
 72%,100%{transform:translate(86px,34px)}
}
@keyframes cpPetFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes cpStar{0%,36.5%,58.2%,62%,72%,100%{opacity:1}37%,62.5%{opacity:0}}
@keyframes cpBlob{0%,36.5%,58.2%,62%,72%,100%{opacity:0}37%,62.5%{opacity:1}}
@keyframes cpNote1{0%,5%,11.5%,100%{opacity:0;transform:translate(80px,14px)}6.5%{opacity:1;transform:translate(85px,4px)}10.8%{opacity:0;transform:translate(90px,-6px)}}
@keyframes cpNote2{0%,7%,12.5%,100%{opacity:0;transform:translate(18px,16px)}8.5%{opacity:1;transform:translate(24px,6px)}12%{opacity:0;transform:translate(28px,-4px)}}
@keyframes cpSpark{0%,14%,23.5%,100%{opacity:0;transform:translate(82px,10px) scale(.6)}16.5%,20.5%{opacity:1;transform:translate(85px,6px) scale(1.1)}23%{opacity:0;transform:translate(88px,0px) scale(.7)}}
@keyframes cpThink{0%,38%,56.5%,100%{opacity:0;transform:translate(2px,10px) scale(.8)}40%,55%{opacity:1;transform:translate(2px,10px) scale(1)}}
@keyframes cpD1{0%,38%,54%,100%{opacity:0}40.5%{opacity:1}}
@keyframes cpD2{0%,41.5%,54%,100%{opacity:0}42.5%{opacity:1}}
@keyframes cpD3{0%,43.5%,54%,100%{opacity:0}44.5%{opacity:1}}
@keyframes cpIdea{0%,52%,57.2%,100%{opacity:0;transform:translate(8px,8px) scale(.4)}53.5%,55.5%{opacity:1;transform:translate(8px,4px) scale(1.2)}}
@keyframes cpHeart{0%,44%,57.5%,100%{opacity:0;transform:translate(90px,36px) scale(.6)}46%{opacity:1;transform:translate(90px,26px) scale(1.15)}56.5%{opacity:0;transform:translate(90px,14px) scale(.85)}}
@keyframes cpBurst{0%,63%,71.2%,100%{opacity:0;transform:translateY(0) scaleY(.5)}64.5%{opacity:1;transform:translateY(-3px) scaleY(1.05)}68.5%{opacity:.92;transform:translateY(-12px) scaleY(1)}71%{opacity:0;transform:translateY(-15px) scaleY(.75)}}
@keyframes cpTea{0%,83%,92%,100%{opacity:0;transform:translate(2px,72px) scale(.85)}84.5%,90.5%{opacity:1;transform:translate(2px,66px) scale(1)}}
@keyframes cpSteam{0%{opacity:.2;transform:translateY(0)}50%{opacity:.9;transform:translateY(-3.5px)}100%{opacity:0;transform:translateY(-7px)}}
@keyframes cpZzz1{0%,83.5%,92%,100%{opacity:0;transform:translate(80px,14px)}85%{opacity:.95;transform:translate(84px,4px)}91.2%{opacity:0;transform:translate(88px,-6px)}}
@keyframes cpZzz2{0%,85.5%,92.5%,100%{opacity:0;transform:translate(86px,8px)}87%{opacity:.95;transform:translate(89px,-2px)}92%{opacity:0;transform:translate(92px,-10px)}}
@keyframes cpWake{0%,92%,95%,100%{opacity:0;transform:translate(80px,8px) scale(.5)}92.8%,94%{opacity:1;transform:translate(84px,2px) scale(1.15)}}
@media(max-width:960px){#corner-pet{display:none}}'''

    defs = f'''<linearGradient id="pStarG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="{star_stops[0]}"/>
  <stop offset=".5" stop-color="{star_stops[1]}"/>
  <stop offset="1" stop-color="{star_stops[2]}"/>
 </linearGradient>
 <linearGradient id="pBlobG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="{blob_stops[0]}" stop-opacity=".94"/>
  <stop offset=".5" stop-color="{blob_stops[1]}" stop-opacity=".94"/>
  <stop offset="1" stop-color="{blob_stops[2]}" stop-opacity=".94"/>
 </linearGradient>
 <linearGradient id="sparkRay" gradientUnits="userSpaceOnUse" x1="0" y1="120" x2="0" y2="40">
  <stop offset="0" stop-color="{cyan}" stop-opacity="0"/>
  <stop offset=".65" stop-color="{blue}" stop-opacity=".8"/>
  <stop offset="1" stop-color="{paper}" stop-opacity="1"/>
 </linearGradient>
 <image id="sheet" xlink:href="{sprite}" width="512" height="128"/>'''

    node = f'''<svg id="corner-pet" x="100%" y="100%" width="1" height="1" overflow="visible">
 <g id="pet-pos">
 <g id="pet-scale">
  <ellipse id="shadow" cx="64" cy="124" rx="34" ry="4" fill="{fg}" opacity="{shadow_op}"/>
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
   <svg width="128" height="128" overflow="hidden">
    <use id="act-strip" xlink:href="#sheet"/>
   </svg>
  </g>
  <g id="pet">
   <g id="pet-bob">
    <g transform="scale(1.42)">
     <g id="pet-star">
      <path d="M10 0 Q12.2 7.8 20 10 Q12.2 12.2 10 20 Q7.8 12.2 0 10 Q7.8 7.8 10 0 Z" fill="url(#pStarG)" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round"/>
      <circle cx="8" cy="9.6" r="1.1" fill="{ink}"/>
      <circle cx="12" cy="9.6" r="1.1" fill="{ink}"/>
      <circle cx="7.4" cy="6.2" r="1" fill="{paper}" opacity=".9"/>
      <ellipse cx="6.2" cy="11.4" rx="1.2" ry=".7" fill="{pink}" opacity=".78"/>
      <ellipse cx="13.8" cy="11.4" rx="1.2" ry=".7" fill="{pink}" opacity=".78"/>
     </g>
     <g id="pet-blob">
      <path d="M2 14 Q2 5 10 5 Q18 5 18 14 Q18 18 14 17.5 Q10 18.8 6 17.5 Q2 18 2 14 Z" fill="url(#pBlobG)" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round"/>
      <circle cx="7.6" cy="11.2" r="1.1" fill="{ink}"/>
      <circle cx="12.4" cy="11.2" r="1.1" fill="{ink}"/>
      <path d="M9 13 Q10 14 11 13" fill="none" stroke="{ink}" stroke-width=".9" stroke-linecap="round"/>
      <ellipse cx="5.8" cy="12.8" rx="1.2" ry=".7" fill="{pink}" opacity=".78"/>
      <ellipse cx="14.2" cy="12.8" rx="1.2" ry=".7" fill="{pink}" opacity=".78"/>
     </g>
    </g>
   </g>
  </g>
  <g id="fx-note1" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><rect x="0" y="6" width="3" height="2" fill="{cyan}"/><rect x="2" y="1" width="1.5" height="6" fill="{cyan}"/><rect x="3" y="1" width="3" height="1.5" fill="{cyan}"/></g></g>
  <g id="fx-note2" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><rect x="0" y="6" width="3" height="2" fill="{accent}"/><rect x="2" y="1" width="1.5" height="6" fill="{accent}"/><rect x="3" y="1" width="3" height="1.5" fill="{accent}"/></g></g>
  <g id="fx-spark" class="fx"><g transform="scale(1.3)"><path d="M6 0Q7 5 12 6Q7 7 6 12Q5 7 0 6Q5 5 6 0Z" fill="{cyan}" stroke="{ink}" stroke-width=".8"/><circle cx="13" cy="2" r="1.3" fill="{paper}"/></g></g>
  <g id="fx-think" class="fx"><g transform="scale(1.3)"><rect x="0" y="0" width="26" height="12" rx="4" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width="1"/><circle cx="22" cy="13.5" r="1.6" fill="{bub_bg}" stroke="{bub_stroke}" stroke-width=".9"/><circle id="fx-d1" cx="7" cy="6" r="1.5" fill="{cyan}"/><circle id="fx-d2" cx="13" cy="6" r="1.5" fill="{accent}"/><circle id="fx-d3" cx="19" cy="6" r="1.5" fill="{pink}"/></g></g>
  <g id="fx-idea" class="fx"><g transform="scale(1.3)"><path d="M7 0Q8.2 5.8 14 7Q8.2 8.2 7 14Q5.8 8.2 0 7Q5.8 5.8 7 0Z" fill="{spark}" stroke="{ink}" stroke-width="1"/></g></g>
  <g id="fx-heart" class="fx" shape-rendering="crispEdges"><g transform="scale(1.35)"><path d="M2 0h2v1h1V0h2v1h1v2H7v1H6v1H5v1H4V5H3V4H2V3H1V1h1z" fill="{pink}"/><rect x="2" y="1" width="1" height="1" fill="{paper}"/></g></g>
  <g id="fx-tea" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><rect x="0" y="6" width="8" height="6" rx="1" fill="{paper}" stroke="{ink}" stroke-width="1"/><path d="M8 7h2v3H8" fill="none" stroke="{ink}" stroke-width="1"/><rect x="-1" y="12" width="10" height="1.5" fill="{cyan}"/><g id="fx-steam"><rect x="2" y="1" width="1.2" height="4" fill="{accent}"/><rect x="5" y="0" width="1.2" height="4" fill="{cyan}"/></g></g></g>
  <g id="fx-zzz1" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><path d="M0 0h5v1L1 4h4v1H0V4l4-3H0z" fill="{accent}"/></g></g>
  <g id="fx-zzz2" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><path d="M0 0h6v1.2L1.5 5H6v1.2H0V5l4.5-3.8H0z" fill="{cyan}"/></g></g>
  <g id="fx-wake" class="fx" shape-rendering="crispEdges"><g transform="scale(1.3)"><rect x="0" y="0" width="4" height="8" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/><rect x="0" y="10" width="4" height="3.5" rx="1" fill="{pink}" stroke="{ink}" stroke-width=".9"/></g></g>
 </g>
 </g>
</svg>'''
    return css, defs, node
