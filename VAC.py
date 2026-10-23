import numpy as np
import matplotlib.pyplot as plt


def create_grid(xmin, xmax, ymin, ymax, nx, ny, figsize, linewidth=1):
    """Создает кастомную координатную сетку с правильным соотношением сторон"""
    x_range = xmax - xmin
    y_range = ymax - ymin
    ratio = (y_range / ny) / (x_range / nx)

    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect(1 / ratio)  # Ключевая строка для правильных пропорций!
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    # Вертикальные линии сетки
    for x in np.linspace(xmin, xmax, nx + 1):
        plt.axvline(x, color="#d5d5d5", linestyle='-', linewidth=linewidth)

    # Горизонтальные линии сетки
    for y in np.linspace(ymin, ymax, ny + 1):
        plt.axhline(y, color="#d5d5d5", linestyle='-', linewidth=linewidth)


# Параметры кривых
k = np.array([2.28021, 1.19198, 1.11764])
U0 = np.array([1.8, 2.2, 2.6])
I0 = 20 / (np.exp(k * U0) - 1)  # Векторизованное вычисление

print("k:", k)
print("I0:", I0)

# Генерация данных
U = np.linspace(-1, 5, 300)
I = [I0[i] * (np.exp(k[i] * U) - 1) for i in range(3)]  # Здесь цикл оправдан

# Создание сетки и настройка
create_grid(-1, 5, 0, 120, 24, 18, (16, 16))
plt.axis('off')

# Построение кривых
colors = ["blue", "green", "red"]
for i in range(3):
    plt.plot(U, I[i], linewidth=3, color=colors[2 - i])  # Обратный порядок

# Горизонтальная пунктирная линия
U_horizontal = np.linspace(0, 5, 300)
line, = plt.plot(U_horizontal, np.full(len(U_horizontal), 20),
                 linewidth=2, color='#176292')
line.set_linestyle('--')
line.set_dash_capstyle('round')
line.set_solid_capstyle('round')
line.set_dashes([3, 2])

# Окончательная настройка осей
plt.ylim(-2, 120)
plt.xlim(-1, 5)

plt.savefig("RGB.svg", bbox_inches='tight', pad_inches=0)
plt.show()