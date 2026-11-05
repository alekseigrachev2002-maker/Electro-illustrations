from style import *

# ============ ПАРАМЕТРЫ ============
PERIODS = 10               # число периодов ШИМ на весь график
SAMPLES_PER_PERIOD = 1000  # разрешение внутри периода
MIN_PULSE_FRAC = 0.08      # импульс или пауза короче этой доли периода не выводятся
LO, HI = 0.12, 0.88        # границы заполнения: не доводим до 0 и 1, чтобы были видны импульсы
W, H = 12, 5.5

# ============ ВИД ============
LOOKS = {
    '1.3.1_pwm': {
        'pwm':  ('result', 'side'),
        'duty': ('signal', 'key'),   # яркость, которую «видит» глаз
    },
}


# ============ МОДЕЛЬ ============
def pwm(duty):
    """ШИМ из заполнения duty (0..1), PERIODS периодов на всю длину.
    Заполнение берётся в середине периода; импульс или пауза короче MIN_PULSE_FRAC периода
    не выводятся (как у реального таймера)."""
    spp = len(duty) // PERIODS
    out = np.zeros(len(duty))
    for n in range(PERIODS):
        start = n * spp
        d = duty[start + spp // 2]
        if d >= 1 - MIN_PULSE_FRAC:
            high = spp
        elif d <= MIN_PULSE_FRAC:
            high = 0
        else:
            high = int(round(d * spp))
        out[start:start + high] = 1
    return out


# ============ РИСОВАНИЕ ============
def draw(pic):
    t = np.linspace(0, 1, PERIODS * SAMPLES_PER_PERIOD, endpoint=False)
    duty = LO + (HI - LO) * 0.5 * (1 + np.cos(2 * np.pi * t))   # плавная ямка от HI до LO и обратно
    pic.plot(t, pwm(duty), 'pwm')
    pic.plot(t, duty, 'duty')


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(W, H, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
