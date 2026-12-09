#!/usr/bin/env python3
"""
Gruvbox Material Dark — wallpaper generator
-------------------------------------------
Writes a layered "sunrise over ridges" wallpaper as SVG, then rasterizes it
with rsvg-convert. Pure stdlib + rsvg-convert, no external assets.

Usage:
    ./wallpaper-gen.py                 # -> wallpaper.png + lock.png (1920x1080)
    ./wallpaper-gen.py 2560 1440       # custom size
"""

import random
import shutil
import subprocess
import sys
from pathlib import Path

# ── Gruvbox Material palette ────────────────────────────────────────────────
BG_DIM = "#1b1b1b"
BG0 = "#282828"
BG1 = "#32302f"
BG2 = "#3c3836"
BG3 = "#504945"
BG4 = "#665c54"
BG5 = "#7c6f64"
FG0 = "#f2e5bc"
FG1 = "#ddc7a1"
FG2 = "#c9b99a"
FG3 = "#bdae93"
FG4 = "#a89984"
GREY = "#928374"
RED = "#ea6962"
ORANGE = "#e78a4e"
YELLOW = "#d8a657"
GREEN = "#a9b665"
AQUA = "#89b482"
BLUE = "#7daea3"
PURPLE = "#d3869b"

W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1920, 1080)
OUT = Path(__file__).resolve().parent

random.seed(7)  # deterministic art


def ridge(points, close_y, fill, opacity=1.0, stroke=None, sw=2.0):
    """Jagged mountain ridge with softly rounded joins."""
    d = [f"M 0 {close_y}", f"L 0 {points[0][1]}"]
    for x, y in points[1:]:
        d.append(f"L {x:.1f} {y:.1f}")
    d.append(f"L {W} {points[-1][1]:.1f} L {W} {close_y} Z")
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{" ".join(d)}" fill="{fill}" opacity="{opacity}"{s}/>'


