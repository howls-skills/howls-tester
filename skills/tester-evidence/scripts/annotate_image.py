"""Khoanh đỏ + ghi chú đỏ lên ảnh đã chụp sẵn (dùng khi không chụp bằng overlay trình duyệt được).

Ví dụ:
  python annotate_image.py in.png out.png \
      --mark "120,340,400,36|Lỗi: cho phép nhập 300 ký tự — Mong đợi: tối đa 255" \
      --mark "900,80,320,50|Lỗi: toast báo thành công dù dữ liệu sai"
Mỗi --mark = "x,y,rộng,cao|ghi chú" (px trên ảnh). Ghi out.png trùng in.png để ghi đè.
"""
import argparse

from PIL import Image, ImageDraw, ImageFont

RED = (224, 0, 0)
FONT_PATHS = [  # font có dấu tiếng Việt: Windows, macOS, Linux
    "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Unicode.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, font, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=font) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--mark", action="append", required=True, help='"x,y,w,h|ghi chú"')
    ap.add_argument("--pad", type=int, default=6)
    ap.add_argument("--font-size", type=int, default=16)
    args = ap.parse_args()

    img = Image.open(args.input).convert("RGB")
    W, H = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    font = load_font(args.font_size)
    numbered = len(args.mark) > 1
    placed = []

    for i, m in enumerate(args.mark, 1):
        coords, _, note = m.partition("|")
        x, y, w, h = (int(float(v)) for v in coords.split(","))
        x0, y0, x1, y1 = x - args.pad, y - args.pad, x + w + args.pad, y + h + args.pad
        draw.rounded_rectangle([x0, y0, x1, y1], radius=4, outline=RED, width=3)
        if not note.strip():
            continue

        text = (f"({i}) " if numbered else "") + note.strip()
        lines = wrap(draw, text, font, min(460, W - 40))
        lh = int(args.font_size * 1.35)
        tw = int(max(draw.textlength(l, font=font) for l in lines)) + 16
        th = lh * len(lines) + 8

        left = max(10, min(x0, W - tw - 10))
        top = y1 + 6
        if top + th > H - 6:
            top = y0 - th - 6
        if top < 6:
            top, left = max(6, y0), min(x1 + 8, W - tw - 10)
        for p in placed:
            if overlaps((left, top, left + tw, top + th), p):
                top = p[3] + 4
        placed.append((left, top, left + tw, top + th))

        draw.rounded_rectangle([left, top, left + tw, top + th], radius=4,
                               fill=(255, 255, 255, 242), outline=RED, width=2)
        for j, l in enumerate(lines):
            draw.text((left + 8, top + 4 + j * lh), l, font=font, fill=RED)

    img.save(args.output)
    print("Saved:", args.output)


if __name__ == "__main__":
    main()
