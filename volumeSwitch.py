import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
FS = 2000
TIME_MIN = 0.02
TIME_MAX = 1.0327

NUM_POINTS = int(FS * (TIME_MAX - TIME_MIN))
FIGSIZE = (12, 6)
EMA_K = 0.0075  # медленная EMA для порога: tau = (1/1000)/0.004 = 0.25 с
WINDOW_SIZE = 27  # окно скользящего среднего ≈ 27 мс
MARGIN = 0.25  # минимальное превышение порога

COLORS = {
    "sound": "#007fc1",
    "getampl": "#F16727",
    "ema": "#d01717",
    "threshold": "#d01717",
}



def generate_audio_signal(time):
    GAIN = 4.0
    T_MID = (TIME_MIN + TIME_MAX) / 2
    W = 0.05

    gain = 1 + GAIN * (0.5 - np.arctan((time - T_MID) / W) / np.pi)

    envelope = 0.2 * gain * (1 + 0.1 * np.sin(2 * np.pi * 3.7 * time))
    CLAPS = [(TIME_MIN + 0.2, 0.06, 1.4),  # большой — в начале
             (TIME_MAX - 0.2, 0.04, 1.1)]  # поменьше — в конце
    for t0, s, a in CLAPS:
        envelope += a * np.exp(-((time - t0) / s) ** 2)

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
time = np.linspace(TIME_MIN - TIME_MAX, TIME_MAX, NUM_POINTS, endpoint=False)
digital_signal = generate_audio_signal(time)

amplitude = get_amplitude(digital_signal, WINDOW_SIZE)
ema = exp_moving(amplitude, EMA_K)
threshold = ema + MARGIN
exceed = amplitude > threshold

SIGNALS = {
    "sound": digital_signal,
    "getampl": amplitude,
    "ema": ema,
    "threshold": threshold,
}


# ============ КОНСТРУКТОР КАРТИНОК ============
def plot_combo(names, filename, colors=COLORS, figsize=FIGSIZE,
               show_hor=True, show_claps=False):
    plt.figure(figsize=figsize)

    if "sound" in names:
        top = np.abs(digital_signal).max() * 1.05
        bottom = -top
    else:
        top = max(SIGNALS[n].max() for n in names) * 1.1
        bottom = -0.02
    plt.ylim(bottom, top)
    plt.xlim(TIME_MIN, TIME_MAX)

    if show_hor:
        plt.axhline(0, linewidth=1.5, color="#176292",
                    dash_capstyle="round", dashes=[3, 2], zorder=0)

    if show_claps:
        for i in np.flatnonzero(np.diff(exceed.astype(int))) + 1:
            plt.plot([time[i]] * 2, [bottom, threshold[i]], linewidth=1.5,
                     color="#176292", dash_capstyle="round", dashes=[3, 2], zorder=0)

    for name in names:
        lw = 2.5 if name == "threshold" else 2.0
        plt.plot(time, SIGNALS[name], linewidth=lw, color=colors[name], zorder=1)

    plt.axis("off")
    plt.tight_layout()
    plt.savefig(filename, bbox_inches="tight", pad_inches=0)
    plt.show()


# ============ КАРТИНКИ ============
plot_combo(["sound", "getampl"], "clap_sound_threshold.svg", COLORS, (12, 7))
plot_combo(["getampl", "threshold"], "clap_threshold.svg", COLORS, (12, 3.5), show_hor=False, show_claps=True)
