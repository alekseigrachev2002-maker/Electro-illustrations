from style import *

# ============ ПАРАМЕТРЫ ============
NX, NY = 30, 7   # клеток; окно NX : NY, клетки квадратные


# ============ ЗАПУСК ============
def main():
    pic = Picture(NX, NY)
    pic.grid(0, NX, 0, NY, NX, NY)
    pic.save('5.0.0_grid')


if __name__ == '__main__':
    main()
