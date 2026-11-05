from style import *

# ============ ПАРАМЕТРЫ ============
K = np.array([2.28021, 1.19198, 1.11764])   # крутизна экспоненты ВАХ (pn-переход) красного, зелёного, синего, 1/В
U0 = np.array([1.8, 2.2, 2.6])      # напряжение, при котором ток равен I_REF, В
I_REF = 20                          # рабочий ток, мА: пунктир
U_MIN, U_MAX = -1, 5                # окно по напряжению, В
I_MIN, I_MAX = 0, 120               # окно по току, мА
NX, NY = 24, 18                     # клеток по осям; клетки квадратные
NUM_POINTS = 300
I0 = I_REF / (np.exp(K * U0) - 1)   # ток насыщения: кривая проходит через (U0, I_REF)

# ============ ВИД ============
LOOKS = {
    '5.1.2_quiz_vac': {
        'i_ref': ('guide', 'guide'),
        'r':     ('r', 'key'),
        'g':     ('g', 'key'),
        'b':     ('b', 'key'),
    },
}


# ============ МОДЕЛЬ ============
def diode_iv(u, i0, k):
    """ВАХ диода (Шокли): I = I0 (e^(kU) - 1)."""
    return i0 * (np.exp(k * u) - 1)


# ============ РИСОВАНИЕ ============
def draw(pic):
    pic.grid(U_MIN, U_MAX, I_MIN, I_MAX, NX, NY)
    u = np.linspace(U_MIN, U_MAX, NUM_POINTS)
    for ch, i0, k in zip('rgb', I0, K):
        pic.plot(u, diode_iv(u, i0, k), ch)   # выше I_MAX обрезается окном
    pic.plot([0, U_MAX], [I_REF, I_REF], 'i_ref')


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(NX, NY, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
