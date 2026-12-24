"""Draws the app icon: one white symbol on a Primary teal rounded square."""

from pathlib import Path

from PIL import Image, ImageDraw

TEAL, WHITE = "#1C8175", "#FFFFFF"
SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]


def draw(size: int) -> Image.Image:
    # Drawn large and scaled down for smooth edges. Small sizes get a bolder, simpler symbol.
    canvas = 1024
    small = size <= 24
    line = 104 if small else 68
    image = Image.new("RGBA", (canvas, canvas))
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((0, 0, canvas - 1, canvas - 1), radius=canvas // 5, fill=TEAL)

    def stroke(*points: tuple[int, int]) -> None:
        pen.line(points, fill=WHITE, width=line, joint="curve")
        for x, y in points:
            pen.ellipse((x - line // 2, y - line // 2, x + line // 2, y + line // 2), fill=WHITE)

    # A screen with a subtitle line, and the text being pulled out below it.
    pen.rounded_rectangle((170, 190, 854, 640), radius=110, outline=WHITE, width=line)
    if not small:
        stroke((330, 490), (440, 490))
        stroke((570, 490), (694, 490))
    stroke((512, 640), (512, 850))
    stroke((400, 750), (512, 862), (624, 750))
    return image.resize((size, size), Image.Resampling.LANCZOS)


def save(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    images = [draw(size) for size in SIZES]
    images[-1].save(path, sizes=[(size, size) for size in SIZES], append_images=images[:-1])
