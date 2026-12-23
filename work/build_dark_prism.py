"""构建全新「黑曜棱镜 · Obsidian Prism」暗色模式全部 SVG 壁纸（绝不改动浅色模式）。"""
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

from corner_pet import corner_pet_parts

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
PLUGIN = ROOT / 'stellar-atelier'
OUTPUTS = ROOT / 'outputs'
SRC_CHAR = WORK / 'aura-dark-home-raw.png'
THEME_JSON = PLUGIN / 'themes' / 'midnight-orbit.json'
SVG_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
LIMIT = 512 * 1024
WIDTH, HEIGHT = 1600, 900


def hex_to_rgb(color: str) -> np.ndarray:
    c = color.lstrip('#')
    return np.array([int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)], dtype=np.float32)


def uri(im: Image.Image, kind: str = 'WEBP', q: int = 86, lossless: bool = False) -> str:
    stream = io.BytesIO()
    if kind == 'WEBP' and lossless:
        im.save(stream, format='WEBP', lossless=True, quality=100, method=6)
    else:
        im.save(stream, format=kind, quality=q, method=6)
    return 'data:image/' + kind.lower() + ';base64,' + base64.b64encode(stream.getvalue()).decode()


def add_fine_grain(arr: np.ndarray, sigma: float = 1.4, seed: int = 777) -> np.ndarray:
    """烘焙极细腻单色微颗粒，消除 8-bit 暗部渐变色带。"""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    return np.clip(arr + noise, 0.0, 255.0)


def fill_small_holes(mask: np.ndarray, max_area: int = 350) -> np.ndarray:
    inv = ~mask
    lbl, n = ndi.label(inv)
    if n == 0:
        return mask
    counts = np.bincount(lbl.ravel())
    border = (
        set(np.unique(lbl[:, 0]))
        | set(np.unique(lbl[:, -1]))
        | set(np.unique(lbl[0, :]))
        | set(np.unique(lbl[-1, :]))
    )
    border.discard(0)
    out = mask.copy()
    for cid in range(1, n + 1):
        if cid not in border and counts[cid] <= max_area:
            out[lbl == cid] = True
    return out


