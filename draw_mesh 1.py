from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection, LineCollection
import numpy as np


# ============================================================
# BEÁLLÍTÁSOK
# ============================================================

inp_file = Path("C2x086y169_C3x058y056.inp")

# Vonalak
edge_color = "black"
edge_linewidth = 0.15

# Elemkitöltés
fill_elements = True
# element_fill_color = "white"

# Pasztell példák:
# element_fill_color = "#DDEEFF"   # világoskék
element_fill_color = "#DFF5DF"   # világoszöld
# element_fill_color = "#FFDDEE"   # világos pink
# element_fill_color = "#FFF4CC"   # világos sárga
# element_fill_color = "#EEEEEE"   # világos szürke

# Csomópontok jelölése
# show_nodes = True
node_color = "black"
node_size = 2.0

# Példák:
show_nodes = False
# node_color = "red"
# node_color = "#444444"
# node_size = 1.0
# node_size = 4.0

# Kimeneti fájlok
eps_file = inp_file.with_suffix(".eps")
png_file = inp_file.with_suffix(".png")

# PNG nagyobbik oldala pixelben
png_max_side_px = 10000

# Ábra margó
margin_ratio = 0.02


# ============================================================
# INP BEOLVASÁS
# ============================================================

def read_abaqus_inp_nodes_and_elements(filename):
    nodes = {}
    elements = {}

    reading_nodes = False
    reading_elements = False

    with open(filename, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line_stripped = line.strip()

            if not line_stripped:
                continue

            lower = line_stripped.lower()

            if lower.startswith("*node"):
                reading_nodes = True
                reading_elements = False
                continue

            if lower.startswith("*element") and "type=cax4h" in lower.replace(" ", ""):
                reading_nodes = False
                reading_elements = True
                continue

            if line_stripped.startswith("*"):
                reading_nodes = False
                reading_elements = False
                continue

            if reading_nodes:
                parts = [p.strip() for p in line_stripped.split(",")]
                if len(parts) >= 3:
                    node_id = int(parts[0])
                    x = float(parts[1])
                    y = float(parts[2])
                    nodes[node_id] = (x, y)

            elif reading_elements:
                parts = [p.strip() for p in line_stripped.split(",")]
                if len(parts) >= 5:
                    elem_id = int(parts[0])
                    conn = [int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])]
                    elements[elem_id] = conn

    return nodes, elements


# ============================================================
# EGYEDI ÉLEK ELŐÁLLÍTÁSA
# ============================================================

def get_unique_edges(elements):
    edges = set()

    for conn in elements.values():
        elem_edges = [
            (conn[0], conn[1]),
            (conn[1], conn[2]),
            (conn[2], conn[3]),
            (conn[3], conn[0]),
        ]

        for n1, n2 in elem_edges:
            edge = tuple(sorted((n1, n2)))
            edges.add(edge)

    return edges


# ============================================================
# RAJZOLÁS
# ============================================================

nodes, elements = read_abaqus_inp_nodes_and_elements(inp_file)
unique_edges = get_unique_edges(elements)

print(f"Csomópontok száma: {len(nodes)}")
print(f"Elemek száma: {len(elements)}")
print(f"Egyedi élek száma: {len(unique_edges)}")

fig, ax = plt.subplots()

# Elemek kitöltése
if fill_elements:
    patches = []

    for conn in elements.values():
        xy = [nodes[nid] for nid in conn]
        patches.append(Polygon(xy, closed=True))

    pc = PatchCollection(
        patches,
        facecolor=element_fill_color,
        edgecolor="none"
    )
    ax.add_collection(pc)

# Egyedi élek kirajzolása
line_segments = []

for n1, n2 in unique_edges:
    line_segments.append([nodes[n1], nodes[n2]])

lc = LineCollection(
    line_segments,
    colors=edge_color,
    linewidths=edge_linewidth
)
ax.add_collection(lc)

# Csomópontok jelölése
if show_nodes:
    coords = np.array(list(nodes.values()))
    ax.scatter(
        coords[:, 0],
        coords[:, 1],
        s=node_size,
        c=node_color,
        marker="o",
        linewidths=0
    )

# Tengelyek beállítása
coords = np.array(list(nodes.values()))
xmin, ymin = coords.min(axis=0)
xmax, ymax = coords.max(axis=0)

dx = xmax - xmin
dy = ymax - ymin
margin = margin_ratio * max(dx, dy)

ax.set_xlim(xmin - margin, xmax + margin)
ax.set_ylim(ymin - margin, ymax + margin)

ax.set_aspect("equal", adjustable="box")
ax.axis("off")

# PNG méret beállítása: nagyobbik oldal 6000 pixel
width = dx + 2 * margin
height = dy + 2 * margin

if width >= height:
    fig_width_in = 10
    fig_height_in = 10 * height / width
else:
    fig_height_in = 10
    fig_width_in = 10 * width / height

fig.set_size_inches(fig_width_in, fig_height_in)

dpi = png_max_side_px / max(fig_width_in, fig_height_in)

# Mentés
fig.savefig(eps_file, format="eps", bbox_inches="tight", pad_inches=0)
fig.savefig(png_file, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0)

plt.close(fig)

print(f"EPS mentve: {eps_file}")
print(f"PNG mentve: {png_file}")