import matplotlib.pyplot as plt
import numpy as np

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 12_000      # разрешение всей временной сетки
PWM_FREQ = 12            # число периодов ШИМ на весь график
MIN_PULSE_FRAC = 0.08    # минимальная доля периода для импульса/паузы
SAMPLES_PER_PERIOD = NUM_POINTS // PWM_FREQ

LO, HI = 0.12, 0.88      # границы сигнала: не доводим до 0 и 1

FIGSIZE = (12.5, 6)
COLORS = {
    'signal': '#007fc1',
    'pwm':    '#f16727',
}


# ============ ФУНКЦИИ ============

def generate_pwm(signal):
    vout = np.zeros_like(signal)
    for n in range(PWM_FREQ):
        start = n * SAMPLES_PER_PERIOD
        duty = signal[start + SAMPLES_PER_PERIOD // 2]  # значение в середине периода

        if duty >= 1 - MIN_PULSE_FRAC:
            high = SAMPLES_PER_PERIOD
        elif duty <= MIN_PULSE_FRAC:
            high = 0
        else:
            high = int(round(duty * SAMPLES_PER_PERIOD))

        vout[start:start + high] = 1
    return vout


def plot_pwm(time, signal, vout, filename):
    plt.figure(figsize=FIGSIZE)
    plt.plot(time, vout, linewidth=2.5, color=COLORS['pwm'])
    plt.plot(time, signal, linewidth=3, color=COLORS['signal'])
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight', pad_inches=0)
    plt.show()


# ============ ГЕНЕРАЦИЯ ДАННЫХ ============
time = np.linspace(0, 1, num=PWM_FREQ * SAMPLES_PER_PERIOD, endpoint=False)
dip = 0.5 * (1 + np.cos(2 * np.pi * time))   # плавная ямка от 1 до 0 и обратно
signal = LO + (HI - LO) * dip

vout = generate_pwm(signal)

# ============ ГРАФИК ============
plot_pwm(time, signal, vout, 'pwm_signal.svg')