import numpy as np
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(16, 9))
ax.axis('off')

# Диапазон значений "фазы" колеса (0-255)
x = np.linspace(0, 255, 10000)
linewidth = 3
SAT = 255-64


# Векторизованное вычисление RGB компонентов "цветового колеса"
def wheel_to_rgb(phase, sat):
    base = 255 - sat
    k = sat / 85  # наклон вместо жёстко заданного k=3 (при sat=255: k=3)

    r = np.where(phase < 85, 255 - k * phase,
                 np.where(phase < 170, base,
                          base + k * (phase - 170)))

    g = np.where(phase < 85, base + k * phase,
                 np.where(phase < 170, 255 - k * (phase - 85), base))

    b = np.where(phase < 85, base,
                 np.where(phase < 170, base + k * (phase - 85), 255 - k * (phase - 170)))

    return r, g, b


# Вычисление RGB кривых
r, g, b = wheel_to_rgb(x, SAT)

# Построение кривых
ax.plot(x, r, linewidth=linewidth, color="red", label="Red")
ax.plot(x, g, linewidth=linewidth, color="green", label="Green")
ax.plot(x, b, linewidth=linewidth, color="blue", label="Blue")

# Настройка осей
ax.set_ylim(0.5, 256)
ax.set_xlim(0, 261)

# Вертикальные разделительные линии
breakpoints = [85, 170, 255]
for phase in breakpoints:
    line = ax.axvline(phase, ymin=0, ymax=1, linewidth=1.5, color='#040303')
    line.set_linestyle('--')
    line.set_dash_capstyle('round')
    line.set_solid_capstyle('round')
    line.set_dashes([3, 2])

plt.savefig("HSV.svg", bbox_inches='tight', pad_inches=0)
plt.show()