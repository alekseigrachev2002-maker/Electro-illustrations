"""Служебная: палитра из NUM_COLORS оттенков BASE_COLOR по светлоте. Печатает hex для Canva
и сохраняет полосу-превью."""
from matplotlib.colors import to_hex
from style import *

# ============ ПАРАМЕТРЫ ============
BASE_COLOR = C['guide']
L_MIN, L_MAX = 0.20, 0.80   # границы светлоты (0 = чёрный, 1 = белый)
NUM_COLORS = 16
W, H = 12, 2


# ============ ЗАПУСК ============
def main():
    t = np.linspace(0, 1, NUM_COLORS)
    palette = [to_hex(c) for c in lightness_ramp(BASE_COLOR, t, L_MIN, L_MAX)]

    for i, (color, lum) in enumerate(zip(palette, L_MIN + t * (L_MAX - L_MIN))):
        print(f'{i:2}: {color}  L={lum:.3f}')

    pic = Picture(W, H)
    pic.swatches(palette)
    pic.save('palette')


if __name__ == '__main__':
    main()
