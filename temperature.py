from style import *
import signals as sg

# ============ ПАРАМЕТРЫ ============
T_MIN, T_MAX = 20, 36        # диапазон температур, °C
NUM_POINTS = 10_000
BREAKPOINTS = (23, 28, 33)   # изломы кусочной функции
W, H = 10.85, 4.62           # размер графика, дюймы: как сейчас выходит в svg


# ============ РИСОВАНИЕ ============
def draw(ax):
    t = np.linspace(T_MIN, T_MAX, NUM_POINTS)
    for x in BREAKPOINTS:
        vguide(ax, x)
    for ch, y in zip('rgb', sg.temperature_to_rgb(t)):
        line(ax, t, y, C[ch], 'key')
    ax.set_ylim(0.5, 256)


# ============ ЗАПУСК ============
def main():
    fig, ax = new_figure(W, H)
    draw(ax)
    save(fig, 'temperature')


if __name__ == '__main__':
    main()
