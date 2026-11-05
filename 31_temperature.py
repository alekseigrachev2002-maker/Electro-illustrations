from style import *

# ============ ПАРАМЕТРЫ ============
T_MIN, T_MAX = 20, 36        # диапазон температур, °C
NUM_POINTS = 10_000
BREAKPOINTS = (23, 28, 33)   # изломы кусочной функции
W, H = 7, 3

# ============ ВИД ============
LOOKS = {
    '3.1.1_temperature': {
        'breaks': ('guide', 'guide'),
        'r':      ('r', 'key'),
        'g':      ('g', 'key'),
        'b':      ('b', 'key'),
    },
}


# ============ МОДЕЛЬ ============
def temperature_to_rgb(temp):
    """Температура, °C → (r, g, b) 0..255: синий до 23, через зелёный к красному после 33."""
    r = np.where(temp < 28, 0, np.where(temp < 33, 51 * (temp - 28), 255))
    g = np.where(temp < 23, 0,
                 np.where(temp < 28, 51 * (temp - 23), np.where(temp < 33, -51 * (temp - 33), 0)))
    b = np.where(temp < 23, 255, np.where(temp < 28, -51 * (temp - 28), 0))
    return r, g, b


# ============ РИСОВАНИЕ ============
def draw(pic):
    t = np.linspace(T_MIN, T_MAX, NUM_POINTS)
    for x in BREAKPOINTS:
        pic.vline(x, 'breaks')
    for ch, y in zip('rgb', temperature_to_rgb(t)):
        pic.plot(t, np.where(y > 0, y, np.nan), ch)   # нули не рисуем: там ось из Canva
    pic.ax.set_ylim(0, 255)


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(W, H, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
