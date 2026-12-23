"""从深色极简首页原图中精准提取角色（边缘感知泛洪 + 小洞填补 + 柔滑底边）并合成浅色珍珠流体光影背景。"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
SRC = WORK / 'aura-dark-home-raw.png'
OUT = WORK / 'aura-light-home-raw.png'


def fill_small_holes(mask: np.ndarray, max_area: int = 800) -> np.ndarray:
    """仅填补前景内部的小孔洞（避免误填被背景弧光围成的大面积暗灰背景袋）。"""
    inv = ~mask
    lbl, n = ndi.label(inv)
    if n == 0:
        return mask
    counts = np.bincount(lbl.ravel())
    # 排除与图像四边相连通的背景
    border = (
        set(np.unique(lbl[:, 0]))
        | set(np.unique(lbl[:, -1]))
        | set(np.unique(lbl[0, :]))
        | set(np.unique(lbl[-1, :]))
    )
    border.discard(0)
    out = mask.copy()
    for cid in range(1, n + 1):
        if cid in border:
            continue
        if counts[cid] <= max_area:
            out[lbl == cid] = True
    return out


def extract_character(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """精准提取右侧紫发猫耳角色，返回 (RGB float32, Alpha float32)。"""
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

    # 明确的发丝、猫耳、皮肤、星饰高光等主体像素（冷青灰弧光 r-g < -4 绝不是角色主体）
    not_cyan_arc = (f[:, :, 0] - f[:, :, 1]) >= -4.0
    is_body_core = not_cyan_arc & (
        (sat > 46.0)
        | (lum > 152.0)
        | ((f[:, :, 0] > f[:, :, 2] + 10.0) & (lum > 105.0))
        | ((lum > 112.0) & (f[:, :, 2] > f[:, :, 1] + 20.0))
    )
    # 颈窝发影到胸腹深紫衣服核心保护椭圆，同时保护暖紫暗部特征（R - G >= 5）
    inner_protect = (
        ((((xx - 1095.0) / 96.0) ** 2 + ((yy - 525.0) / 155.0) ** 2) < 1.0)
        | (((f[:, :, 0] - f[:, :, 1]) >= 5.0) & (xx > 960) & (yy > 360) & (yy < 660))
    )

    # 冷青灰背景光晕（R-G < -3）与右侧边缘灰紫光弧背景，以及左侧 x<885 的漂浮弧光残翼
    is_cool_bg = (f[:, :, 0] - f[:, :, 1]) < -3.0
    is_left_wing = (xx < 890) & (sat < 55.0) & (lum < 145.0)
    is_right_arc_bg = (
        (xx > 1255)
        & (yy < 445)
        & (grad < 36.0)
        & (lum < 155.0)
        & (sat < 54.0)
    )

    # 背景暗色像素（包含被弧光围住的左/右两处背景暗袋）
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

    # 先结合梯度阻断的边界泛洪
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

    # 额外直接剥离被弧光围住、面积 >= 180 的暗灰/冷青背景袋
    pocket_lbl, n_p = ndi.label(is_bg_pocket)
    if n_p > 0:
        p_counts = np.bincount(pocket_lbl.ravel())
        p_counts[0] = 0
        big_pockets = np.where(p_counts >= 180)[0]
        ext_bg |= np.isin(pocket_lbl, big_pockets)

    # 右侧上边缘背景光雾直切（不含高饱和发丝）
    ext_bg |= (xx > 1255) & (yy < 450) & (lum < 140.0) & (sat < 52.0)

    fg = ~ext_bg
    # 仅填补内部微孔，不填大背景袋
    fg = fill_small_holes(fg, max_area=350)

    # 保留右侧最大角色连通块
    fg_lbl, n_fg = ndi.label(fg)
    if n_fg > 0:
        counts = np.bincount(fg_lbl.ravel())
        counts[0] = 0
        fg = fg_lbl == int(counts.argmax())

    # 轻度剥离最外侧紧邻背景的 2 轮冷青/低饱和灰边（保护主体与颈窝/衣服核心区）
    for _ in range(2):
        ring = ndi.binary_dilation(~fg, iterations=1) & fg
        peel = ring & (~is_body_core) & (~inner_protect) & (
            is_cool_bg
            | is_right_arc_bg
            | ((lum < 105.0) & (sat < 40.0))
            | ((lum < 155.0) & (sat < 22.0))
        )
        if not np.any(peel):
            break
        fg &= ~peel

    # 清理残余小洞 + 保留主块
    fg = fill_small_holes(fg, max_area=350)
    fg_lbl, n_fg = ndi.label(fg)
    if n_fg > 0:
        counts = np.bincount(fg_lbl.ravel())
        counts[0] = 0
        fg = fg_lbl == int(counts.argmax())

    # 轻微平滑收边，保持发丝清晰无锯齿
    fg_eroded = ndi.binary_erosion(fg, iterations=1)
    fg_safe = fg_eroded | (fg & (sat > 48.0))
    alpha = ndi.gaussian_filter(fg_safe.astype(np.float32), sigma=1.05)
    alpha = np.clip((alpha - 0.12) / 0.84, 0.0, 1.0)

    # 底部平滑纵向淡出（从 y=550 到 y=705，完全连续无折痕）
    bottom_t = np.clip((705.0 - yy.astype(np.float32)) / 155.0, 0.0, 1.0)
    bottom_t = bottom_t * bottom_t * (3.0 - 2.0 * bottom_t)

    # 边缘去暗底溢色（仅基于几何边缘 raw_edge，与 bottom_t 解耦，彻底消除 y=550 水平折痕！）
    raw_alpha = ndi.gaussian_filter(fg_safe.astype(np.float32), sigma=1.05)
    raw_alpha = np.clip((raw_alpha - 0.12) / 0.84, 0.0, 1.0)

    fg_rgb = f.copy()
    a_safe = np.maximum(raw_alpha[:, :, None], 0.25)
    decontam = np.clip((f - bg_ref[None, None, :] * (1.0 - raw_alpha[:, :, None])) / a_safe, 0.0, 255.0)
    pearl_rim = np.array([226.0, 229.0, 242.0], dtype=np.float32)

    # 全连续权重：仅在几何轮廓边缘（raw_alpha < 0.96）柔化暗底溢色
    edge_w = np.clip((0.96 - raw_alpha) / 0.96, 0.0, 1.0)
    dark_w = np.clip((105.0 - lum) / 65.0, 0.0, 1.0)
    mix_rim = np.clip(edge_w * (0.48 + 0.36 * dark_w), 0.0, 0.82)[:, :, None]
    fg_rgb = f * (1.0 - edge_w[:, :, None]) + (decontam * (1.0 - mix_rim) + pearl_rim[None, None, :] * mix_rim) * edge_w[:, :, None]

    # 整体清透浅色调色：平滑抬高暗部亮度，保留自然肤色红润与发丝层次
    norm = fg_rgb / 255.0
    lifted = np.power(np.clip(norm, 0.0, 1.0), 0.84) * 0.93 + 0.06
    tint = np.array([1.015, 0.996, 1.022], dtype=np.float32)
    lifted = np.clip(lifted * tint * 255.0, 0.0, 255.0)
    skin_protect = np.clip((lum - 165.0) / 68.0, 0.0, 1.0)[:, :, None]
    final_rgb = lifted * (1.0 - skin_protect * 0.50) + fg_rgb * (skin_protect * 0.50)

    final_alpha = np.clip(raw_alpha * bottom_t, 0.0, 1.0)
    return np.clip(final_rgb, 0.0, 255.0), final_alpha


def make_pearl_aura_bg(w: int, h: int) -> np.ndarray:
    """生成护眼低眩光的冷灰蓝云雾极简流体光影背景（告别纯白刺眼）。"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    v = yy / h

    base = np.array([229.0, 233.0, 242.0], dtype=np.float32)  # #E5E9F2
    img = np.broadcast_to(base, (h, w, 3)).copy()

    blobs = [
        (0.14, 0.22, 0.34, 0.38, (176.0, 182.0, 236.0), 0.28),
        (0.40, 0.14, 0.32, 0.30, (162.0, 206.0, 240.0), 0.24),
        (0.81, 0.40, 0.28, 0.42, (182.0, 174.0, 238.0), 0.34),
        (0.93, 0.18, 0.25, 0.30, (226.0, 188.0, 222.0), 0.24),
        (0.72, 0.72, 0.28, 0.28, (166.0, 208.0, 240.0), 0.20),
        (0.24, 0.76, 0.34, 0.32, (206.0, 202.0, 236.0), 0.16),
    ]
    for cx, cy, rx, ry, col, strength in blobs:
        d2 = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
        wt = np.exp(-d2 * 1.4) * strength
        c = np.array(col, dtype=np.float32)
        img = img * (1.0 - wt[:, :, None]) + c[None, None, :] * wt[:, :, None]

    soft_hi = np.array([240.0, 243.0, 250.0], dtype=np.float32)
    arc1_y = 0.62 - 0.30 * np.sin((u - 0.42) * 3.1)
    arc1 = np.exp(-((v - arc1_y) / 0.016) ** 2) * np.clip((u - 0.40) / 0.18, 0.0, 1.0)
    arc1_halo = np.exp(-((v - arc1_y) / 0.085) ** 2) * np.clip((u - 0.40) / 0.18, 0.0, 1.0)
    img = img * (1.0 - (arc1_halo * 0.14)[:, :, None]) + np.array([202.0, 206.0, 238.0])[None, None, :] * (arc1_halo * 0.14)[:, :, None]
    img = img * (1.0 - (arc1 * 0.34)[:, :, None]) + soft_hi[None, None, :] * (arc1 * 0.34)[:, :, None]

    arc2_y = 0.36 + 0.22 * np.cos((u - 0.52) * 3.6)
    arc2 = np.exp(-((v - arc2_y) / 0.012) ** 2) * np.clip((u - 0.46) / 0.20, 0.0, 1.0)
    img = img * (1.0 - (arc2 * 0.28)[:, :, None]) + soft_hi[None, None, :] * (arc2 * 0.28)[:, :, None]

    bf = np.clip((v - 0.78) / 0.22, 0.0, 1.0)
    bf = bf * bf * (3.0 - 2.0 * bf) * 0.85
    img = img * (1.0 - bf[:, :, None]) + base[None, None, :] * bf[:, :, None]

    return np.clip(img, 0.0, 255.0)


def main() -> None:
    src_im = Image.open(SRC).convert('RGB')
    arr = np.asarray(src_im)
    h, w, _ = arr.shape
    fg_rgb, alpha = extract_character(arr)
    bg = make_pearl_aura_bg(w, h)

    glow_alpha = ndi.gaussian_filter(alpha, sigma=16.0) * 0.36
    glow_col = np.array([238.0, 241.0, 248.0], dtype=np.float32)
    bg_glowed = bg * (1.0 - glow_alpha[:, :, None]) + glow_col[None, None, :] * glow_alpha[:, :, None]

    comp = bg_glowed * (1.0 - alpha[:, :, None]) + fg_rgb * alpha[:, :, None]
    out_im = Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode='RGB')
    out_im = out_im.filter(ImageFilter.UnsharpMask(radius=0.6, percent=22, threshold=4))
    out_im.save(OUT, format='PNG')
    print(f'Saved: {OUT} ({out_im.size}) fg_coverage={(alpha > 0.5).mean():.3f}')


if __name__ == '__main__':
    main()
