from style import *

# ============ ПАРАМЕТРЫ ============
BITS = (0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0)   # уровень на каждом такте
NX, NY = len(BITS) - 1, 10          # клеток: по такту на клетку, 10 по высоте
Y_PAD = 0.05                        # поле сверху и снизу, чтобы линия на 0 и 1 не обрезалась
W = 11.7                            # ширина графика, дюймы: как сейчас выходит в svg
H = W * NY / NX * (1 + 2 * Y_PAD)   # клетки квадратные


# ============ РИСОВАНИЕ ============
def draw(ax):
    grid(ax, 0, NX, 0, 1, NX, NY)
    step(ax, np.arange(len(BITS)), BITS, C['result'], 'key', where='pre')
    ax.set_ylim(-Y_PAD, 1 + Y_PAD)


# ============ ЗАПУСК ============
def main():
    fig, ax = new_figure(W, H)
    draw(ax)
    save(fig, 'quiz_pwm')


if __name__ == '__main__':
    main()
