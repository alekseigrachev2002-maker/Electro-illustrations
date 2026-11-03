from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
DEBUG = False  # True: номера отсчётов на картинке, чтобы выбрать GUIDE_SAMPLES
NUM_POINTS = 10_000  # точек гладкого сигнала
T0, T1 = -0.1, 0.95  # окно по времени, с
LEVELS = 16  # уровней АЦП (4 бита)
W, H = 13, 6  # размер графика, дюймы
CELL = H / LEVELS  # сторона клетки = один уровень по высоте, дюймы
DT = CELL * (T1 - T0) / W  # шаг дискретизации = одна клетка по ширине: отсчёты ложатся на сетку
GUIDE_SAMPLES = (11, 25)  # номера отсчётов с пунктирными выносками

# ============ ВИД ============
# имя кривой: (цвет, толщина). Первая строка снизу, последняя сверху. Нет строки — не рисуется.
LOOKS = {
    'adc': {
        'signal':  ('signal', 'key'),    # гладкий исходный сигнал
    },
    'adc_levels': {
        'guides':  ('guide',  'guide'),  # выноски от отсчётов к осям времени и уровней
        'signal':  ('signal', 'side'),   # гладкий исходный сигнал
        'samples': ('result', 'key'),    # отсчёты АЦП, ступеньки
    },
}


def raw_signal(t):
    base = 0.75 * np.sin(4 * np.pi * t) + 1.5 * np.sin(0.5 * np.pi * t) + 0.25 * np.sin(16 * np.pi * t)
    spikes = ((0.3, -0.02, 0.003), (-0.11, 0.233, 0.004), (0.6, 0.4826, 0.006), (-0.4, 0.8, 0.005))
    return base + sum(a * np.exp(-((t - t0) ** 2) / (2 * s ** 2)) for a, t0, s in spikes)


# ============ РИСОВАНИЕ ============
def draw(ax):
    t = np.linspace(T0, T1, NUM_POINTS)
    v = raw_signal(t)
    vmin, vmax = v.min(), v.max()

    def levels(x):
        return sg.to_levels(x, vmin, vmax, LEVELS)

    ts = T0 + DT * np.arange(int(W // CELL))  # моменты отсчётов
    samples = sg.quantize(levels(raw_signal(ts)), LEVELS)

    ax.set_xlim(T0, T1)
    ax.set_ylim(0, LEVELS)

    for i in GUIDE_SAMPLES:
        plot(ax, [ts[i]] * 2, [0, levels(raw_signal(ts[i]))], 'guides', clip_on=False)  # от оси времени до сигнала
        plot(ax, [T0, ts[i]], [samples[i]] * 2, 'guides', clip_on=False)  # от отсчёта до оси уровней

    if DEBUG:
        for i, (t0, lvl) in enumerate(zip(ts, samples)):
            ax.text(t0, lvl - 0.3, str(i), fontsize=7, color=C['result'], ha='center', va='top')

    plot(ax, t, levels(v), 'signal', clip_on=False)
    stairs(ax, np.append(ts, T1), np.append(samples, samples[-1]), 'samples', clip_on=False)


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        fig, ax = new_figure(W, H, looks=looks)
        draw(ax)
        save(fig, name)


if __name__ == '__main__':
    main()