def extract_dark_character(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """复用已验证零瑕疵的角色抠图逻辑，保留深色高质感发色并准备冷冽环境轮廓光。"""
    h, w, _ = arr.shape
    f = arr.astype(np.float32)
    lum = 0.2126 * f[:, :, 0] + 0.7152 * f[:, :, 1] + 0.0722 * f[:, :, 2]
    sat = f.max(axis=2) - f.min(axis=2)
    bg_ref = np.median(f[:180, :420, :].reshape(-1, 3), axis=0)
    dist = np.linalg.norm(f - bg_ref[None, None, :], axis=2)

    grad_sq = np.zeros((h, w), dtype=np.float32)
    for ch in range(3):
        gx = ndi.sobel(f[:, :, ch], axis=1)
        gy = ndi.sobel(f[:, :, ch], axis=0)
        grad_sq += gx * gx + gy * gy
    grad = np.sqrt(grad_sq)

    xx = np.arange(w)[None, :]
    yy = np.arange(h)[:, None]

    not_cyan_arc = (f[:, :, 0] - f[:, :, 1]) >= -4.0
    is_body_core = not_cyan_arc & (
        (sat > 46.0)
        | (lum > 152.0)
        | ((f[:, :, 0] > f[:, :, 2] + 10.0) & (lum > 105.0))
        | ((lum > 112.0) & (f[:, :, 2] > f[:, :, 1] + 20.0))
    )
    inner_protect = (
        ((((xx - 1095.0) / 96.0) ** 2 + ((yy - 525.0) / 155.0) ** 2) < 1.0)
        | (((f[:, :, 0] - f[:, :, 1]) >= 5.0) & (xx > 960) & (yy > 360) & (yy < 660))
    )

    is_cool_bg = (f[:, :, 0] - f[:, :, 1]) < -3.0
    is_left_wing = (xx < 890) & (sat < 55.0) & (lum < 145.0)
    is_right_arc_bg = (
        (xx > 1255) & (yy < 445) & (grad < 36.0) & (lum < 155.0) & (sat < 54.0)
    )

    is_bg_pocket = (
        (~is_body_core)
        & (~inner_protect)
        & (
            is_cool_bg
            | is_left_wing
            | is_right_arc_bg
            | ((lum < 80.0) & (sat < 44.0))
            | ((lum < 132.0) & (sat < 24.0))
            | ((dist < 68.0) & (sat < 40.0))
        )
    )

    passable = ((xx < 790) | ((grad < 48.0) & is_bg_pocket) | (is_bg_pocket & (lum < 58.0)) | is_cool_bg | is_right_arc_bg)
    passable &= (~is_body_core) | (xx < 790)
    passable &= (~inner_protect) | (xx < 790)
    labels, _ = ndi.label(passable)
    border_labels = (
        set(np.unique(labels[:, 0]))
        | set(np.unique(labels[0, :]))
        | set(np.unique(labels[:540, -1]))
        | set(np.unique(labels[-1, :920]))
    )
    border_labels.discard(0)
    ext_bg = np.isin(labels, list(border_labels))

    pocket_lbl, n_p = ndi.label(is_bg_pocket)
    if n_p > 0:
        p_counts = np.bincount(pocket_lbl.ravel())
        p_counts[0] = 0
        big_pockets = np.where(p_counts >= 180)[0]
        ext_bg |= np.isin(pocket_lbl, big_pockets)

    ext_bg |= (xx > 1255) & (yy < 450) & (lum < 140.0) & (sat < 52.0)

    fg = ~ext_bg
    fg = fill_small_holes(fg, max_area=350)
    fg_lbl, n_fg = ndi.label(fg)
    if n_fg > 0:
        counts = np.bincount(fg_lbl.ravel())
        counts[0] = 0
        fg = fg_lbl == int(counts.argmax())

    for _ in range(2):
        ring = ndi.binary_dilation(~fg, iterations=1) & fg
        peel = ring & (~is_body_core) & (~inner_protect) & (
            is_cool_bg | is_right_arc_bg | ((lum < 105.0) & (sat < 40.0)) | ((lum < 155.0) & (sat < 22.0))
        )
        if not np.any(peel):
            break
        fg &= ~peel

    fg = fill_small_holes(fg, max_area=350)
    fg_lbl, n_fg = ndi.label(fg)
    if n_fg > 0:
        counts = np.bincount(fg_lbl.ravel())
        counts[0] = 0
        fg = fg_lbl == int(counts.argmax())

    fg_eroded = ndi.binary_erosion(fg, iterations=1)
    fg_safe = fg_eroded | (fg & (sat > 48.0))
    raw_alpha = ndi.gaussian_filter(fg_safe.astype(np.float32), sigma=1.05)
    raw_alpha = np.clip((raw_alpha - 0.12) / 0.84, 0.0, 1.0)

    # 底部丝滑渐隐融入黑曜石底
    bottom_t = np.clip((715.0 - yy.astype(np.float32)) / 145.0, 0.0, 1.0)
    bottom_t = bottom_t * bottom_t * (3.0 - 2.0 * bottom_t)

    # 轻微锐化通透冷调微调（去除发灰复古紫，让头发更像现代通透冰紫水晶）
    norm = f / 255.0
    crisp = np.power(np.clip(norm, 0.0, 1.0), 0.96)
    cool_tint = np.array([0.96, 1.00, 1.08], dtype=np.float32)
    graded = np.clip(crisp * cool_tint * 255.0, 0.0, 255.0)
    # 保护温暖肤色
    skin_protect = np.clip((lum - 165.0) / 68.0, 0.0, 1.0)[:, :, None]
    final_rgb = graded * (1.0 - skin_protect * 0.65) + f * (skin_protect * 0.65)

    # 在角色面向左侧棱镜光流的外沿打上一层精致的电光冰青轮廓光（Rim Light）
    edge_band = np.clip((raw_alpha - 0.08) * 1.4, 0.0, 1.0) * np.clip((0.92 - raw_alpha) * 2.2, 0.0, 1.0)
    # 额外向左偏移采样形成柔和边缘受光
    shifted = np.zeros_like(raw_alpha)
    shifted[:, 4:] = raw_alpha[:, :-4]
    left_rim = np.clip(raw_alpha - shifted, 0.0, 1.0)
    rim_mask = np.clip(edge_band * 0.45 + left_rim * 1.35, 0.0, 1.0)
    rim_mask = ndi.gaussian_filter(rim_mask, sigma=1.6)
    # 左侧偏向冰透天蓝，右上偏向极光紫
    cyan_col = hex_to_rgb('#60A5FA')
    violet_col = hex_to_rgb('#A78BFA')
    rim_mix = np.clip((yy.astype(np.float32) / h), 0.0, 1.0)[:, :, None]
    rim_color = violet_col * (1.0 - rim_mix) + cyan_col * rim_mix
    final_rgb = np.clip(final_rgb + rim_color * (rim_mask[:, :, None] * 0.58), 0.0, 255.0)

    return final_rgb, np.clip(raw_alpha * bottom_t, 0.0, 1.0)


def make_dot_grid(h: int, w: int, spacing: int = 36, radius: float = 1.25) -> np.ndarray:
    """生成 Linear / Vercel / Raycast 风格的超细腻建筑感微点阵掩膜。"""
    yy = (np.arange(h, dtype=np.float32) % spacing) - (spacing * 0.5)
    xx = (np.arange(w, dtype=np.float32) % spacing) - (spacing * 0.5)
    d2 = yy[:, None] ** 2 + xx[None, :] ** 2
    dots = np.clip(1.0 - np.sqrt(d2) / (radius + 0.65), 0.0, 1.0)
    return dots * dots


def render_soft_beam(
    u: np.ndarray,
    v: np.ndarray,
    origin_u: float,
    origin_v: float,
    angle_rad: float,
    width: float,
    length: float,
    color: np.ndarray,
    gain: float,
    sharp_edge: float = 0.0,
) -> np.ndarray:
    """渲染宽阔柔和的斜向玻璃棱镜光柱（无细白线、无复古波浪）。"""
    du = u - origin_u
    dv = v - origin_v
    ca, sa = np.cos(angle_rad), np.sin(angle_rad)
    along = du * ca + dv * sa
    across = -du * sa + dv * ca

    # 沿光束方向的平滑衰减（起点自然扩散，尾部柔和隐入纯黑）
    t_along = np.clip(along / length, 0.0, 1.0)
    fade_len = np.exp(-((along - length * 0.30) / (length * 0.58)) ** 2) * np.clip((along + 0.18) / 0.24, 0.0, 1.0)
    # 光束宽度随传播距离略微扇形散开
    local_w = width * (0.72 + 0.68 * t_along)
    prof = np.exp(-np.power(np.abs(across / local_w), 2.15))

    val = prof * fade_len * gain
    if sharp_edge > 0.0:
        # 极克制的一侧玻璃切面亮边（非锐白线，而是柔雾折射棱边）
        edge = np.exp(-((across + local_w * 0.55) / (local_w * 0.24)) ** 2) * fade_len * sharp_edge
        val = val + edge
    return color[None, None, :] * val[:, :, None]


def build_dark_home_raster() -> Image.Image:
    """构建 2026 旗舰现代「Linear / Vercel × Liquid Glass」暗色首页底图（1600×900）。"""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    u = xx / WIDTH
    v = yy / HEIGHT

    base = hex_to_rgb('#101422')
    img = np.broadcast_to(base, (HEIGHT, WIDTH, 3)).copy()

    # 高纯度、现代丝绒蓝紫冷冽色板（告别复古荧光青）
    cobalt = hex_to_rgb('#3B52D8')      # 深邃皇家蓝靛
    elec_blue = hex_to_rgb('#5464F4')   # 现代电光蓝靛
    cyan = hex_to_rgb('#60A5FA')        # 冰透天蓝
    mint = hex_to_rgb('#818CF8')        # 柔和靛青
    violet = hex_to_rgb('#7C3AED')      # 纯正极光紫
    indigo = hex_to_rgb('#4F46E5')      # Linear 标志靛蓝
    rose = hex_to_rgb('#A855F7')        # 星云紫点睛

    # 1) 大尺度建筑级光场底座（静态强度收敛，把鲜活的明暗起伏交给根级呼吸氛围灯）
    pools = [
        (0.28, 0.04, 0.42, 0.34, elec_blue, 0.22),   # 顶部中心偏左主聚光
        (0.14, 0.16, 0.30, 0.28, cyan, 0.14),        # 左上高通透冰青光核
        (0.46, 0.08, 0.32, 0.28, indigo, 0.18),      # 中上靛蓝过渡
        (0.76, 0.22, 0.28, 0.34, violet, 0.16),      # 角色后方鲜活电光紫
        (0.86, 0.46, 0.24, 0.30, cyan, 0.10),        # 角色右侧冰青呼应
        (0.56, 0.26, 0.22, 0.20, mint, 0.08),        # 中右翡翠折射高光
        (0.24, 0.32, 0.24, 0.22, rose, 0.05),        # 极克制的一缕玫红棱镜色散
    ]
    for cx, cy, rx, ry, col, strength in pools:
        d2 = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
        wt = np.exp(-d2 * 1.38) * strength
        img += col[None, None, :] * wt[:, :, None]

    # 2) 三道宽阔柔和的斜向玻璃棱镜光束（极柔和基底，配合根级动态呼吸光幕）
    img += render_soft_beam(
        u, v, origin_u=0.06, origin_v=-0.06, angle_rad=0.46,
        width=0.14, length=0.78, color=cyan, gain=0.10, sharp_edge=0.06,
    )
    img += render_soft_beam(
        u, v, origin_u=0.28, origin_v=-0.10, angle_rad=0.58,
        width=0.18, length=0.82, color=cobalt, gain=0.11, sharp_edge=0.04,
    )
    img += render_soft_beam(
        u, v, origin_u=0.50, origin_v=-0.08, angle_rad=0.68,
        width=0.15, length=0.72, color=violet, gain=0.10, sharp_edge=0.05,
    )

    # 3) 仅在光束照亮的左上/中上区域隐现的超细腻微点阵网格（Linear / Vercel 标志性现代质感）
    dots = make_dot_grid(HEIGHT, WIDTH, spacing=34, radius=1.15)
    grid_mask = np.exp(-(((u - 0.30) / 0.34) ** 2 + ((v - 0.22) / 0.28) ** 2))
    grid_mask *= np.clip((0.68 - v) / 0.26, 0.0, 1.0)
    grid_col = hex_to_rgb('#BFDBFE')
    img += grid_col[None, None, :] * (dots * grid_mask * 0.16)[:, :, None]

    # 4) 顶部一道极其现代纤细的聚光天际线微晕（丝绒蓝紫切光）
    horizon = np.exp(-(v / 0.006) ** 2) * np.exp(-((u - 0.38) / 0.34) ** 2)
    horizon_glow = np.exp(-(v / 0.065) ** 2) * np.exp(-((u - 0.38) / 0.36) ** 2)
    img += hex_to_rgb('#7DA2FF')[None, None, :] * (horizon_glow[:, :, None] * 0.22)
    img += hex_to_rgb('#F1F3F9')[None, None, :] * (horizon[:, :, None] * 0.42)

    # 5) 丝滑高光滚降压缩，保留鲜活通透色彩同时暗部保持纯粹深邃黑曜石
    img = 255.0 * (1.0 - np.exp(-np.clip(img, 0.0, 620.0) / 210.0))
    # 轻微增加中间调对比锐利感，绝不发灰
    img = np.clip((img - 6.0) * 1.03, 0.0, 255.0)
    lum_now = (0.2126 * img[:, :, 0] + 0.7152 * img[:, :, 1] + 0.0722 * img[:, :, 2])[:, :, None]
    pure_keep = np.clip((lum_now - 8.0) / 28.0, 0.0, 1.0)
    img = base[None, None, :] * (1.0 - pure_keep) + img * pure_keep

    # 底部平滑沉淀回纯黑曜石 #07080C（与 Antigravity 底部渐隐完美衔接）
    bf = np.clip((v - 0.62) / 0.34, 0.0, 1.0)
    bf = bf * bf * (3.0 - 2.0 * bf) * 0.98
    img = img * (1.0 - bf[:, :, None]) + base[None, None, :] * bf[:, :, None]

    # 6) 叠加右侧精确提取的 Gemini 娘
    char_src = Image.open(SRC_CHAR).convert('RGB')
    char_rgb, char_alpha = extract_dark_character(np.asarray(char_src))
    rgb_im = Image.fromarray(np.clip(char_rgb, 0, 255).astype(np.uint8), mode='RGB').resize(
        (WIDTH, HEIGHT), Image.Resampling.LANCZOS
    )
    a_im = Image.fromarray(np.clip(char_alpha * 255.0, 0, 255).astype(np.uint8), mode='L').resize(
        (WIDTH, HEIGHT), Image.Resampling.LANCZOS
    )
    c_rgb = np.asarray(rgb_im, dtype=np.float32)
    c_a = np.asarray(a_im, dtype=np.float32) / 255.0

    # 角色背后清透电光冰青 + 靛紫光晕（让角色自然融进现代光场）
    halo = ndi.gaussian_filter(c_a, sigma=30.0)
    halo_col = cyan[None, None, :] * 0.36 + indigo[None, None, :] * 0.44 + violet[None, None, :] * 0.20
    img = np.clip(img + halo_col * (halo[:, :, None] * 0.36), 0.0, 255.0)
    img = img * (1.0 - c_a[:, :, None]) + c_rgb * c_a[:, :, None]

    # 烘焙极细单色微颗粒消除 8-bit 渐变色带
    img = add_fine_grain(img, sigma=1.35, seed=2101)
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode='RGB')
    out.save(OUTPUTS / 'Midnight-Orbit.jpg', format='JPEG', quality=95, subsampling=0)
    out.save(WORK / 'prism-dark-home-preview.png', format='PNG')
    return out


