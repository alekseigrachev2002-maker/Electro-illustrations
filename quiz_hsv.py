from style import *

# ============ ПАРАМЕТРЫ ============
NUM_POINTS = 10_000
SAT = 255 - 64                # размах канала: каналы не опускаются ниже 64
BREAKPOINTS = (85, 170, 255)  # трети колеса
W, H = 7, 4

# ============ ВИД ============
LOOKS = {
    '5.3.1_quiz_hsv': {
        'breaks': ('guide', 'guide'),
        'r':      ('r', 'key'),
        'g':      ('g', 'key'),
        'b':      ('b', 'key'),
    },
}


# ============ МОДЕЛЬ ============
def wheel_to_rgb(phase):
    """Цветовое колесо 0..255 → (r, g, b) 0..255. При SAT = 255 наклон 3."""
    base = 255 - SAT
    k = SAT / 85
    r = np.where(phase < 85, 255 - k * phase,
                 np.where(phase < 170, base, base + k * (phase - 170)))
    g = np.where(phase < 85, base + k * phase,
                 np.where(phase < 170, 255 - k * (phase - 85), base))
    b = np.where(phase < 85, base,
                 np.where(phase < 170, base + k * (phase - 85), 255 - k * (phase - 170)))
    return r, g, b


# ============ РИСОВАНИЕ ============
def draw(pic):
    phase = np.linspace(0, 255, NUM_POINTS)
    for x in BREAKPOINTS:
        pic.vline(x, 'breaks')
    for ch, y in zip('rgb', wheel_to_rgb(phase)):
        pic.plot(phase, y, ch)
    pic.ax.set_ylim(0, 255)   # от нуля: видно, что каналы не опускаются ниже 64


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(W, H, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
