import colorsys
import numpy as np
from matplotlib.colors import ListedColormap

# ============ ПАРАМЕТРЫ ============
BASE_COLOR = '#176292'
L_MIN = 0.20   # нижняя граница светлоты (0 = чёрный)
L_MAX = 0.80   # верхняя граница светлоты (1 = белый)
NUM_COLORS = 16

# ============ ФУНКЦИИ ============

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(*(round(c * 255) for c in rgb))


def generate_palette(base_hex, l_min, l_max, n):
    r, g, b = hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r, g, b)  # исходные Hue и Saturation, L отбрасываем

    palette = []
    for l_new in np.linspace(l_min, l_max, n):
        rgb_new = colorsys.hls_to_rgb(h, l_new, s)
        palette.append(rgb_to_hex(rgb_new))
    return palette


# ============ ГЕНЕРАЦИЯ ПАЛИТРЫ ============
palette = generate_palette(BASE_COLOR, L_MIN, L_MAX, NUM_COLORS)

base_h, base_l, base_s = colorsys.rgb_to_hls(*hex_to_rgb(BASE_COLOR))
print(f'{BASE_COLOR}: H={base_h:.3f} L={base_l:.3f} S={base_s:.3f}')
for hex_color, l in zip(palette, np.linspace(L_MIN, L_MAX, NUM_COLORS)):
    print(f'{hex_color}  L={l:.3f}')

# ============ ВЫВОД КАК СЛОВАРЬ ============
print()
print('palette = {')
for i, hex_color in enumerate(palette):
    print(f"    {i}: '{hex_color}',")
print('}')

# ============ ВИЗУАЛИЗАЦИЯ ============
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 2))
for i, hex_color in enumerate(palette):
    ax.add_patch(plt.Rectangle((i, 0), 1, 1, color=hex_color))
ax.set_xlim(0, NUM_COLORS)
ax.set_ylim(0, 1)
ax.axis('off')
plt.tight_layout()
plt.savefig('palette_preview.svg', bbox_inches='tight', pad_inches=0)
plt.show()