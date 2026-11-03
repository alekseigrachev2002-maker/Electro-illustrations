from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 10_000       # точек «аналогового» сигнала
NUM_SAMPLES = 500         # отсчётов, которые видит фильтр
T_END = 4                 # длина сигнала, усл. ед.
AMPLITUDE = 5
WINDOW = 50               # окно синхронного среднего, отсчёты
MOVING_LEN = 120          # буфер бегущего среднего, отсчёты
EMA_K = 0.1
NOISE = ((0.14, 15), (0.12, 25), (0.11, 35))   # (амплитуда, частота) гармоник шума
SPIKES = 15               # число выбросов
SPIKE_AMP = (0.25, 1.25)
SEED = 35
WINDOWS_BOTTOM = -5.4     # нижний край пунктира между окнами: чуть ниже минимума синуса
W, H = 12, 4

VARIANTS = {
    'average': {'shape': 'sine', 'freq': 0.4},             # синхронное + бегущее среднее
    'ema':     {'shape': 'sine_to_square', 'freq': 0.9},   # EMA на переходе синус → меандр
}


# ============ СИГНАЛ ============
def clean_signal(t, shape, freq):
    s = AMPLITUDE * np.sin(np.pi * t * freq)
    if shape == 'sine_to_square':
        # с нижней точки синуса в первой половине переходим в меандр той же амплитуды
        i0 = np.argmin(s[:len(t) // 2])
        s[i0:] = AMPLITUDE * np.sign(np.sin(np.pi * (t[i0:] - t[i0]) * freq + 1.5 * np.pi))
    return s


def spikes(rng, n):
    """Короткие треугольные выбросы случайной высоты и знака."""
    out = np.zeros(n)
    for idx in rng.choice(n, SPIKES, replace=False):
        amp = rng.uniform(*SPIKE_AMP) * rng.choice([-1, 1])
        width = rng.randint(1, 4)
        for i in range(-width, width + 1):
            if 0 <= idx + i < n:
                out[idx + i] += amp * (1 - abs(i) / (width + 1))
    return out


def noisy_signal(t, shape, freq):
    # RandomState, а не default_rng: даёт ту же последовательность, что старый np.random.seed,
    # и картинка не меняется; при этом генератор локальный
    rng = np.random.RandomState(SEED)
    noise = sum(a * np.sin(f * np.pi * t) for a, f in NOISE)
    return clean_signal(t, shape, freq) + noise + spikes(rng, len(t))


# ============ РИСОВАНИЕ ============
def draw(ax, name, shape, freq):
    t = np.linspace(0, T_END, NUM_POINTS)
    x = noisy_signal(t, shape, freq)
    idx = np.linspace(0, NUM_POINTS - 1, NUM_SAMPLES, dtype=int)
    ts, xs = t[idx], x[idx]

    line(ax, t, x, C['signal'], 'side')
    if name == 'average':
        bt, by = sg.block_average(xs, ts, WINDOW)
        for i in range(1, len(bt) - 1):   # пунктир между окнами, до нижней из двух ступенек
            guide(ax, [bt[i], bt[i]], [WINDOWS_BOTTOM, min(by[i - 1], by[i])])
        step(ax, bt, by, C['second'], 'key')
        line(ax, ts, sg.moving_average(xs, MOVING_LEN), C['result'], 'key')
    else:
        line(ax, ts, sg.ema(xs, EMA_K), C['result'], 'key')


# ============ ЗАПУСК ============
def main():
    for name, v in VARIANTS.items():
        fig, ax = new_figure(W, H)
        draw(ax, name, **v)
        save(fig, f'filters_{name}')


if __name__ == '__main__':
    main()
