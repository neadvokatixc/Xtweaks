import os
from PIL import Image, ImageDraw


def make_icon(path="assets/icon.ico", size=256):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = size * 0.06
    d.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=size * 0.22,
        fill=(20, 23, 38, 255),
        outline=(38, 43, 69, 255),
        width=max(1, int(size * 0.02)),
    )

    cx = cy = size / 2
    r = size * 0.32
    bbox = [cx - r, cy - r, cx + r, cy + r]
    d.ellipse(bbox, outline=(38, 43, 69, 255), width=int(size * 0.09))
    d.arc(bbox, start=-90, end=90, fill=(34, 197, 94, 255), width=int(size * 0.09))

    lw = int(size * 0.06)
    off = size * 0.12
    d.line([cx - off, cy - off, cx + off, cy + off], fill=(231, 233, 243, 255), width=lw)
    d.line([cx - off, cy + off, cx + off, cy - off], fill=(231, 233, 243, 255), width=lw)

    img.save(
        path,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )


if __name__ == "__main__":
    make_icon()