from style import *

# ============ ПАРАМЕТРЫ ============
DEBUG = False  # True: номера отсчётов на картинке, чтобы выбрать GUIDE_SAMPLES
NUM_POINTS = 10_000  # точек гладкого сигнала
T0, T1 = -0.1, 0.95  # окно по времени, с
LEVELS = 16  # уровней АЦП (4 бита)
W, H = 13, 6  # пропорции окна
CELL = H / LEVELS  # сторона клетки = один уровень по высоте
DT = CELL * (T1 - T0) / W  # шаг дискретизации = одна клетка по ширине: отсчёты ложатся на сетку
GUIDE_SAMPLES = (11, 25)  # номера отсчётов с пунктирными выносками

# ============ ВИД ============
# имя кривой: (цвет, роль). Первая строка снизу, последняя сверху. Нет строки — не рисуется.
LOOKS = {
    '1.4.1_adc': {
        'signal':  ('signal', 'key'),    # гладкий исходный сигнал
    },
    '1.4.2_adc_levels': {
        'guides':  ('guide',  'guide'),  # выноски от отсчётов к осям времени и уровней
        'signal':  ('signal', 'side'),   # гладкий исходный сигнал
        'samples': ('result', 'key'),    # отсчёты АЦП, ступеньки
    },
}


# ============ МОДЕЛЬ ============
def raw_signal(t):
    base = 0.75 * np.sin(4 * np.pi * t) + 1.5 * np.sin(0.5 * np.pi * t) + 0.25 * np.sin(16 * np.pi * t)
    spikes = ((0.3, -0.02, 0.003), (-0.11, 0.233, 0.004), (0.6, 0.4826, 0.006), (-0.4, 0.8, 0.005))
    return base + sum(a * np.exp(-((t - t0) ** 2) / (2 * s ** 2)) for a, t0, s in spikes)


def to_levels(x, vmin, vmax):
    """Напряжение → шкала уровней 0..LEVELS (дробная)."""
    return (x - vmin) / (vmax - vmin) * LEVELS


def quantize(x_lv):
    """Номер уровня АЦП: целое от 0 до LEVELS - 1."""
    return np.clip(np.floor(x_lv), 0, LEVELS - 1)


# ============ РИСОВАНИЕ ============
def draw(pic):
    t = np.linspace(T0, T1, NUM_POINTS)
    v = raw_signal(t)
    vmin, vmax = v.min(), v.max()

    def levels(x):
        return to_levels(x, vmin, vmax)

    ts = T0 + DT * np.arange(int(W // CELL))  # моменты отсчётов
    samples = quantize(levels(raw_signal(ts)))

    pic.ax.set_xlim(T0, T1)
    pic.ax.set_ylim(0, LEVELS)

    for i in GUIDE_SAMPLES:
        pic.plot([ts[i]] * 2, [0, levels(raw_signal(ts[i]))], 'guides')  # от оси времени до сигнала
        pic.plot([T0, ts[i]], [samples[i]] * 2, 'guides')  # от отсчёта до оси уровней

    if DEBUG:
        for i, (t0, lvl) in enumerate(zip(ts, samples)):
            pic.ax.text(t0, lvl - 0.3, str(i), fontsize=4, color=C['result'], ha='center', va='top')

    pic.plot(t, levels(v), 'signal')
    pic.stairs(samples, np.append(ts, T1), 'samples')


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(W, H, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
