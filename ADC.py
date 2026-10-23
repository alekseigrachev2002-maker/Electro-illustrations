import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 10_000
LEVELS = 16
W, H = 13, 6
MARGIN_PT = 5

COLORS = {
    'signal': '#007fc1',
    'sampled': '#f16727',
    'grid': '#176292',
}

# ============ СИГНАЛ ============
time = np.linspace(-0.1, 0.95, NUM_POINTS)


def raw_signal(t):
    base = 0.75 * np.sin(4 * np.pi * t) + 1.5 * np.sin(0.5 * np.pi * t) + 0.25 * np.sin(16 * np.pi * t)
    spike1 = 0.3 * np.exp(-((t - (-0.02)) ** 2) / (2 * 0.003 ** 2))
    spike2 = -0.11 * np.exp(-((t - 0.233) ** 2) / (2 * 0.004 ** 2))
    spike3 = 0.6 * np.exp(-((t - 0.4826) ** 2) / (2 * 0.006 ** 2))
    spike4 = -0.4 * np.exp(-((t - 0.8) ** 2) / (2 * 0.005 ** 2))
    return base + spike1 + spike2 + spike3 + spike4


# ============ КВАНТОВАНИЕ ============
def generate_adc(time, vsin):
    cell_side = H / LEVELS
    n_cols_full = int(W // cell_side)
    dt = cell_side * (time[-1] - time[0]) / W

    sample_times = time[0] + dt * np.arange(n_cols_full)
    vsamp = raw_signal(sample_times)

    vmin, vmax = vsin.min(), vsin.max()
    vsin_lv = (vsin - vmin) / (vmax - vmin) * LEVELS
    vsamp_lv = (vsamp - vmin) / (vmax - vmin) * LEVELS

    samples = np.floor(np.clip(vsamp_lv, 0, LEVELS - 1e-9))

    x_step = np.append(sample_times, time[-1])
    y_step = np.append(samples, samples[-1])

    return vsin_lv, sample_times, samples, x_step, y_step, vmin, vmax


# ============ ВЫНОСКИ ============
def dashed(ax, xs, ys, toBuild=True):
    if not toBuild:
        return None
    line, = ax.plot(xs, ys, linewidth=1, color=COLORS['grid'], clip_on=False)
    line.set_dashes([3, 2])
    line.set_dash_capstyle('round')
    return line


def dashed_core(ax, t0, time, vmin, vmax, toBuild=True):
    sig = (raw_signal(t0) - vmin) / (vmax - vmin) * LEVELS
    lvl = np.floor(np.clip(sig, 0, LEVELS - 1e-9))
    dashed(ax, [t0, t0], [0, sig], toBuild=toBuild)
    dashed(ax, [time[0], t0], [lvl, lvl], toBuild=toBuild)
    return sig, lvl


def dashed_all(ax, sample_times, time, vmin, vmax, toBuild=True):
    for t0 in sample_times:
        dashed_core(ax, t0, time, vmin, vmax, toBuild=toBuild)


def debug_index_label(ax, i, sample_times, samples, show=True):
    if not show:
        return
    t0 = sample_times[i]
    lvl = samples[i]
    ax.text(t0, lvl - 0.3, str(i), fontsize=7, color=COLORS['sampled'], ha='center', va='top')


# ============ ГРАФИК ============
def plot_adc(time, vsin_lv, x_step, y_step, sample_times, samples, vmin, vmax, manual_points, filename, debug=False):
    margin_in = MARGIN_PT / 72
    fig = plt.figure(figsize=(W + 2 * margin_in, H + 2 * margin_in))
    ax = fig.add_axes([
        margin_in / (W + 2 * margin_in),
        margin_in / (H + 2 * margin_in),
        W / (W + 2 * margin_in),
        H / (H + 2 * margin_in),
    ])
    ax.set_xlim(time[0], time[-1])
    ax.set_ylim(0, LEVELS)

    for t0 in manual_points:
        dashed_core(ax, t0, time, vmin, vmax)

    for i in range(len(sample_times)):
        debug_index_label(ax, i, sample_times, samples, debug)

    ax.plot(time, vsin_lv, linewidth=2.5, color=COLORS['signal'], clip_on=False)
    ax.step(x_step, y_step, where='post', linewidth=3, color=COLORS['sampled'], clip_on=False)

    ax.axis('off')
    plt.savefig(filename)
    plt.show()


# ============ ГЕНЕРАЦИЯ ДАННЫХ ============
vsin = raw_signal(time)

vsin_lv, sample_times, samples, x_step, y_step, vmin, vmax = generate_adc(time, vsin)

MANUAL_POINTS = [sample_times[11], sample_times[25]]
plot_adc(time, vsin_lv, x_step, y_step, sample_times, samples, vmin, vmax, MANUAL_POINTS, 'adc.svg', False)
