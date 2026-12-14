"""Run from repository root with Node and Pillow to regenerate the hero assets."""
import subprocess
from PIL import Image

size = (176, 97)
stride = size[0] * size[1] * 3
raw = subprocess.check_output(["node", "scripts/render-cat.cjs"])
assert len(raw) == 48 * stride
frames = [Image.frombytes("RGB", size, raw[i:i+stride]) for i in range(0, len(raw), stride)]
frames[0].save("dist/cat.png", optimize=True)
frames[0].save("dist/cat.gif", save_all=True, append_images=frames[1:],
               duration=100, loop=0, optimize=True)
