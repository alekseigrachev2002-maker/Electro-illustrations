from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
PERIODS = 10               # число периодов ШИМ на весь график
SAMPLES_PER_PERIOD = 1000  # разрешение внутри периода
MIN_PULSE_FRAC = 0.08      # импульс или пауза короче этой доли периода не выводятся
LO, HI = 0.12, 0.88        # границы сигнала: не доводим до 0 и 1, чтобы были видны импульсы
W, H = 12, 5.5


# ============ РИСОВАНИЕ ============
def draw(ax):
    t = np.linspace(0, 1, PERIODS * SAMPLES_PER_PERIOD, endpoint=False)
    duty = LO + (HI - LO) * 0.5 * (1 + np.cos(2 * np.pi * t))   # плавная ямка от HI до LO и обратно
    line(ax, t, sg.pwm(duty, PERIODS, MIN_PULSE_FRAC), C['result'], 'side')
    line(ax, t, duty, C['signal'], 'key')   # ключевая: яркость, которую «видит» глаз


# ============ ЗАПУСК ============
def main():
    fig, ax = new_figure(W, H)
    draw(ax)
    save(fig, 'pwm')


if __name__ == '__main__':
    main()
