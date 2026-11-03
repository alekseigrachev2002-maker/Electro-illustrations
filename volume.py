from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
T_MIN, T_MAX = 0.02, 1.0327   # видимое окно, с
CARRIER = ((1, 17), (0.25, 50.7))   # (амплитуда, частота, Гц) «звука»: до Найквиста далеко
WINDOW = 27                   # окно бегущего среднего (амплитуда), отсчёты

# громкость: плавно меняющийся звук, ключевая линия — EMA амплитуды
VOL_FS = 1000                 # частота отсчётов, Гц
VOL_EMA_K = 0.05

# хлопок: громкий фон падает, два хлопка; порог = медленная EMA + MARGIN
SW_T_START = T_MIN - T_MAX    # считаем с запасом до T_MIN, чтобы EMA успела установиться
SW_NUM_POINTS = 2025
SW_EMA_K = 0.0075
SW_MARGIN = 0.25              # насколько амплитуда должна превысить EMA, чтобы был хлопок
SW_GAIN = 4.0                 # фон в начале громче в 1 + SW_GAIN раз
SW_GAIN_WIDTH = 0.05          # ширина спада фона, с
SW_CLAPS = ((T_MIN + 0.2, 0.06, 1.4),   # (момент, ширина, амплитуда): большой в начале
            (T_MAX - 0.2, 0.04, 1.1))   # поменьше в конце

# производные: считаются, а не пишутся в комментарии
VOL_DT = 1 / VOL_FS
SW_DT = (T_MAX - SW_T_START) / SW_NUM_POINTS
VOL_WINDOW_S = WINDOW * VOL_DT
VOL_TAU_S = sg.ema_tau(VOL_EMA_K, VOL_DT)
SW_TAU_S = sg.ema_tau(SW_EMA_K, SW_DT)

W = 12
# имя картинки: (сцена, линии, высота, пунктир y=0, пунктиры хлопков)
# ключевая линия — последняя в списке, остальные side
VARIANTS = {
    'volume_sound':            ('volume', ('sound', 'amp'), 7, True, False),
    'volume_ema':              ('volume', ('amp', 'ema'), 3.5, False, False),
    'volume_switch_sound':     ('switch', ('sound', 'amp'), 7, True, False),
    'volume_switch_threshold': ('switch', ('amp', 'threshold'), 3.5, False, True),
}
COLOR = {
    'sound':     C['signal'],
    'amp':       C['result'],
    'ema':       C['second'],   # не оранжевая, как в filters: тут оранжевая уже амплитуда
    'threshold': C['second'],
}


# ============ СИГНАЛЫ ============
def carrier(t):
    return sum(a * np.sin(2 * np.pi * f * t) for a, f in CARRIER)


def volume_scene():
    t = np.linspace(T_MIN, T_MAX, int(VOL_FS * (T_MAX - T_MIN)), endpoint=False)
    env = 0.37 * (np.sin(2 * np.pi * 0.8 * t) ** 4 + np.sin(5 * np.pi * 0.8 * t) ** 4)
    env += 0.15 * np.abs(np.sin(2 * np.pi * 0.5 * t)) ** 2
    x = env * carrier(t)
    amp = sg.moving_average(np.abs(x), WINDOW)
    return t, {'sound': x, 'amp': amp, 'ema': sg.ema(amp, VOL_EMA_K)}


def switch_scene():
    t = np.linspace(SW_T_START, T_MAX, SW_NUM_POINTS, endpoint=False)
    gain = 1 + SW_GAIN * (0.5 - np.arctan((t - (T_MIN + T_MAX) / 2) / SW_GAIN_WIDTH) / np.pi)
    env = 0.2 * gain * (1 + 0.1 * np.sin(2 * np.pi * 3.7 * t))
    for t0, s, a in SW_CLAPS:
        env += a * np.exp(-((t - t0) / s) ** 2)
    x = env * carrier(t)
    amp = sg.moving_average(np.abs(x), WINDOW)
    return t, {'sound': x, 'amp': amp, 'threshold': sg.ema(amp, SW_EMA_K) + SW_MARGIN}


SCENES = {'volume': volume_scene, 'switch': switch_scene}


# ============ РИСОВАНИЕ ============
def draw(ax, scene, names, zero_line, claps):
    t, s = SCENES[scene]()
    if scene == 'volume':
        bottom, top = (-0.9, 0.9) if 'sound' in names else (-0.05, 0.85)
    elif 'sound' in names:
        top = np.abs(s['sound']).max() * 1.05
        bottom = -top
    else:
        top, bottom = max(s[n].max() for n in names) * 1.1, -0.02
    ax.set_xlim(T_MIN, T_MAX)
    ax.set_ylim(bottom, top)

    if zero_line:
        hguide(ax, 0)
    if claps:   # моменты, когда амплитуда пересекает порог
        for i in np.flatnonzero(np.diff((s['amp'] > s['threshold']).astype(int))) + 1:
            guide(ax, [t[i]] * 2, [bottom, s['threshold'][i]])
    for n in names:
        role = 'key' if n == names[-1] else 'side'
        line(ax, t, s[n], COLOR[n], role)


# ============ ЗАПУСК ============
def main():
    for name, (scene, names, h, zero_line, claps) in VARIANTS.items():
        fig, ax = new_figure(W, h)
        draw(ax, scene, names, zero_line, claps)
        save(fig, name)


if __name__ == '__main__':
    main()