def build(dark=False, lock=False):
    glow_op = 0.26 if dark else 0.65

    # Stars (kept clear of the sun)
    stars = []
    for _ in range(150):
        x = random.uniform(0, W)
        y = random.uniform(0, H * 0.60)
        if ((x - W * 0.5) ** 2 + (y - H * 0.45) ** 2) ** 0.5 < W * 0.14:
            continue
        r = random.uniform(0.8, 2.1)
        o = random.uniform(0.18, 0.8)
        c = random.choice([FG1, FG2, FG3, FG0])
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{c}" opacity="{o:.2f}"/>')

    # Birds
    birds = []
    for bx, by, s in [(W*0.24, H*0.24, 1.0), (W*0.27, H*0.22, 0.7), (W*0.71, H*0.19, 0.8)]:
        birds.append(
            f'<path d="M {bx-s*18:.1f} {by:.1f} Q {bx-s*9:.1f} {by-s*12:.1f} {bx:.1f} {by:.1f} '
            f'Q {bx+s*9:.1f} {by-s*12:.1f} {bx+s*18:.1f} {by:.1f}" '
            f'fill="none" stroke="{FG3}" stroke-width="{1.7*s:.1f}" '
            f'stroke-linecap="round" opacity="0.55"/>'
        )

    # Ridge point sets (hand-tuned peaks, scaled to canvas)
    def pts(raw):
        return [(x * W, y * H) for x, y in raw]

    far = pts([(0.00, .655), (0.06, .635), (0.11, .660), (0.17, .575), (0.22, .640),
               (0.28, .605), (0.34, .655), (0.41, .600), (0.47, .645), (0.55, .595),
               (0.61, .650), (0.67, .615), (0.73, .655), (0.80, .590), (0.86, .640),
               (0.92, .610), (1.00, .645)])
    mid = pts([(0.00, .730), (0.04, .715), (0.09, .745), (0.14, .690), (0.19, .735),
               (0.25, .665), (0.30, .725), (0.36, .700), (0.42, .745), (0.48, .680),
               (0.54, .735), (0.60, .705), (0.66, .750), (0.72, .685), (0.78, .735),
               (0.84, .700), (0.90, .745), (0.95, .720), (1.00, .735)])
    front = pts([(0.00, .850), (0.05, .830), (0.10, .860), (0.15, .800), (0.20, .845),
                 (0.26, .775), (0.31, .835), (0.36, .805), (0.42, .855), (0.48, .790),
                 (0.54, .845), (0.60, .810), (0.66, .855), (0.72, .795), (0.78, .845),
                 (0.84, .815), (0.90, .855), (0.95, .835), (1.00, .845)])
    closest = pts([(0.00, .960), (0.07, .930), (0.13, .965), (0.20, .915), (0.27, .955),
                   (0.34, .900), (0.41, .960), (0.48, .925), (0.55, .970), (0.62, .910),
                   (0.69, .960), (0.76, .930), (0.83, .975), (0.90, .940), (0.96, .970),
                   (1.00, .950)])

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"
     viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BG_DIM}"/>
      <stop offset="0.45" stop-color="{BG0}"/>
      <stop offset="1" stop-color="{BG1}"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="47%" r="60%">
      <stop offset="0" stop-color="{ORANGE}" stop-opacity="{glow_op}"/>
      <stop offset="0.35" stop-color="{YELLOW}" stop-opacity="{glow_op*0.35:.3f}"/>
      <stop offset="1" stop-color="{BG0}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sun" cx="50%" cy="42%" r="62%">
      <stop offset="0" stop-color="{FG0}"/>
      <stop offset="0.42" stop-color="{YELLOW}"/>
      <stop offset="0.78" stop-color="{ORANGE}"/>
      <stop offset="1" stop-color="{RED}"/>
    </radialGradient>
    <radialGradient id="vignette" cx="50%" cy="46%" r="72%">
      <stop offset="0.55" stop-color="{BG_DIM}" stop-opacity="0"/>
      <stop offset="1" stop-color="{BG_DIM}" stop-opacity="{0.85 if dark else 0.55}"/>
    </radialGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="{W*0.012:.1f}"/>
    </filter>
    <filter id="mist" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="{W*0.02:.1f}"/>
    </filter>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
      <feComponentTransfer><feFuncA type="linear" slope="0.05"/></feComponentTransfer>
    </filter>
  </defs>

  <g>
    <rect width="{W}" height="{H}" fill="url(#sky)"/>

    <!-- atmosphere -->
    <rect width="{W}" height="{H}" fill="url(#glow)"/>

    <!-- sun disc -->
    <circle cx="{W*0.5:.0f}" cy="{H*0.47:.0f}" r="{W*0.088:.0f}" fill="url(#sun)"/>
    <circle cx="{W*0.5:.0f}" cy="{H*0.47:.0f}" r="{W*0.088:.0f}" fill="none"
            stroke="{FG0}" stroke-opacity="0.28" stroke-width="{W*0.0014:.1f}"/>

    <!-- stars + birds -->
    {''.join(stars)}
    {''.join(birds)}

    <!-- haze behind the ridges -->
    <ellipse cx="{W*0.5:.0f}" cy="{H*0.70:.0f}" rx="{W*0.62:.0f}" ry="{H*0.075:.0f}"
             fill="{ORANGE}" opacity="0.10" filter="url(#mist)"/>

    <!-- ridges: far -> near -->
    {ridge(far, H*1.02, BG3, 0.55)}
    {ridge(mid, H*1.02, BG2, 0.92, stroke=ORANGE+"80", sw=W*0.0012)}
    <ellipse cx="{W*0.5:.0f}" cy="{H*0.79:.0f}" rx="{W*0.7:.0f}" ry="{H*0.045:.0f}"
             fill="{YELLOW}" opacity="0.05" filter="url(#mist)"/>
    {ridge(front, H*1.02, BG1, 1.0, stroke=BG4, sw=W*0.001)}
    {ridge(closest, H*1.05, BG_DIM, 1.0)}

    {f'<rect width="{W}" height="{H}" fill="{BG_DIM}" opacity="0.55"/>' if dark else ''}

    <!-- vignette -->
    <rect width="{W}" height="{H}" fill="url(#vignette)"/>
  </g>

  <!-- film grain on top -->
  <rect width="{W}" height="{H}" filter="url(#grain)" opacity="{0.5 if dark else 1}"/>
</svg>
'''
    return svg


def render(svg_text, png_name):
    svg_path = OUT / (png_name + ".svg")
    png_path = OUT / (png_name + ".png")
    svg_path.write_text(svg_text)
    subprocess.run(
        ["rsvg-convert", "-w", str(W), "-h", str(H), "-o", str(png_path), str(svg_path)],
        check=True,
    )
    print(f"  ✔ {png_path}  ({svg_path.stat().st_size//1024}K svg source)")
    return svg_path


def main():
    if not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert not found (install librsvg)")
    print(f"Rendering Gruvbox Material wallpaper at {W}x{H} …")
    render(build(), "wallpaper")
    render(build(dark=True, lock=True), "wallpaper-lock")
    print("Done.")


if __name__ == "__main__":
    main()
