"""SVG -> PIL via rsvg-convert, with a disk cache keyed on the SVG text."""
import hashlib
import os
import subprocess

from PIL import Image

CACHE = os.environ.get("INKCEL_CACHE", "/tmp/inkcel_cache")


def svg_to_image(svg, cache=True):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(svg.encode("utf8")).hexdigest()
    png = os.path.join(CACHE, key + ".png")
    if not (cache and os.path.exists(png)):
        src = os.path.join(CACHE, key + ".svg")
        with open(src, "w") as f:
            f.write(svg)
        subprocess.run(["rsvg-convert", src, "-o", png], check=True)
        os.remove(src)
    im = Image.open(png)
    im.load()
    return im.convert("RGBA")
