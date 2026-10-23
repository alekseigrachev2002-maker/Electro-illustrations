import colorsys
import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
NUM_IN = 1024  # диапазон входного сигнала (10 бит, АЦП)
OUT_MAX = 255  # диапазон яркости ШИМ (8 бит)
MAX_IN = NUM_IN - 1  # верхняя граница входа, используется для нормировки

NUM_LEVELS = 16  # уровней дискретизации
STEP = NUM_IN // NUM_LEVELS  # шаг дискретизации
NUM_SMOOTH = 5000  # точек для гладких эталонных кривых (не связано с разрядностью)

GAMMA_K = 2.5  # степень нелинейности CRT
GAMMA_L = 0.4  # показатель для визуализации кривой (взаимно обратен GAMMA_K -> B=P)

FIGSIZE = (12, 11)  # для графиков кривых
FIGSIZE_GRAD = (20, 4)  # для градиентных полос

COLORS = {
    'linear': '#007fc1',
    'gamma': '#f16727',
}

# ============ ПАЛИТРА (цвет считается напрямую от значения) ============
BASE_COLOR = '#176292'
L_MIN = 0.15  # нижняя граница светлоты (0 = чёрный)
L_MAX = 0.85  # верхняя граница светлоты (1 = белый)
SATURATION = 0.7  # множитель насыщенности базового цвета: 0 = серая шкала, 1 = насыщенность BASE_COLOR
BRIGHTNESS = 1.0  # множитель светлоты всей шкалы: 1 = как задано L_MIN..L_MAX, <1 темнее, >1 светлее


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))


# извлекаем H и S из базового цвета, применяем SATURATION -
# вся палитра строится уже от этого (возможно менее насыщенного) цвета
_base_h, _base_l, _base_s = colorsys.rgb_to_hls(*hex_to_rgb(BASE_COLOR))
BASE_H = _base_h
BASE_S = np.clip(_base_s * SATURATION, 0.0, 1.0)


def value_to_rgb(value, vmin, vmax):
    # линейно отображает физическое значение в светлоту [L_MIN, L_MAX],
    # затем масштабирует итоговую светлоту коэффициентом BRIGHTNESS,
    # и сразу возвращает RGB — без промежуточной "плотной" палитры
    t = np.clip((value - vmin) / (vmax - vmin), 0.0, 1.0)
    l = L_MIN + t * (L_MAX - L_MIN)
    l = np.clip(l * BRIGHTNESS, 0.0, 1.0)
    return colorsys.hls_to_rgb(BASE_H, l, BASE_S)


# ============ ФУНКЦИИ ============

def plot_curve(filename):
    # линейная развёртка (I = k*P) и степенная кривая CRT (I = m*P^2.46), гладкие эталонные кривые
    plt.figure(figsize=FIGSIZE)
    plt.plot(x_smooth, vlin_smooth, linewidth=3, color=COLORS['linear'])
    plt.plot(x_smooth, vpow_smooth, linewidth=3, color=COLORS['gamma'])
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


def plot_curve_log(filename):
    # то же в степени GAMMA_L: пунктир — гладкая эталонная кривая, ступеньки — дискретизация
    plt.figure(figsize=FIGSIZE)
    plt.plot(x_smooth, vlin_smooth ** GAMMA_L, '--', linewidth=2, color=COLORS['linear'])
    plt.plot(x_smooth, vpow_smooth ** GAMMA_L, '--', linewidth=2, color=COLORS['gamma'])
    plt.step(x_disc, vlin_disc ** GAMMA_L, linewidth=2.5, color=COLORS['linear'])
    plt.step(x_disc, vpow_disc ** GAMMA_L, linewidth=2.5, color=COLORS['gamma'])
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


def plot_gradient(values, vmin, vmax, filename):
    # цвет каждого уровня считается напрямую по его значению — без cmap и без имплицитной нормализации imshow
    rgb_row = np.array([value_to_rgb(v, vmin, vmax) for v in values])
    image = np.tile(rgb_row, (2, 1, 1))  # (2, N, 3) — уже готовый RGB
    plt.figure(figsize=FIGSIZE_GRAD)
    plt.imshow(image, aspect='auto')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


# ============ ГЕНЕРАЦИЯ ДАННЫХ ============
x = np.arange(NUM_IN)  # 0..1023

vlin = OUT_MAX * x / MAX_IN  # I = k*P, линейная
vpow = (OUT_MAX * (x / MAX_IN) ** GAMMA_K).astype(int)  # I = m*P^2.46, CRT-гамма

disc_idx = np.linspace(0, MAX_IN, NUM_LEVELS).round().astype(int)
x_disc = x[disc_idx]
vlin_disc = vlin[disc_idx]
vpow_disc = vpow[disc_idx]

x_smooth = np.linspace(0, MAX_IN, NUM_SMOOTH)  # гладкие эталонные кривые
vlin_smooth = OUT_MAX * x_smooth / MAX_IN
vpow_smooth = OUT_MAX * (x_smooth / MAX_IN) ** GAMMA_K

# ============ ГРАФИК ============
plot_curve('crt_curve.svg')
plot_curve_log('crt_curve_log.svg')

# общий диапазон нормализации для обеих полос — иначе линейный и гамма-градиенты будут несравнимы
VMIN, VMAX = 0, OUT_MAX ** GAMMA_L
plot_gradient(vlin_disc ** GAMMA_L, VMIN, VMAX, 'crt_gradient_linear.svg')
plot_gradient(vpow_disc ** GAMMA_L, VMIN, VMAX, 'crt_gradient_gamma.svg')