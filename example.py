import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

a, b, h = 2.25, 0.75, 0.25      # полуоси эллипса и ПРЕУВЕЛИЧЕННАЯ толщина
beta = np.radians(30)           # преувеличенный угол отклонения

def sample(ax):
    th = np.linspace(0, 2*np.pi, 120)
    # боковая стенка
    T, Z = np.meshgrid(th, [0, h])
    ax.plot_surface(a*np.cos(T), b*np.sin(T), Z, color='#b8c4d6', alpha=0.5, linewidth=0)
    # верхнее основание
    r, T = np.meshgrid(np.linspace(0, 1, 2), th)
    ax.plot_surface(a*r*np.cos(T), b*r*np.sin(T), h+0*r, color='#9fb0c8', alpha=0.6, linewidth=0)
    # полоска накачки: x∈[-0.1, 0.1] поперёк (вдоль y), на верхней грани
    yy = b*0.98
    strip = [[(-0.1, -yy, h), (0.1, -yy, h), (0.1, yy, h), (-0.1, yy, h)]]
    ax.add_collection3d(Poly3DCollection(strip, color='goldenrod', alpha=0.9))
    ax.set_box_aspect((2*a, 2*b, 2.2)); ax.set_axis_off()

def arrow(ax, p, v, c, lab=None, ls=1.0):
    ax.quiver(*p, *v, color=c, arrow_length_ratio=0.15, linewidth=2)
    if lab: ax.text(*(np.add(p, v)*1.0), lab, color=c, fontsize=12)

fig = plt.figure(figsize=(13, 5))
phi = np.linspace(0, 2*np.pi, 100)
p0 = np.array([0, 0, h])

# --- Панель 1: поле перпендикулярно плоскости ---
ax = fig.add_subplot(121, projection='3d'); sample(ax)
arrow(ax, p0, (0, 0, 1.6), 'tab:red', 'H')
M = np.array([np.sin(beta), 0, np.cos(beta)])
arrow(ax, p0, M*1.4, 'tab:blue', 'M')
ax.plot(p0[0]+1.4*np.sin(beta)*np.cos(phi),       # конус прецессии
        p0[1]+1.4*np.sin(beta)*np.sin(phi),
        p0[2]+1.4*np.cos(beta)+0*phi, 'b--', lw=1)
for s in (+1, -1):                                  # k в плоскости основания
    arrow(ax, (s*0.6, 0, h), (s*0.9, 0, 0), 'tab:green', 'k' if s > 0 else None)
ax.set_title('Перпендикулярно намагниченная плёнка')

# --- Панель 2: поле в плоскости (вдоль x) ---
ax = fig.add_subplot(122, projection='3d'); sample(ax)
arrow(ax, (-a, 0, h), (1.2, 0, 0), 'tab:red', 'H')
Mv = np.array([np.cos(beta), np.sin(beta), 0])
arrow(ax, p0, Mv*1.4, 'tab:blue', 'M')
ax.plot(p0[0]+1.4*np.cos(beta)+0*phi,
        p0[1]+1.4*np.sin(beta)*np.cos(phi),
        p0[2]+1.4*np.sin(beta)*np.sin(phi), 'b--', lw=1)
ax.set_title('Плёнка, намагниченная в плоскости')

plt.tight_layout(); plt.show()