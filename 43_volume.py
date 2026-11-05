import importlib
from style import *

# фильтры урока 4.2; import не принимает имя с цифрой в начале, поэтому через importlib
_filters = importlib.import_module('42_filters')
mov_average, ema = _filters.mov_average, _filters.ema

# ============ ПАРАМЕТРЫ ============
T_MIN, T_MAX = 0.02, 1.0327   # начало и конец сигнала на картинке, с
CARRIER = ((1, 17), (0.25, 50.7))   # (амплитуда, частота, Гц) «звука»: до Найквиста далеко
WINDOW = 27                   # буфер mov_average (громкость), отсчёты

# громкость: плавно меняющийся звук, ключевая линия — EMA громкости
VOL_FS = 1000                 # частота отсчётов, Гц
VOL_EMA_K = 0.05

# хлопок: громкий фон падает, два хлопка; порог = медленная EMA + MARGIN
SW_T_START = T_MIN - T_MAX    # считаем с запасом до T_MIN, чтобы EMA успела установиться
SW_NUM_POINTS = 2025
SW_EMA_K = 0.0075
SW_MARGIN = 0.25              # насколько громкость должна превысить EMA, чтобы был хлопок
SW_GAIN = 4.0                 # фон в начале громче в 1 + SW_GAIN раз
SW_GAIN_WIDTH = 0.05          # ширина спада фона, с
SW_CLAPS = ((T_MIN + 0.2, 0.06, 1.4),   # (момент, ширина, амплитуда): большой в начале
            (T_MAX - 0.2, 0.04, 1.1))   # поменьше в конце

W = 12
# имя картинки: (сцена, высота, окно по y). Окно None — по видимым данным:
# симметричное, если на картинке звук, иначе от нуля.
FIGURES = {
    '4.3.1_volume_sound':            ('volume', 7,    (-0.9, 0.9)),
    '4.3.2_volume_ema':              ('volume', 3.3,  (0, 0.85)),   # масштаб по y как у volume_sound
    '4.4.1_volume_switch_sound':     ('switch', 6.67, None),
    '4.4.2_volume_switch_threshold': ('switch', 3.15, None),
}

# ============ ВИД ============
LOOKS = {
    '4.3.1_volume_sound': {
        'zero':      ('guide',  'guide'),
        'sound':     ('signal', 'side'),
        'amp':       ('result', 'key'),
    },
    '4.3.2_volume_ema': {
        'amp':       ('result', 'side'),
        'ema':       ('second', 'key'),
    },
    '4.4.1_volume_switch_sound': {
        'zero':      ('guide',  'guide'),
        'sound':     ('signal', 'side'),
        'amp':       ('result', 'key'),
    },
    '4.4.2_volume_switch_threshold': {
        'claps':     ('guide',  'guide'),   # моменты, когда громкость пересекает порог
        'amp':       ('result', 'side'),
        'threshold': ('second', 'key'),
    },
}


# ============ СИГНАЛЫ ============
def carrier(t):
    return sum(a * np.sin(2 * np.pi * f * t) for a, f in CARRIER)


def volume_scene():
    t = np.linspace(T_MIN, T_MAX, int(VOL_FS * (T_MAX - T_MIN)), endpoint=False)
    env = 0.37 * (np.sin(2 * np.pi * 0.8 * t) ** 4 + np.sin(5 * np.pi * 0.8 * t) ** 4)
    env += 0.15 * np.abs(np.sin(2 * np.pi * 0.5 * t)) ** 2
    x = env * carrier(t)
    amp = mov_average(np.abs(x), WINDOW)
    return t, {'sound': x, 'amp': amp, 'ema': ema(amp, VOL_EMA_K)}


def switch_scene():
    t = np.linspace(SW_T_START, T_MAX, SW_NUM_POINTS, endpoint=False)
    gain = 1 + SW_GAIN * (0.5 - np.arctan((t - (T_MIN + T_MAX) / 2) / SW_GAIN_WIDTH) / np.pi)
    env = 0.2 * gain * (1 + 0.1 * np.sin(2 * np.pi * 3.7 * t))
    for t0, s, a in SW_CLAPS:
        env += a * np.exp(-((t - t0) / s) ** 2)
    x = env * carrier(t)
    amp = mov_average(np.abs(x), WINDOW)
    return t, {'sound': x, 'amp': amp, 'threshold': ema(amp, SW_EMA_K) + SW_MARGIN}


SCENES = {'volume': volume_scene, 'switch': switch_scene}


# ============ РИСОВАНИЕ ============
def window_y(t, s, names):
    """Окно по y по видимой части кривых names."""
    seen = t >= T_MIN
    if 'sound' in names:
        top = np.abs(s['sound'][seen]).max()
        return -top, top
    return 0, max(s[n][seen].max() for n in names if n in s)


def draw(pic, scene, ylim):
    t, s = SCENES[scene]()
    ylim = ylim or window_y(t, s, pic.looks)
    pic.ax.set_xlim(T_MIN, T_MAX)
    pic.ax.set_ylim(*ylim)

    pic.hline(0, 'zero')
    if 'threshold' in s:
        for i in np.flatnonzero(np.diff((s['amp'] > s['threshold']).astype(int))) + 1:
            pic.plot([t[i]] * 2, [ylim[0], s['threshold'][i]], 'claps')
    for n, y in s.items():
        pic.plot(t, y, n)


# ============ ЗАПУСК ============
def main():
    for name, (scene, h, ylim) in FIGURES.items():
        pic = Picture(W, h, LOOKS[name])
        draw(pic, scene, ylim)
        pic.save(name)


if __name__ == '__main__':
    main()
