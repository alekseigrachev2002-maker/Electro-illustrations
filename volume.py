import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
FS = 1000  # частота дискретизации "АЦП", Гц
TIME_MIN = 0.02
TIME_MAX = 1.0327

NUM_POINTS = int(FS * (TIME_MAX - TIME_MIN))
FIGSIZE = (12, 6)
EMA_K = 0.05  # tau = dt/k = (1/1000)/0.05 = 0.02 с (20 мс)
WINDOW_SIZE = 27  # окно скользящего среднего = 25/1000 = 0.025 с (25 мс) при 1000 Гц

COLORS = {
    "sound": "#007fc1",
    "abs_sound": "#007fc1",
    "getampl": "#F16727",
    "ema": "#d01717",
}


def generate_audio_signal(time):
    envelope = 0.37 * ((np.sin(2 * np.pi * 0.8 * time)) ** 4 + (np.sin(5 * np.pi * 0.8 * time)) ** 4)
    envelope += 0.15 * (np.abs(np.sin(2 * np.pi * 0.5 * time))) ** 2
    carrier = np.sin(2 * np.pi * 17 * time)
    carrier += 0.25 * np.sin(2 * np.pi * 50.7 * time)
    return envelope * carrier


def get_amplitude(signal, window_size):
    amplitude = np.zeros(len(signal))
    buf = np.zeros(window_size)
    for i in range(len(signal)):
        buf = np.roll(buf, -1)
        buf[-1] = signal[i]
        amplitude[i] = np.sum(np.abs(buf)) / window_size
    return amplitude


def exp_moving(values, k):
    ema = np.zeros_like(values)
    smoothed = float(values[0])
    for i in range(len(values)):
        smoothed = smoothed + (values[i] - smoothed) * k
        ema[i] = smoothed
    return ema


# ============ ГЕНЕРАЦИЯ ДАННЫХ ============
# сигнал сразу трактуется как цифровой, отсчёты через 1/FS секунд —
# 55 Гц несущей при 1000 Гц дискретизации даёт запас по Найквисту x9,
# элайзинга нет, прослойка АЦП больше не нужна
time = np.linspace(TIME_MIN, TIME_MAX, NUM_POINTS, endpoint=False)
digital_signal = generate_audio_signal(time)

amplitude = get_amplitude(digital_signal, WINDOW_SIZE)
ema = exp_moving(amplitude, EMA_K)

SIGNALS = {
    "sound": digital_signal,
    "abs_sound": np.abs(digital_signal),
    "getampl": amplitude,
    "ema": ema,
}


# ============ КОНСТРУКТОР КАРТИНОК ============
def plot_combo(names, filename, colors=COLORS, figsize=FIGSIZE, show_hor=True):
    """Рисует и сохраняет любую комбинацию сигналов из SIGNALS.
    Пример: plot_combo(["sound", "getampl"], "audio.svg")
    show_hor — рисовать ли пунктирную линию y=0 (на заднем плане).
    """
    plt.figure(figsize=figsize)

    if show_hor:
        line = plt.axhline(y=0, linewidth=1.5, color="#176292", zorder=0)
        line.set_linestyle("--")
        line.set_dash_capstyle("round")
        line.set_dashes([3, 2])

    for name in names:
        lw = 2.5 if name == "ema" else 2.0
        plt.plot(time, SIGNALS[name], linewidth=lw, color=colors[name], zorder=1)

    if "sound" in names:
        plt.ylim(-0.9, 0.9)  # размах 1.8, максимум сигнала ≈ 0.82
    else:
        plt.ylim(-0.05, 0.85)  # размах 0.9, максимум громкости ≈ 0.57

    plt.xlim(TIME_MIN, TIME_MAX)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(filename, bbox_inches="tight", pad_inches=0)
    plt.show()


# ============ КАРТИНКИ ============
plot_combo(["sound", "getampl"], "audio.svg", COLORS, (12, 7))
plot_combo(["getampl", "ema"], "audio_ema_envelope.svg", COLORS, (12, 3.5), show_hor=False)
