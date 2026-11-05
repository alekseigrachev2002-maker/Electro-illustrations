from style import *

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
WINDOWS_BOTTOM = -5.4     # низ пунктира между окнами: чуть ниже синуса, чтобы шум не лез на ось
W, H = 12, 3.6

# имя картинки: форма сигнала
SHAPES = {
    '4.2.1_filters_average': {'shape': 'sine', 'freq': 0.4},             # синхронное + бегущее среднее
    '4.2.2_filters_ema':     {'shape': 'sine_to_square', 'freq': 0.9},   # EMA на переходе синус → меандр
}

# ============ ВИД ============
LOOKS = {
    '4.2.1_filters_average': {
        'windows': ('guide',  'guide'),   # границы окон синхронного среднего
        'signal':  ('signal', 'side'),
        'average': ('second', 'key'),     # average(): ступенька
        'moving':  ('result', 'key'),     # mov_average()
    },
    '4.2.2_filters_ema': {
        'signal':  ('signal', 'side'),
        'ema':     ('result', 'key'),     # ema()
    },
}


# ============ ФИЛЬТРЫ (как в уроке) ============
def average(x, n):
    """average(): среднее по каждым n новым отсчётам."""
    m = len(x) // n
    return np.asarray(x)[:m * n].reshape(m, n).mean(1)


def mov_average(x, n):
    """movAverage(): среднее по n последним отсчётам; в начале буфер заполнен нулями."""
    return np.convolve(x, np.ones(n) / n, mode='full')[:len(x)]


def ema(x, k):
    """EMA(): s += (x - s) * k, начиная с первого отсчёта. Цикл читается как формула с урока."""
    y = np.zeros(len(x))
    s = float(x[0])
    for i in range(len(x)):
        s = s + (x[i] - s) * k
        y[i] = s
    return y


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
def draw(pic, shape, freq):
    t = np.linspace(0, T_END, NUM_POINTS)
    x = noisy_signal(t, shape, freq)
    idx = np.linspace(0, NUM_POINTS - 1, NUM_SAMPLES, dtype=int)
    ts, xs = t[idx], x[idx]

    means = average(xs, WINDOW)
    edges = np.append(ts[:len(means) * WINDOW:WINDOW], ts[-1])
    for i in range(1, len(means)):   # пунктир между окнами, до нижней из двух ступенек
        pic.plot([edges[i]] * 2, [WINDOWS_BOTTOM, min(means[i - 1], means[i])], 'windows')

    pic.plot(t, x, 'signal')
    pic.stairs(means, edges, 'average')
    pic.plot(ts, mov_average(xs, MOVING_LEN), 'moving')
    pic.plot(ts, ema(xs, EMA_K), 'ema')


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(W, H, looks)
        draw(pic, **SHAPES[name])
        pic.save(name)


if __name__ == '__main__':
    main()
