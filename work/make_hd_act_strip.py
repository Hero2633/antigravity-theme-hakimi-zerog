"""从 1344x756 高清原图提取第二行 4 帧原地互动姿势，导出 1024x256（2× Retina）超高清透明精灵表。"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from process_sprites import remove_green_bg, tight_crop

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
RAW_PATH = WORK / 'chibi-sheet-raw.png'
OUT_HD = WORK / 'chibi-act-hd.png'

CELL_SIZE = 256
FOOT_BASELINE_Y = 248


def place_in_hd_cell(crop: np.ndarray, scale: float, baseline_y: int = FOOT_BASELINE_Y, lift_y: int = 0) -> Image.Image:
    ch, cw, _ = crop.shape
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    if nw > CELL_SIZE - 6:
        k = (CELL_SIZE - 6) / nw
        nw = CELL_SIZE - 6
        nh = max(1, int(round(nh * k)))
    if nh > CELL_SIZE - 6:
        k = (CELL_SIZE - 6) / nh
        nh = CELL_SIZE - 6
        nw = max(1, int(round(nw * k)))

    im = Image.fromarray(crop, mode='RGBA').resize((nw, nh), Image.Resampling.LANCZOS)
    # 轻微锐化 RGB 通道（不动 Alpha），确保 2× Retina 下五官与发丝线条极度清晰锐利
    r, g, b, a = im.split()
    rgb = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(radius=0.7, percent=38, threshold=3))
    im = Image.merge('RGBA', (*rgb.split(), a))

    canvas = Image.new('RGBA', (CELL_SIZE, CELL_SIZE), (0, 0, 0, 0))
    arr = np.asarray(im)
    ys, xs = np.where(arr[..., 3] > 60)
    bottom = int(ys.max()) + 1 if len(ys) else nh
    center_x = int(round((xs.min() + xs.max()) / 2.0)) if len(xs) else nw // 2
    ox = max(0, min(CELL_SIZE - nw, int(round(CELL_SIZE / 2.0 - center_x))))
    oy = max(0, min(CELL_SIZE - nh, baseline_y - bottom - lift_y))
    canvas.alpha_composite(im, dest=(ox, oy))
    return canvas


def main() -> None:
    sheet = Image.open(RAW_PATH).convert('RGB')
    sw, sh = sheet.size
    arr = np.asarray(sheet)
    cw, ch = sw // 4, sh // 2

    # 采样站立参考高度（第二行第 0、1 帧：微笑待机、猫爪 Wink）
    act_crops = []
    for col in range(4):
        x0, x1 = col * cw, (col + 1) * cw if col < 3 else sw
        y0, y1 = ch, sh
        cell_rgba = remove_green_bg(arr[y0:y1, x0:x1])
        cropped = tight_crop(cell_rgba, pad=2)
        act_crops.append(cropped)
        print(f'  HD act col={col} tight crop: {cropped.shape[1]}x{cropped.shape[0]}')

    ref_h = float(np.median([act_crops[0].shape[0], act_crops[1].shape[0]]))
    scale = 228.0 / ref_h
    lifts = [0, 0, 0, 12]
    print(f'Median standing h={ref_h:.1f}px -> HD scale={scale:.4f}')

    strip = Image.new('RGBA', (CELL_SIZE * 4, CELL_SIZE), (0, 0, 0, 0))
    for i, (crop, lift) in enumerate(zip(act_crops, lifts)):
        frame = place_in_hd_cell(crop, scale, baseline_y=FOOT_BASELINE_Y, lift_y=lift)
        strip.paste(frame, (i * CELL_SIZE, 0))

    strip.save(OUT_HD, format='PNG', optimize=True)
    print(f'Saved {OUT_HD}: {strip.size}, {OUT_HD.stat().st_size} bytes')


if __name__ == '__main__':
    main()
