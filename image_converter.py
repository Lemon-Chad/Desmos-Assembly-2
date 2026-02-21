import PIL
from PIL import Image

img_name = input("Enter filename: ")
img = Image.open(img_name).convert('RGB')
w, h = img.size
out = """
let red -> r2
let green -> r3
let blue -> r4
let x -> r5
let y -> r6
"""
draw = """
setrxy x y red
setgxy x y green
setbxy x y blue
"""

print("Image loaded")

colors = {}
for y in range(h):
    for x in range(w):
        color = img.getpixel((x, y))
        if color not in colors:
            colors[color] = {}
        if y not in colors[color]:
            colors[color][y] = []
        colors[color][y].append(x)

if (0, 0, 0) in colors:
    del colors[(0, 0, 0)]

print("Colors collected")

for (r, g, b), ycoords in colors.items():
    out += f"""
put {r} -> red
put {g} -> green
put {b} -> blue
"""
    for y, xcoords in ycoords.items():
        out += f"put {h - y} -> y\n"
        for x in xcoords:
            out += f"put {x} -> x\n"
            out += draw

print("Code generated")

with open("out.dasm", "w+") as f:
    f.write(out)

print("Code dumped")

print("Done")
