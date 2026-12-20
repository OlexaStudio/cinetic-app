"""Draw the Cinetic app icon and build AppIcon.icns + icon.png.

Usage: python scripts/make_icon.py   (needs Pillow; uses macOS sips and iconutil)
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

RES = Path(__file__).resolve().parents[1] / "app" / "Cinetic.app" / "Contents" / "Resources"
S = 1024


def draw():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Vertical orange-to-purple gradient inside a rounded square
    grad = Image.new("RGBA", (S, S))
    top, bottom = (255, 92, 40), (120, 30, 160)
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / (S - 1)
        gd.line([(0, y), (S, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([60, 60, S - 60, S - 60], radius=200, fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    # Film perforations along the top and bottom edges
    for x in range(150, S - 150, 105):
        d.rounded_rectangle([x, 120, x + 55, 175], radius=12, fill=(255, 255, 255, 70))
        d.rounded_rectangle([x, S - 175, x + 55, S - 120], radius=12, fill=(255, 255, 255, 70))

    # Play triangle with a soft shadow
    tri = [(400, 320), (400, 704), (730, 512)]
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 10, y + 16) for x, y in tri], fill=(0, 0, 0, 90))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(img).polygon(tri, fill=(255, 255, 255, 255))
    return img


def main():
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "icon1024.png"
        draw().save(src)
        iconset = Path(tmp) / "AppIcon.iconset"
        iconset.mkdir()
        for s in (16, 32, 128, 256, 512):
            for scale, name in ((1, f"icon_{s}x{s}.png"), (2, f"icon_{s}x{s}@2x.png")):
                subprocess.run(["sips", "-z", str(s * scale), str(s * scale), str(src), "--out", str(iconset / name)],
                               check=True, capture_output=True)
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(RES / "AppIcon.icns")], check=True)
        subprocess.run(["sips", "-z", "256", "256", str(src), "--out", str(RES / "icon.png")], check=True,
                       capture_output=True)
    print(f"Wrote {RES / 'AppIcon.icns'} and {RES / 'icon.png'}")


if __name__ == "__main__":
    shutil.which("iconutil") or exit("iconutil not found: run this on macOS")
    main()
