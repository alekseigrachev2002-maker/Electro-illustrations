from style import *

# ============ ПАРАМЕТРЫ ============
NX, NY = 30, 7                      # клеток
PAD = 0.02                          # поле в клетках, чтобы крайние линии не обрезались
W = 19.375                          # ширина графика, дюймы: как сейчас выходит в svg
H = W * (NY + 2 * PAD) / (NX + 2 * PAD)   # клетки квадратные


# ============ ЗАПУСК ============
def main():
    fig, ax = new_figure(W, H)
    grid(ax, 0, NX, 0, NY, NX, NY)
    ax.set_xlim(-PAD, NX + PAD)
    ax.set_ylim(-PAD, NY + PAD)
    save(fig, 'grid')


if __name__ == '__main__':
    main()
