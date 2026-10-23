import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
XMIN, XMAX = -1, 20
YMIN, YMAX = 0, 1
NX, NY = 21, 10
FIGSIZE = (12, 16)
GRID_COLOR = '#d5d5d5'

COLORS = {
    'bits': '#f16727',
}

# ============ ФУНКЦИИ ============

def plot_bits(x, y, filename):
    x_range = XMAX - XMIN
    y_range = YMAX - YMIN
    ratio = (y_range / NY) / (x_range / NX)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.set_aspect(1 / ratio)
    ax.set_xlim(XMIN + 1, XMAX)

    for i in np.linspace(XMIN, XMAX, NX + 1):
        ax.axvline(i, color=GRID_COLOR, linewidth=1)
    for i in np.linspace(YMIN, YMAX, NY + 1):
        ax.axhline(i, color=GRID_COLOR, linewidth=1)

    ax.step(x, y, linewidth=3, color=COLORS['bits'])

    ax.axis('off')
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


# ============ ГЕНЕРАЦИЯ ДАННЫХ ============
x = np.arange(21)
y = [0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0]

# ============ ГРАФИК ============
plot_bits(x, y, 'float.svg')