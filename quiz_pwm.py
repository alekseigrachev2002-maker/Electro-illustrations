from style import *

# ============ ПАРАМЕТРЫ ============
BITS = (0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0)   # уровень на каждом такте
NX, NY = len(BITS), 10   # клеток: по такту на клетку, 10 по высоте; клетки квадратные

# ============ ВИД ============
LOOKS = {
    '5.1.1_quiz_pwm': {
        'pwm': ('result', 'key'),
    },
}


# ============ РИСОВАНИЕ ============
def draw(pic):
    pic.grid(0, NX, 0, 1, NX, NY)
    pic.stairs(BITS, np.arange(NX + 1), 'pwm')


# ============ ЗАПУСК ============
def main():
    for name, looks in LOOKS.items():
        pic = Picture(NX, NY, looks)
        draw(pic)
        pic.save(name)


if __name__ == '__main__':
    main()
