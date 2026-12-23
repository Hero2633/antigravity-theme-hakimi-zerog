"""处理 4x2 绿幕 Chibi 像素精灵表：洪泛抠图、去绿边、修眼、统一比例并脚底对齐。"""
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
if str(WORK / "lib") not in sys.path:
    sys.path.insert(0, str(WORK / "lib"))

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

RAW_PATH = WORK / "chibi-sheet-raw.png"
OUT_STRIP = WORK / "chibi-strip.png"
SCRATCH_CHECK = WORK / "check-chibi-strip.png"

CELL_SIZE = 128
FOOT_BASELINE_Y = 124  # 脚底统一对齐 y=124（展示尺寸 84x84 时对应 y=81.4 -> 81）


def greenness(rgb: np.ndarray) -> np.ndarray:
    """计算像素相对红蓝通道的绿色突出度（兼容 JPEG 轻微压缩波动）。"""
    r = rgb[..., 0].astype(np.float32)
    g = rgb[..., 1].astype(np.float32)
    b = rgb[..., 2].astype(np.float32)
    return g - np.maximum(r, b)


def remove_green_bg(cell_rgb: np.ndarray) -> np.ndarray:
    """边缘洪泛识别纯绿幕背景，保护内部白色服饰/袜子/笔记本，并做抗绿溢色去边。"""
    h, w, _ = cell_rgb.shape
    gn = greenness(cell_rgb)
    g_ch = cell_rgb[..., 1].astype(np.float32)

    # 强绿幕像素（可直接作为洪泛连通域扩展节点）
    strong_bg = (gn > 42) & (g_ch > 90)
    # 边缘半绿抗锯齿像素（仅当与已识别背景相邻时软化抠除）
    soft_bg = (gn > 18) & (g_ch > 65)

    # 从四条外边界出发做 BFS 洪泛，识别外部连通背景
    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if strong_bg[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if strong_bg[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and strong_bg[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    # 捕捉角色内部被双腿、头发、裙摆围住的封闭纯绿小空洞（需要非常强的纯绿特征，避免误伤）
    inner_holes = (gn > 85) & (g_ch > 140)
    bg = bg | inner_holes

    # 计算 Alpha：背景为 0；紧邻背景的软绿抗锯齿像素按绿突出度平滑过渡
    alpha = np.where(bg, 0.0, 255.0).astype(np.float32)
    near_bg = ndi.binary_dilation(bg, iterations=2) & (~bg)
    fringe = near_bg & soft_bg
    # 绿突出度越接近 70，越透明
    fade = np.clip((gn - 18.0) / 48.0, 0.0, 1.0)
    alpha = np.where(fringe, alpha * (1.0 - fade), alpha)

    # 抗绿溢色去边（Despill）：对前景边缘 3px 抑制残留绿通道溢色
    rgb = cell_rgb.astype(np.float32).copy()
    edge = ndi.binary_dilation(bg, iterations=3) & (~bg)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    max_rb = np.maximum(r, b)
    # 偏深紫描边与白袜都不应含绿色突出，直接钳制到 max(R, B) + 4
    despill_mask = edge & (g > max_rb)
    rgb[..., 1] = np.where(despill_mask, max_rb + np.minimum((g - max_rb) * 0.12, 4.0), g)
    # 更贴近边缘 1px 的极淡绿光环轻微压暗偏冷，融合深紫描边
    edge1 = ndi.binary_dilation(bg, iterations=1) & (~bg) & (gn > 12)
    rgb[..., 0] = np.where(edge1, r * 0.85, rgb[..., 0])
    rgb[..., 1] = np.where(edge1, rgb[..., 1] * 0.80, rgb[..., 1])
    rgb[..., 2] = np.where(edge1, np.minimum(255.0, b * 0.92 + 8.0), rgb[..., 2])

    # 移除极小孤立噪点（面积 < 20 像素的前景连通块）
    fg_mask = alpha > 16
    labeled, num = ndi.label(fg_mask)
    if num > 1:
        sizes = ndi.sum(fg_mask, labeled, range(1, num + 1))
        for idx, sz in enumerate(sizes, start=1):
            if sz < 25:
                alpha[labeled == idx] = 0.0

    out = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    return out


def recolor_right_eye_to_amber(rgba: np.ndarray) -> np.ndarray:
    """精准修复 Row 1 Col 3 右眼（观众右侧眼瞳）的异色瞳，使其从玫红转为琥珀金。"""
    h, w, _ = rgba.shape
    out = rgba.copy()
    # 定位人物右侧眼瞳局部包围盒（按已裁切紧包围盒相对比例）
    ys, xs = np.where(out[..., 3] > 128)
    if len(ys) == 0:
        return out
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    fh = y1 - y0 + 1
    fw = x1 - x0 + 1

    # 右眼大致位于人物垂直 26%-40%、水平 55%-74%（以人物中心略偏右）
    ry0, ry1 = y0 + int(fh * 0.25), y0 + int(fh * 0.40)
    rx0, rx1 = x0 + int(fw * 0.56), x0 + int(fw * 0.76)
    roi = out[ry0:ry1, rx0:rx1].astype(np.float32)
    r, g, b, a = roi[..., 0], roi[..., 1], roi[..., 2], roi[..., 3]

    # 识别高饱和度偏玫红/紫红的瞳孔像素（避免动到浅粉肤色腮红与深紫睫毛）
    magenta_mask = (a > 180) & (r > 130) & (b > 70) & (r - g > 48) & (b - g > 15)
    if magenta_mask.any():
        # 按原亮度映射到参考琥珀金渐变（深琥珀棕 -> 暖橙金 -> 亮柠金高光）
        lum = np.clip((0.299 * r + 0.587 * g + 0.114 * b) / 255.0, 0.0, 1.0)
        new_r = np.clip(185.0 + lum * 135.0, 0, 255)
        new_g = np.clip(65.0 + (lum ** 0.9) * 215.0, 0, 255)
        new_b = np.clip(12.0 + (lum ** 2.2) * 140.0, 0, 255)
        roi[..., 0] = np.where(magenta_mask, new_r, r)
        roi[..., 1] = np.where(magenta_mask, new_g, g)
        roi[..., 2] = np.where(magenta_mask, new_b, b)
        out[ry0:ry1, rx0:rx1] = roi.astype(np.uint8)
        print(f"  Recolored {int(magenta_mask.sum())} right-eye pixels to amber-gold")
    return out


def recolor_left_eye_to_magenta(rgba: np.ndarray) -> np.ndarray:
    """微调帧内偏冷紫的左眼（观众左侧眼瞳）为玫红，保持异色瞳统一。"""
    out = rgba.copy()
    ys, xs = np.where(out[..., 3] > 128)
    if len(ys) == 0:
        return out
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    fh = y1 - y0 + 1
    fw = x1 - x0 + 1
    ry0, ry1 = y0 + int(fh * 0.25), y0 + int(fh * 0.40)
    rx0, rx1 = x0 + int(fw * 0.36), x0 + int(fw * 0.55)
    roi = out[ry0:ry1, rx0:rx1].astype(np.float32)
    r, g, b, a = roi[..., 0], roi[..., 1], roi[..., 2], roi[..., 3]
    violet_mask = (a > 180) & (b > 110) & (b - g > 38) & (r > 70) & (r < 220)
    if violet_mask.any():
        lum = np.clip((0.299 * r + 0.587 * g + 0.114 * b) / 255.0, 0.0, 1.0)
        new_r = np.clip(175.0 + lum * 130.0, 0, 255)
        new_g = np.clip(20.0 + (lum ** 1.7) * 140.0, 0, 255)
        new_b = np.clip(80.0 + (lum ** 1.3) * 120.0, 0, 255)
        roi[..., 0] = np.where(violet_mask, new_r, r)
        roi[..., 1] = np.where(violet_mask, new_g, g)
        roi[..., 2] = np.where(violet_mask, new_b, b)
        out[ry0:ry1, rx0:rx1] = roi.astype(np.uint8)
        print(f"  Recolored {int(violet_mask.sum())} left-eye pixels to magenta-rose")
    return out


def tight_crop(rgba: np.ndarray, pad: int = 2) -> np.ndarray:
    ys, xs = np.where(rgba[..., 3] > 20)
    if len(ys) == 0:
        raise ValueError("Empty sprite cell after chroma key!")
    h, w, _ = rgba.shape
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(h, int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(w, int(xs.max()) + 1 + pad)
    return rgba[y0:y1, x0:x1]


def place_in_cell(crop: np.ndarray, scale: float, baseline_y: int = FOOT_BASELINE_Y, lift_y: int = 0) -> Image.Image:
    ch, cw, _ = crop.shape
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    # 若宽度超出 CELL_SIZE，按宽度微调
    if nw > CELL_SIZE - 2:
        k = (CELL_SIZE - 2) / nw
        nw = CELL_SIZE - 2
        nh = max(1, int(round(nh * k)))
    if nh > CELL_SIZE - 2:
        k = (CELL_SIZE - 2) / nh
        nh = CELL_SIZE - 2
        nw = max(1, int(round(nw * k)))
    # LANCZOS 下采样配合清晰锐度保留像素轮廓
    im = Image.fromarray(crop, mode="RGBA").resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (CELL_SIZE, CELL_SIZE), (0, 0, 0, 0))
    # 根据实际 Alpha 底边对齐 baseline_y
    arr = np.asarray(im)
    ys, xs = np.where(arr[..., 3] > 60)
    bottom = int(ys.max()) + 1 if len(ys) else nh
    center_x = int(round((xs.min() + xs.max()) / 2.0)) if len(xs) else nw // 2
    ox = int(round(CELL_SIZE / 2.0 - center_x))
    ox = max(0, min(CELL_SIZE - nw, ox))
    oy = baseline_y - bottom - lift_y
    oy = max(0, min(CELL_SIZE - nh, oy))
    canvas.alpha_composite(im, dest=(ox, oy))
    return canvas


def main():
    sheet = Image.open(RAW_PATH).convert("RGB")
    sw, sh = sheet.size
    print(f"Loaded raw sheet: {sw} x {sh}")
    arr = np.asarray(sheet)

    cw = sw // 4
    ch = sh // 2

    crops = []
    for row in range(2):
        for col in range(4):
            x0, x1 = col * cw, (col + 1) * cw if col < 3 else sw
            y0, y1 = row * ch, (row + 1) * ch if row < 1 else sh
            cell_rgba = remove_green_bg(arr[y0:y1, x0:x1])
            cropped = tight_crop(cell_rgba, pad=1)
            # 修复 Row 1 Col 3 的右眼为琥珀金
            if row == 0 and col == 2:
                cropped = recolor_right_eye_to_amber(cropped)
            # 微调 Row 1 Col 4 偏紫左眼为玫红（虽作为备用帧，顺手修齐）
            if row == 0 and col == 3:
                cropped = recolor_left_eye_to_magenta(cropped)
            crops.append(cropped)
            print(f"  Cell ({row},{col}) tight crop: {cropped.shape[1]}x{cropped.shape[0]}")

    # 为确保 4 帧向右慢步方向完全一致且步伐自然有弹性：
    # 用帧0(跨步A) -> 帧1(收步B, 微抬1px) -> 帧2(跨步A2, 已修异色瞳) -> 帧1(收步B2, 略低0px)
    # 这样 4 帧全部严格朝右、发卡在右侧、异色瞳完美统一，避免帧3朝微左造成回头穿帮！
    # 同时也把 0..3 的帧4..7（正面待机、猫爪Wink、坐地敲电脑、凌空大跳）全部原样保留。
    walk_crops = [crops[0], crops[1], crops[2], crops[1]]
    walk_lifts = [0, 2, 0, 0]
    act_crops = [crops[4], crops[5], crops[6], crops[7]]
    act_lifts = [0, 0, 0, 6]  # 跳跃帧略微抬离地面

    # 以站立/行走帧有效高度中位数为统一缩放基准，目标高度约 114px（放入 128x128 单元格，映射到 84px 框约 75px 高）
    ref_heights = [c.shape[0] for c in (crops[0], crops[1], crops[2], crops[4], crops[5])]
    med_h = float(np.median(ref_heights))
    scale = 114.0 / med_h
    print(f"Median standing height={med_h:.1f}px -> uniform scale={scale:.4f}")

    strip = Image.new("RGBA", (CELL_SIZE * 8, CELL_SIZE), (0, 0, 0, 0))
    for i, (c, lift) in enumerate(zip(walk_crops + act_crops, walk_lifts + act_lifts)):
        frame = place_in_cell(c, scale, baseline_y=FOOT_BASELINE_Y, lift_y=lift)
        strip.paste(frame, (i * CELL_SIZE, 0))

    strip.save(OUT_STRIP, format="PNG", optimize=True)
    print(f"Saved {OUT_STRIP}: {strip.size}, {OUT_STRIP.stat().st_size} bytes")

    # 生成带棋盘格背景与红线脚底基准线的 2x 放大质检图
    SCRATCH_CHECK.parent.mkdir(parents=True, exist_ok=True)
    zw, zh = strip.width * 2, strip.height * 2
    chk = Image.new("RGB", (zw, zh), (235, 238, 245))
    dr = ImageDraw.Draw(chk)
    tile = 16
    for y in range(0, zh, tile):
        for x in range(0, zw, tile):
            if ((x // tile) + (y // tile)) % 2 == 1:
                dr.rectangle([x, y, x + tile - 1, y + tile - 1], fill=(210, 216, 228))
    # 分格竖线
    for i in range(1, 8):
        dr.line([(i * CELL_SIZE * 2, 0), (i * CELL_SIZE * 2, zh)], fill=(120, 140, 180), width=1)
    # 红色脚底基准线 y=92 (2x -> y=184)
    dr.line([(0, FOOT_BASELINE_Y * 2), (zw, FOOT_BASELINE_Y * 2)], fill=(230, 50, 70), width=2)
    up = strip.resize((zw, zh), Image.Resampling.NEAREST)
    chk.paste(up, (0, 0), up)
    chk.save(SCRATCH_CHECK)
    print(f"Saved check image: {SCRATCH_CHECK}")


if __name__ == "__main__":
    main()