def build_dark_chat_raster() -> Image.Image:
    """构建 2026 旗舰现代极简暗色对话背景（1600×900）：纯净碳黑阅读区 + 四角高级光场与微点阵。"""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    u = xx / WIDTH
    v = yy / HEIGHT

    base = hex_to_rgb('#101422')
    img = np.broadcast_to(base, (HEIGHT, WIDTH, 3)).copy()

    cobalt = hex_to_rgb('#3B52D8')
    cyan = hex_to_rgb('#60A5FA')
    indigo = hex_to_rgb('#5464F4')
    violet = hex_to_rgb('#7C3AED')

    center_d2 = ((u - 0.5) / 0.30) ** 2 + ((v - 0.50) / 0.42) ** 2
    guard = np.clip(0.10 + 0.90 * np.sqrt(np.clip(center_d2, 0.0, 1.0)), 0.0, 1.0)

    # 极淡静态底晕，把清晰明暗呼吸感完全交给根级百分比 Ambilight 呼吸灯层
    blobs = [
        (0.06, 0.10, 0.32, 0.34, cobalt, 0.16),
        (0.18, 0.04, 0.24, 0.22, cyan, 0.10),
        (0.94, 0.12, 0.32, 0.34, violet, 0.14),
        (0.84, 0.04, 0.22, 0.22, cyan, 0.10),
        (0.06, 0.92, 0.30, 0.28, indigo, 0.12),
        (0.94, 0.90, 0.30, 0.28, cobalt, 0.12),
    ]
    for cx, cy, rx, ry, col, strength in blobs:
        d2 = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
        wt = np.exp(-d2 * 1.48) * strength * guard
        img += col[None, None, :] * wt[:, :, None]

    # 边缘外侧超淡微点阵（中心阅读区几乎为零干扰）
    dots = make_dot_grid(HEIGHT, WIDTH, spacing=36, radius=1.05)
    edge_dot_mask = np.clip((np.abs(u - 0.5) - 0.24) / 0.24, 0.0, 1.0) * 0.12
    img += hex_to_rgb('#94A3B8')[None, None, :] * (dots * edge_dot_mask)[:, :, None]

    # 顶部极克制的玻璃聚光边缘（现代电光蓝靛）
    top_glow = np.exp(-(v / 0.09) ** 2) * np.exp(-((u - 0.5) / 0.45) ** 2) * 0.14
    img += hex_to_rgb('#5464F4')[None, None, :] * top_glow[:, :, None]

    img = 255.0 * (1.0 - np.exp(-np.clip(img, 0.0, 500.0) / 225.0))
    img = np.clip(img, 0.0, 255.0)
    img = add_fine_grain(img, sigma=1.40, seed=2102)
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode='RGB')
    out.save(WORK / 'prism-dark-chat-preview.png', format='PNG')
    return out


