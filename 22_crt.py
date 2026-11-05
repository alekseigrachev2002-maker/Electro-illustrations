from style import *

# ============ ПАРАМЕТРЫ ============
NUM_IN = 1024             # диапазон входа (10 бит, АЦП)
MAX_IN = NUM_IN - 1
OUT_MAX = 255             # диапазон яркости ШИМ (8 бит)
NUM_LEVELS = 16           # точек дискретизации на ступенчатых графиках и в градиентах
NUM_SMOOTH = 5000         # точек гладких эталонных кривых (не связано с разрядностью)

GAMMA_K = 2.5             # степень нелинейности CRT: I = m·P^GAMMA_K
GAMMA_L = 1 / GAMMA_K     # воспринимаемая яркость B = I^GAMMA_L: выпрямляет кривую CRT

PLACE_CURVE = 2.6         # ширина окна графиков на странице, см
W_CURVE, H_CURVE = 12, 11
W_GRAD, H_GRAD = 20, 3.6

# шкала светлоты для градиентных полос
BASE_COLOR = C['guide']
L_MIN, L_MAX = 0.15, 0.85  # границы светлоты (0 = чёрный, 1 = белый)
SATURATION = 0.7           # множитель насыщенности: 0 = серая шкала, 1 = как у BASE_COLOR
BRIGHTNESS = 1.0           # множитель светлоты всей шкалы
B_MAX = OUT_MAX ** GAMMA_L  # общий диапазон яркости для обеих полос, иначе их нельзя сравнить

# ============ ВИД ============
LOOKS = {
    '2.2.1_crt_curve': {                            # интенсивность I(P)
        'linear':     ('signal', 'side'),
        'gamma':      ('result', 'side'),
    },
    '2.2.2_crt_brightness': {                       # воспринимаемая яркость B(P)
        'linear_ref': ('signal', 'guide'),    # гладкая эталонная кривая
        'gamma_ref':  ('result', 'guide'),
        'linear':     ('signal', 'side'),     # дискретизация, поверх
        'gamma':      ('result', 'side'),
    },
}


# ============ ДАННЫЕ ============
def intensity(p):
    """Интенсивность I(P) как в скетче: линейная analogRead / 4 и CRT, обе целые, как в ШИМ."""
    return p * (OUT_MAX + 1) // NUM_IN, (OUT_MAX * (p / MAX_IN) ** GAMMA_K).astype(int)


def smooth_intensity(p):
    """Те же кривые без округления: эталон."""
    return OUT_MAX * p / MAX_IN, OUT_MAX * (p / MAX_IN) ** GAMMA_K


def levels_in():
    """Значения P, в которых берутся точки дискретизации."""
    return np.linspace(0, MAX_IN, NUM_LEVELS).round().astype(int)


# ============ РИСОВАНИЕ ============
def draw_curve(pic):
    p = np.linspace(0, MAX_IN, NUM_SMOOTH)
    lin, pw = smooth_intensity(p)
    pic.plot(p, lin, 'linear')
    pic.plot(p, pw, 'gamma')


def draw_brightness(pic):
    p = np.linspace(0, MAX_IN, NUM_SMOOTH)
    for name, i in zip(('linear_ref', 'gamma_ref'), smooth_intensity(p)):
        pic.plot(p, i ** GAMMA_L, name)
    # уровень ступеньки — значение на её правом краю; первая ступенька нулевой ширины
    # (значение в P = 0) даёт подъём от нуля в начале
    pd = levels_in()
    for name, i in zip(('linear', 'gamma'), intensity(pd)):
        pic.stairs(i ** GAMMA_L, np.append(pd[0], pd), name)


def draw_gradient(pic, intensities):
    t = intensities ** GAMMA_L / B_MAX   # яркость в долях общей шкалы
    pic.swatches(lightness_ramp(BASE_COLOR, t, L_MIN, L_MAX, SATURATION, BRIGHTNESS))


# ============ ЗАПУСК ============
def main():
    for name, draw in (('2.2.1_crt_curve', draw_curve), ('2.2.2_crt_brightness', draw_brightness)):
        pic = Picture(W_CURVE, H_CURVE, LOOKS[name], PLACE_CURVE)
        draw(pic)
        pic.save(name)

    gradients = ('2.2.3_crt_gradient_linear', '2.2.4_crt_gradient_gamma')
    for name, i in zip(gradients, intensity(levels_in())):
        pic = Picture(W_GRAD, H_GRAD, margin=0)   # заливка без линий: поле не нужно
        draw_gradient(pic, i)
        pic.save(name)


if __name__ == '__main__':
    main()