from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 10_000
SAT = 255 - 64               # размах канала: каналы не опускаются ниже 64
BREAKPOINTS = (85, 170, 255)  # трети колеса
W, H = 12.4, 6.93            # размер графика, дюймы: как сейчас выходит в svg


# ============ РИСОВАНИЕ ============
def draw(ax):
    phase = np.linspace(0, 255, NUM_POINTS)
    for x in BREAKPOINTS:
        vguide(ax, x)
    for ch, y in zip('rgb', sg.wheel_to_rgb(phase, SAT)):
        line(ax, phase, y, C[ch], 'key')
    ax.set_xlim(0, 261)
    ax.set_ylim(0.5, 256)


# ============ ЗАПУСК ============
def main():
    fig, ax = new_figure(W, H)
    draw(ax)
    save(fig, 'quiz_hsv')


if __name__ == '__main__':
    main()