def build_dark_home_svg(im: Image.Image) -> None:
    path = PLUGIN / 'assets' / 'midnight-orbit-home.svg'
    # 全部呼吸灯直接置于根级 <svg> 百分比坐标系（脱离 <defs>/<use> 与 slice 裁切），
    # 纯 opacity 双层相位差呼吸（零 transform-box、零 filter、零 mix-blend-mode），任何窗口比例 100% 清晰可见。
    css = '''<style>
@keyframes brTopCore{0%,100%{opacity:.06}50%{opacity:.95}}
@keyframes brTopHalo{0%,100%{opacity:.04}50%{opacity:1}}
@keyframes brLeft{0%,100%{opacity:.04}50%{opacity:1}}
@keyframes brMid{0%,100%{opacity:.05}50%{opacity:1}}
@keyframes brRight{0%,100%{opacity:.04}50%{opacity:.95}}
.br-top-core{animation:brTopCore 4.4s ease-in-out infinite;will-change:opacity}
.br-top-halo{animation:brTopHalo 4.4s ease-in-out -.55s infinite;will-change:opacity}
.br-left{animation:brLeft 5.4s ease-in-out -1.4s infinite;will-change:opacity}
.br-mid{animation:brMid 6.4s ease-in-out -3.0s infinite;will-change:opacity}
.br-right{animation:brRight 5.8s ease-in-out -2.2s infinite;will-change:opacity}
#banner{display:none}
@media(max-aspect-ratio:5/4){#wide{display:none}#banner{display:inline}}
@media(min-aspect-ratio:2/1){#wide{transform:translateY(-6%)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.br-top-core,.br-top-halo,.br-left,.br-mid,.br-right{opacity:.45}}
</style>'''
    for q in [88, 84, 80, 76, 72, 68, 64]:
        data = uri(im, q=q)
        svg = f'''{SVG_HEAD} width="100%" height="100%">
{css}
<defs>
 <linearGradient id="dissolve" x1="0" x2="0" y1="0" y2="1">
  <stop offset=".68" stop-color="white"/><stop offset="1" stop-color="black"/>
 </linearGradient>
 <mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="900"><rect width="1600" height="900" fill="url(#dissolve)"/></mask>
 <linearGradient id="topLine" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#5464F4" stop-opacity="0"/><stop offset="28%" stop-color="#60A5FA" stop-opacity=".95"/><stop offset="56%" stop-color="#8B5CF6" stop-opacity=".92"/><stop offset="86%" stop-color="#A855F7" stop-opacity=".68"/><stop offset="100%" stop-color="#A855F7" stop-opacity="0"/></linearGradient>
 <radialGradient id="topHalo" cx="50%" cy="0%" r="55%"><stop offset="0%" stop-color="#5464F4" stop-opacity=".58"/><stop offset="48%" stop-color="#4F46E5" stop-opacity=".26"/><stop offset="100%" stop-color="#4F46E5" stop-opacity="0"/></radialGradient>
 <radialGradient id="leftG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#5464F4" stop-opacity=".52"/><stop offset="50%" stop-color="#3B52D8" stop-opacity=".22"/><stop offset="100%" stop-color="#3B52D8" stop-opacity="0"/></radialGradient>
 <radialGradient id="midG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#8B5CF6" stop-opacity=".52"/><stop offset="50%" stop-color="#5464F4" stop-opacity=".20"/><stop offset="100%" stop-color="#5464F4" stop-opacity="0"/></radialGradient>
 <radialGradient id="rightG" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#60A5FA" stop-opacity=".42"/><stop offset="52%" stop-color="#8B5CF6" stop-opacity=".16"/><stop offset="100%" stop-color="#8B5CF6" stop-opacity="0"/></radialGradient>
 <g id="art">
  <image width="1600" height="900" xlink:href="{data}"/>
 </g>
</defs>
<rect width="100%" height="100%" fill="#101422"/>
<svg id="wide" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMaxYMin slice">
 <use xlink:href="#art"/>
</svg>
<svg id="banner" width="100%" height="100%" viewBox="160 0 1440 900" preserveAspectRatio="xMaxYMin meet">
 <use xlink:href="#art" mask="url(#edge)"/>
</svg>
<ellipse class="br-left" cx="18%" cy="22%" rx="46%" ry="40%" fill="url(#leftG)"/>
<ellipse class="br-mid" cx="62%" cy="18%" rx="48%" ry="42%" fill="url(#midG)"/>
<ellipse class="br-right" cx="92%" cy="32%" rx="34%" ry="44%" fill="url(#rightG)"/>
<ellipse class="br-top-halo" cx="42%" cy="0%" rx="68%" ry="38%" fill="url(#topHalo)"/>
<rect class="br-top-core" x="0" y="0" width="100%" height="3" fill="url(#topLine)"/>
</svg>'''
        encoded = svg.encode('utf-8')
        if len(encoded) < LIMIT - 2048:
            path.write_bytes(encoded)
            print(f'{path.name} q={q} size={len(encoded)}B ({len(encoded)/1024:.1f} KiB)')
            return
    raise ValueError('midnight-orbit-home.svg exceeds size limit')


