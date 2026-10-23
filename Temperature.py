import numpy as np
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(14, 6))
ax.axis('off')

# Температурный диапазон
x = np.linspace(20, 36, 10000)
linewidth = 3

COLORS = {
    'red':   '#d01717',
    'green': '#00a000',
    'blue':  '#1a53ff',
    'grid':  '#176292',
}


# Векторизованное вычисление RGB компонентов
def temperature_to_rgb(temp):
    """Преобразование температуры в RGB компоненты (0-255)"""
    r = np.where(temp < 28, 0,
                 np.where(temp < 33, 51 * (temp - 28), 255))

    g = np.where(temp < 23, 0,
                 np.where(temp < 28, 51 * (temp - 23),
                          np.where(temp < 33, -51 * (temp - 33), 0)))

    b = np.where(temp < 23, 255,
                 np.where(temp < 28, -51 * (temp - 28), 0))

    return r, g, b


# Вычисление RGB кривых
r, g, b = temperature_to_rgb(x)

# Вертикальные разделительные линии — рисуем первыми, на заднем плане
breakpoints = [23, 28, 33]
for temp in breakpoints:
    line = ax.axvline(temp, ymin=0, ymax=1, linewidth=1.5,
                       color=COLORS['grid'], zorder=1)
    line.set_linestyle('--')
    line.set_dash_capstyle('round')
    line.set_solid_capstyle('round')
    line.set_dashes([3, 2])

# Построение кривых — поверх пунктиров
ax.plot(x, r, linewidth=linewidth, color=COLORS['red'], label="Red", zorder=2)
ax.plot(x, g, linewidth=linewidth, color=COLORS['green'], label="Green", zorder=2)
ax.plot(x, b, linewidth=linewidth, color=COLORS['blue'], label="Blue", zorder=2)

# Настройка осей
ax.set_ylim(0.5, 256)

plt.savefig("HSV_temp.svg", bbox_inches='tight', pad_inches=0)
plt.show()