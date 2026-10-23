import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 10000
NUM_SAMPLES = 500
WINDOW_SIZE = 50
MOVING_AVG_LEN = 120
EMA_K = 0.1
FIGSIZE = (12, 4.5)

COLORS = {
    'signal': '#007fc1',
    'sync':   '#d01717',
    'moving': '#f16727',
    'ema':    '#f16727',
    'grid':   '#176292',
}

# ============ ГЕНЕРАЦИЯ СИГНАЛОВ ============

def generate_signal(time, signal_type='sine', amplitude=5, freq=0.4):
    if signal_type == 'sine':
        return amplitude * np.sin(np.pi * time * freq)
    elif signal_type == 'square':
        return amplitude * np.sign(np.sin(np.pi * time * freq))
    elif signal_type == 'sine_to_square':
        signal = np.zeros_like(time)
        mid_idx = len(time) // 2
        signal[:mid_idx] = amplitude * np.sin(np.pi * time[:mid_idx] * freq)

        # переход в меандр от нижней точки синуса, со смещением фазы
        transition_idx = np.argmin(signal[:mid_idx])
        time_after = time[transition_idx:]
        phase_offset = 1.5 * np.pi
        signal[transition_idx:] = amplitude * np.sign(
            np.sin(np.pi * (time_after - time[transition_idx]) * freq + phase_offset))

        return signal


def add_noise(time, amplitudes=[0.14, 0.12, 0.11], frequencies=[15, 25, 35]):
    return sum(a * np.sin(f * np.pi * time) for a, f in zip(amplitudes, frequencies))


def add_spikes(length, num_spikes=15, amplitude_range=(0.25, 1.25), seed=35):
    np.random.seed(seed)
    spikes = np.zeros(length)
    indices = np.random.choice(length, num_spikes, replace=False)

    for idx in indices:
        spike_amp = np.random.uniform(*amplitude_range) * np.random.choice([-1, 1])
        width = np.random.randint(1, 4)
        for i in range(-width, width + 1):
            if 0 <= idx + i < length:
                spikes[idx + i] += spike_amp * (1 - abs(i) / (width + 1))
    return spikes


def create_noisy_signal(time, signal_type='sine', freq=0.4):
    signal = generate_signal(time, signal_type, freq=freq)
    return signal + add_noise(time) + add_spikes(len(time))


# ============ ФИЛЬТРЫ ============

def sync_average(values, times, window_size):
    num_windows = len(values) // window_size
    avg_times = [times[i * window_size] for i in range(num_windows)]
    avg_values = [np.mean(values[i * window_size:(i + 1) * window_size]) for i in range(num_windows)]

    avg_times.append(times[-1])  # замыкаем ступеньку до конца сигнала
    avg_values.append(avg_values[-1])
    return avg_times, avg_values


def moving_average(values, buffer_len):
    result = np.convolve(values, np.ones(buffer_len) / buffer_len, mode='full')
    return result[:len(values)]


def ema_filter(values, k=0.1):
    result = np.zeros_like(values)
    result[0] = values[0]
    for i in range(1, len(values)):
        result[i] = result[i - 1] + (values[i] - result[i - 1]) * k
    return result


# ============ ВИЗУАЛИЗАЦИЯ ============

def plot_filters(time, signal, sample_times, filter1_data, filter2_data,
                  filter1_color, filter2_color, show_windows=False, figsize=FIGSIZE, filename=None):
    plt.figure(figsize=figsize)

    # пунктирные разделители между окнами синхронного среднего — рисуем первыми, на заднем плане
    if show_windows:
        for i in range(1, len(filter1_data[0]) - 1):
            x_pos = filter1_data[0][i]
            y_max = min(filter1_data[1][i - 1], filter1_data[1][i])
            line = plt.plot([x_pos, x_pos], [-5.4, y_max], linewidth=1.5,
                             dash_capstyle='round', color=COLORS['grid'], zorder=1)[0]
            line.set_linestyle('--')
            line.set_dashes([3, 2])

    plt.plot(time, signal, linewidth=2.5, color=COLORS['signal'], zorder=2)

    if show_windows:
        plt.step(filter1_data[0], filter1_data[1], where='post', linewidth=2,
                  color=filter1_color, zorder=3)
    else:
        plt.plot(sample_times, filter1_data, linewidth=2, color=filter1_color, zorder=3)

    plt.plot(sample_times, filter2_data, linewidth=2, color=filter2_color, zorder=3)

    plt.axis('off')
    plt.tight_layout()
    if filename:
        plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


def plot_ema(time, signal, sample_times, ema_values, figsize=FIGSIZE, filename=None):
    plt.figure(figsize=figsize)
    plt.plot(time, signal, linewidth=2.5, color=COLORS['signal'])
    plt.plot(sample_times, ema_values, linewidth=2, color=COLORS['ema'])

    plt.axis('off')
    plt.tight_layout()
    if filename:
        plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


# ============ ГРАФИК 1: синхронное + бегущее среднее ============
time = np.linspace(0, 4, NUM_POINTS)
sample_indices = np.linspace(0, NUM_POINTS - 1, NUM_SAMPLES, dtype=int)

signal1 = create_noisy_signal(time, 'sine')
sample_times = time[sample_indices]
sample_values = signal1[sample_indices]

sync_times, sync_values = sync_average(sample_values, sample_times, WINDOW_SIZE)
moving_values = moving_average(sample_values, MOVING_AVG_LEN)

plot_filters(time, signal1, sample_times, (sync_times, sync_values), moving_values,
             COLORS['sync'], COLORS['moving'], show_windows=True,
             figsize=FIGSIZE, filename='average.svg')

# ============ ГРАФИК 2: EMA-фильтр (синус → меандр) ============
signal2 = create_noisy_signal(time, 'sine_to_square', freq=0.9)
sample_values2 = signal2[sample_indices]
ema_values = ema_filter(sample_values2, EMA_K)

plot_ema(time, signal2, sample_times, ema_values, figsize=FIGSIZE, filename='EMA.svg')