def build_dark_chat_svg(im: Image.Image) -> None:
    path = PLUGIN / 'assets' / 'midnight-orbit-chat.svg'
    pet_css, pet_defs, pet_node = corner_pet_parts(night=True)
    css = f'''<style>
@keyframes brTop{{0%,100%{{opacity:.04}}50%{{opacity:1}}}}
@keyframes brLine{{0%,100%{{opacity:.06}}50%{{opacity:.94}}}}
@keyframes brL{{0%,100%{{opacity:.04}}50%{{opacity:1}}}}
@keyframes brR{{0%,100%{{opacity:.04}}50%{{opacity:1}}}}
@keyframes brB{{0%,100%{{opacity:.04}}50%{{opacity:.92}}}}
.br-top{{animation:brTop 4.8s ease-in-out -.55s infinite;will-change:opacity}}
.br-line{{animation:brLine 4.8s ease-in-out infinite;will-change:opacity}}
.br-l{{animation:brL 5.8s ease-in-out -1.6s infinite;will-change:opacity}}
.br-r{{animation:brR 6.4s ease-in-out -3.2s infinite;will-change:opacity}}
.br-b{{animation:brB 7.0s ease-in-out -4.5s infinite;will-change:opacity}}
{pet_css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.br-top,.br-line,.br-l,.br-r,.br-b{{opacity:.45}}.fx{{display:none}}}}
</style>'''
    for q in [88, 84, 78, 72]:
        data = uri(im, q=q)
        svg = f'''{SVG_HEAD} width="100%" height="100%">
{css}
<defs>
 <linearGradient id="cLine" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#5464F4" stop-opacity="0"/><stop offset="30%" stop-color="#60A5FA" stop-opacity=".95"/><stop offset="70%" stop-color="#8B5CF6" stop-opacity=".92"/><stop offset="100%" stop-color="#8B5CF6" stop-opacity="0"/></linearGradient>
 <radialGradient id="cTop" cx="50%" cy="0%" r="55%"><stop offset="0%" stop-color="#5464F4" stop-opacity=".48"/><stop offset="50%" stop-color="#4F46E5" stop-opacity=".20"/><stop offset="100%" stop-color="#4F46E5" stop-opacity="0"/></radialGradient>
 <radialGradient id="cL" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#5464F4" stop-opacity=".48"/><stop offset="50%" stop-color="#3B52D8" stop-opacity=".18"/><stop offset="100%" stop-color="#3B52D8" stop-opacity="0"/></radialGradient>
 <radialGradient id="cR" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#8B5CF6" stop-opacity=".46"/><stop offset="50%" stop-color="#4F46E5" stop-opacity=".18"/><stop offset="100%" stop-color="#4F46E5" stop-opacity="0"/></radialGradient>
 <radialGradient id="cBL" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#4F46E5" stop-opacity=".40"/><stop offset="52%" stop-color="#3B52D8" stop-opacity=".14"/><stop offset="100%" stop-color="#3B52D8" stop-opacity="0"/></radialGradient>
 <radialGradient id="cBR" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#60A5FA" stop-opacity=".40"/><stop offset="52%" stop-color="#5464F4" stop-opacity=".14"/><stop offset="100%" stop-color="#5464F4" stop-opacity="0"/></radialGradient>
 {pet_defs}
</defs>
<rect width="100%" height="100%" fill="#101422"/>
<svg width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
 <image width="1600" height="900" xlink:href="{data}"/>
</svg>
<ellipse class="br-l" cx="0%" cy="34%" rx="34%" ry="48%" fill="url(#cL)"/>
<ellipse class="br-r" cx="100%" cy="28%" rx="34%" ry="48%" fill="url(#cR)"/>
<ellipse class="br-b" cx="8%" cy="96%" rx="34%" ry="30%" fill="url(#cBL)"/>
<ellipse class="br-b" cx="92%" cy="96%" rx="34%" ry="30%" fill="url(#cBR)"/>
<ellipse class="br-top" cx="50%" cy="0%" rx="72%" ry="24%" fill="url(#cTop)"/>
<rect class="br-line" x="0" y="0" width="100%" height="2.5" fill="url(#cLine)"/>
{pet_node}
</svg>'''
        encoded = svg.encode('utf-8')
        if len(encoded) < LIMIT - 2048:
            path.write_bytes(encoded)
            print(f'{path.name} q={q} size={len(encoded)}B ({len(encoded)/1024:.1f} KiB)')
            return
    raise ValueError('midnight-orbit-chat.svg exceeds size limit')


