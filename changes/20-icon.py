"""Draw the Dynamic Thermostat icon (brand/icon.png, icon@2x.png, logo.png, logo@2x.png)."""
import math, os
from PIL import Image, ImageDraw, ImageFilter

OUT = "custom_components/dynamic_thermostat/brand"
os.makedirs(OUT, exist_ok=True)

COLD = (56, 132, 255)
WARM = (255, 112, 48)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(size, house=(52, 64, 84), tube=(255, 255, 255)):
    s = size * 4  # supersample
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = s / 2

    # Dial ring: 270 degree arc from cold (bottom left) to warm (bottom right).
    r_out, width = s * 0.46, s * 0.11
    steps = 270
    for i in range(steps):
        t = i / (steps - 1)
        a0 = 135 + i
        d.arc([cx - r_out, cy - r_out, cx + r_out, cy + r_out], a0, a0 + 1.6,
              fill=mix(COLD, WARM, t) + (255,), width=round(width))
    # Round end caps.
    for ang, col in ((135, COLD), (45, WARM)):
        rad = math.radians(ang)
        rc = r_out - width / 2
        x, y = cx + rc * math.cos(rad), cy + rc * math.sin(rad)
        d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=col + (255,))

    # Knob marker on the arc at about 70 percent.
    t = 0.7
    ang = math.radians(135 + 270 * t)
    rc = r_out - width / 2
    x, y = cx + rc * math.cos(ang), cy + rc * math.sin(ang)
    k = width * 0.85
    d.ellipse([x - k, y - k, x + k, y + k], fill=(255, 255, 255, 255))
    k2 = width * 0.5
    d.ellipse([x - k2, y - k2, x + k2, y + k2], fill=mix(COLD, WARM, t) + (255,))

    # House in the middle.
    hc = house + (255,)
    w = s * 0.34
    top = cy - s * 0.20
    eave = cy - s * 0.04
    base = cy + s * 0.20
    roof = [(cx, top), (cx + w * 0.62, eave), (cx - w * 0.62, eave)]
    d.polygon(roof, fill=hc)
    body_w = w * 0.92
    d.rounded_rectangle([cx - body_w / 2, eave - 1, cx + body_w / 2, base], radius=s * 0.02, fill=hc)

    # Thermometer inside the house.
    tw = s * 0.045
    bulb = s * 0.05
    tx = cx
    t_top = eave + s * 0.02
    t_bot = base - s * 0.07
    d.rounded_rectangle([tx - tw / 2, t_top, tx + tw / 2, t_bot], radius=tw / 2, fill=tube + (255,))
    by = t_bot + bulb * 0.4
    d.ellipse([tx - bulb, by - bulb, tx + bulb, by + bulb], fill=tube + (255,))
    iw = tw * 0.45
    d.rounded_rectangle([tx - iw / 2, t_top + s * 0.05, tx + iw / 2, t_bot], radius=iw / 2, fill=WARM + (255,))
    ib = bulb * 0.62
    d.ellipse([tx - ib, by - ib, tx + ib, by + ib], fill=WARM + (255,))

    return img.resize((size, size), Image.LANCZOS)


LIGHT = (52, 64, 84)
DARK = (226, 232, 240)
for prefix, house, tube in (("", LIGHT, (255, 255, 255)), ("dark_", DARK, LIGHT)):
    for name, size in (("icon.png", 256), ("icon@2x.png", 512), ("logo.png", 256), ("logo@2x.png", 512)):
        draw(size, house, tube).save(os.path.join(OUT, prefix + name), optimize=True)
