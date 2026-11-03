from style import *

# ============ ПАРАМЕТРЫ ============
NUM_IN = 1024             # диапазон входа (10 бит, АЦП)
MAX_IN = NUM_IN - 1
OUT_MAX = 255             # диапазон яркости ШИМ (8 бит)
NUM_LEVELS = 16           # уровней дискретизации на ступенчатых графиках
NUM_SMOOTH = 5000         # точек гладких эталонных кривых (не связано с разрядностью)

GAMMA_K = 2.5             # степень нелинейности CRT: I = m·P^GAMMA_K
GAMMA_L = 1 / GAMMA_K     # показатель для визуализации: выпрямляет кривую CRT

W_CURVE, H_CURVE = 12, 11
PLACE_CURVE = 3.8         # ширина графика на странице, ед. Canva (у остальных картинок 6.2)
W_GRAD, H_GRAD = 20, 4

# шкала светлоты для градиентных полос
BASE_COLOR = C['guide']
L_MIN, L_MAX = 0.15, 0.85  # границы светлоты (0 = чёрный, 1 = белый)
SATURATION = 0.7           # множитель насыщенности: 0 = серая шкала, 1 = как у BASE_COLOR
BRIGHTNESS = 1.0           # множитель светлоты всей шкалы
VMIN, VMAX = 0, OUT_MAX ** GAMMA_L   # общий диапазон для обеих полос, иначе их нельзя сравнить


# ============ ДАННЫЕ ============
def curves():
    x = np.arange(NUM_IN)
    lin = OUT_MAX * x / MAX_IN                               # I = k·P
    pw = (OUT_MAX * (x / MAX_IN) ** GAMMA_K).astype(int)     # I = m·P^GAMMA_K, целые как в ШИМ
    i = np.linspace(0, MAX_IN, NUM_LEVELS).round().astype(int)
    xs = np.linspace(0, MAX_IN, NUM_SMOOTH)
    smooth = (xs, OUT_MAX * xs / MAX_IN, OUT_MAX * (xs / MAX_IN) ** GAMMA_K)
    return smooth, (x[i], lin[i], pw[i])


# ============ РИСОВАНИЕ ============
def draw_curve(ax):
    (xs, lin, pw), _ = curves()
    line(ax, xs, lin, C['signal'], 'side')
    line(ax, xs, pw, C['result'], 'side')


def draw_curve_log(ax):
    # пунктир — гладкая эталонная кривая, ступеньки — дискретизация (поверх, это результат)
    (xs, lin, pw), (xd, lind, pwd) = curves()
    guide(ax, xs, lin ** GAMMA_L, role='side', color=C['signal'])
    guide(ax, xs, pw ** GAMMA_L, role='side', color=C['result'])
    step(ax, xd, lind ** GAMMA_L, C['signal'], 'guide', where='pre')
    step(ax, xd, pwd ** GAMMA_L, C['result'], 'guide', where='pre')


def draw_gradient(ax, values):
    # цвет каждого уровня считается напрямую по значению, без colormap и автонормировки imshow
    rgb = lightness_ramp(BASE_COLOR, values, VMIN, VMAX, L_MIN, L_MAX, SATURATION, BRIGHTNESS)
    ax.imshow(np.tile(rgb, (2, 1, 1)), aspect='auto')


# ============ ЗАПУСК ============
def main():
    for name, draw in (('crt_curve', draw_curve), ('crt_curve_log', draw_curve_log)):
        fig, ax = new_figure(W_CURVE, H_CURVE, PLACE_CURVE)
        draw(ax)
        save(fig, name)

    _, (_, lind, pwd) = curves()
    for name, v in (('linear', lind), ('gamma', pwd)):
        fig, ax = new_figure(W_GRAD, H_GRAD)
        draw_gradient(ax, v ** GAMMA_L)
        save(fig, f'crt_gradient_{name}')


if __name__ == '__main__':
    main()