def build_dark_column_svg() -> None:
    """将暗色 chatColumn 前景全面升级为黑曜棱镜电光冰青/钴蓝/激光粉冷冽配色。"""
    src_col = PLUGIN / 'assets' / 'midnight-orbit-chatColumn.svg'
    strip_im = Image.open(WORK / 'chibi-strip.png').convert('RGBA')
    assert strip_im.size == (1024, 128)
    sprite = uri(strip_im, kind='WEBP', lossless=True)

    fg = '#38E8FF'
    spark = '#F8FAFC'
    ink = '#090B12'
    accent = '#8B7CFF'
    pink = '#FF72A6'
    cyan = '#38E8FF'
    blue = '#60A5FA'
    paper = '#F8FAFC'
    bub_bg = '#101420'
    bub_stroke = '#38E8FF'
    rail_a = '#38E8FF'
    rail_b = '#8B7CFF'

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
 0%,14%,64%,71%,100%{{transform:scaleX(1);opacity:.26}}
 40%,52.4%{{transform:scaleX(1.1);opacity:.30}}
 64.8%,70.2%{{transform:scaleX(1.12);opacity:.32}}
 67.4%,69.2%{{transform:scaleX(.62);opacity:.12}}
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
 7%,29%,57%,77%{{opacity:.74;transform:translate(22px,108px)}}
 10.5%,32.5%,60.5%,80.5%{{opacity:0;transform:translate(12px,100px)}}
}}
@keyframes stepDust2{{
 0%,4.2%,14%,26.2%,39%,54.2%,64%,74.2%,87%,100%{{opacity:0;transform:translate(92px,118px)}}
 9.5%,33%,59.5%,82%{{opacity:.7;transform:translate(102px,108px)}}
 13%,36.5%,63%,85.5%{{opacity:0;transform:translate(112px,100px)}}
}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.fx{{display:none}}}}
</style>
<defs>
 <linearGradient id="rail" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{rail_a}" stop-opacity="0"/>
  <stop offset=".16" stop-color="{rail_a}" stop-opacity="0"/>
  <stop offset=".36" stop-color="{rail_a}" stop-opacity=".46"/>
  <stop offset=".5" stop-color="#F8FAFC" stop-opacity=".62"/>
  <stop offset=".64" stop-color="{rail_b}" stop-opacity=".46"/>
  <stop offset=".84" stop-color="{rail_b}" stop-opacity="0"/>
  <stop offset="1" stop-color="{rail_b}" stop-opacity="0"/>
 </linearGradient>
 <linearGradient id="pStarG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#F8FAFC"/>
  <stop offset=".5" stop-color="#38E8FF"/>
  <stop offset="1" stop-color="#8B7CFF"/>
 </linearGradient>
 <linearGradient id="pBlobG" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="#38E8FF" stop-opacity=".94"/>
  <stop offset=".5" stop-color="#60A5FA" stop-opacity=".94"/>
  <stop offset="1" stop-color="#A78BFA" stop-opacity=".94"/>
 </linearGradient>
 <linearGradient id="sparkRay" gradientUnits="userSpaceOnUse" x1="0" y1="120" x2="0" y2="40">
  <stop offset="0" stop-color="{cyan}" stop-opacity="0"/>
  <stop offset=".65" stop-color="{blue}" stop-opacity=".8"/>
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
   <ellipse id="shadow" cx="64" cy="124" rx="34" ry="4" fill="{fg}" opacity=".24"/>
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
     <rect x="-1" y="12" width="10" height="1.5" fill="{cyan}"/>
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
    src_col.write_bytes(svg.encode('ascii'))
    print(f'{src_col.name} size={src_col.stat().st_size}B ({src_col.stat().st_size/1024:.1f} KiB)')


def main() -> None:
    home_im = build_dark_home_raster()
    chat_im = build_dark_chat_raster()
    build_dark_home_svg(home_im)
    build_dark_chat_svg(chat_im)


if __name__ == '__main__':
    main()
