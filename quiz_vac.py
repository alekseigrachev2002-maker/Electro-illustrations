from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
DEBUG = False                       # True: напечатать k и I0
K = np.array([2.28021, 1.19198, 1.11764])   # крутизна ВАХ красного, зелёного, синего, 1/В
U0 = np.array([1.8, 2.2, 2.6])      # напряжение, при котором ток равен I_REF, В
I_REF = 20                          # рабочий ток, мА: пунктир
U_MIN, U_MAX = -1, 5                # ось напряжения, В
I_MIN, I_MAX = 0, 120               # клетка по оси тока, мА
I_LOW = -2                          # нижний край графика чуть ниже 0, чтобы линия на нуле не обрезалась
NX, NY = 24, 18                     # клеток по осям
NUM_POINTS = 300
W = 12.4                            # ширина графика, дюймы: как сейчас выходит в svg
H = W * NY / NX * (I_MAX - I_LOW) / (I_MAX - I_MIN)   # клетки квадратные
I0 = I_REF / (np.exp(K * U0) - 1)   # ток насыщения: кривая проходит через (U0, I_REF)


# ============ РИСОВАНИЕ ============
def draw(ax):
    u = np.linspace(U_MIN, U_MAX, NUM_POINTS)
    grid(ax, U_MIN, U_MAX, I_MIN, I_MAX, NX, NY)
    for ch, i0, k in zip('rgb', I0, K):
        line(ax, u, sg.diode_iv(u, i0, k), C[ch], 'key')
    guide(ax, [0, U_MAX], [I_REF, I_REF])
    ax.set_ylim(I_LOW, I_MAX)
    ax.set_xlim(U_MIN, U_MAX)


# ============ ЗАПУСК ============
def main():
    if DEBUG:
        print('k:', K, 'I0:', I0)
    fig, ax = new_figure(W, H)
    draw(ax)
    save(fig, 'quiz_vac')


if __name__ == '__main__':
    main()
