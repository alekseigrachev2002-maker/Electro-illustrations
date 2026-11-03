"""Вид всех иллюстраций: палитра, толщина линий, холст, кривые по таблице вида, сетка, сохранение.
Физики здесь нет, она в signals.py."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# ============ ВЫВОД ============
SHOW = False                            # True: показать картинки после сохранения (для просмотра)
OUT = Path(__file__).parent / 'output'  # готовые картинки, в git не кладутся
FORMATS = ('svg',)                      # можно ('svg', 'png')
PNG_DPI = 200

plt.rcParams.update({
    'savefig.transparent': True,      # фон страницы просвечивает сквозь картинку
    'svg.hashsalt': 'electro',        # одинаковые id в svg при повторном запуске
    'svg.fonttype': 'none',           # если появится текст, он останется текстом
})

# ============ ЦВЕТ ============
C = {
    'signal': '#007fc1',   # цвета кривых на графиках
    'result': '#f16727',
    'second': '#d01717',
    'r': '#d01717', 'g': '#00a000', 'b': '#1a53ff',   # светодиод: каналы цвета
    'guide': '#176292',    # вспомогательное: пунктиры и основа градиентов
    'grid':  '#d5d5d5',    # клетка
}

# ============ ТОЛЩИНА ЛИНИЙ ============
# key — главная кривая картинки, side — побочная, guide — пунктир, grid — клетка.
# Числа (pt) заданы для эталонной картинки: график видимой шириной REF_FIG_W дюймов,
# который в Canva занимает REF_PLACE единиц. Видимая ширина — от первой точки линии до последней.
# Canva сжимает картинку вместе с линиями, поэтому у более широкого графика линия
# на странице выглядела бы тоньше. new_figure пересчитывает толщину под реальную ширину
# графика и его место на странице, чтобы на странице линии были одинаковыми у всех картинок.
REF_FIG_W = 12
REF_PLACE = 6
LW = {'key': 3, 'side': 2, 'guide': 1.5, 'grid': 1}

DASHES = (3, 2)      # в долях толщины линии: штрих растёт вместе с lw
MARGIN_PT = 5        # поле вокруг осей, чтобы толстые линии у края не обрезались


# ============ ХОЛСТ ============
def new_figure(w, h, place=REF_PLACE, looks=None):
    """Оси ровно w×h дюймов (сам график), вокруг поле MARGIN_PT.
    w — видимая ширина графика: по x оси впритык к данным, если xlim не задан явно.
    place — та же видимая ширина на странице в единицах Canva: от неё зависит толщина линий.
    looks — таблица вида кривых этой картинки, см. plot."""
    m = MARGIN_PT / 72
    fig = plt.figure(figsize=(w + 2 * m, h + 2 * m))
    ax = fig.add_axes([m / (w + 2 * m), m / (h + 2 * m), w / (w + 2 * m), h / (h + 2 * m)])
    ax.axis('off')
    ax.margins(x=0)   # без пустого поля по бокам: w = видимая ширина
    ax.lw_scale = w / REF_FIG_W * REF_PLACE / place
    ax.looks, ax.used = looks or {}, set()
    return fig, ax


def lw(ax, role):
    """Толщина линии роли role так, чтобы на странице она была одинаковой во всех картинках."""
    return LW[role] * ax.lw_scale


# ============ КРИВЫЕ ПО ТАБЛИЦЕ ВИДА ============
# looks = {имя кривой: (цвет, толщина)} лежит в файле картинки.
# Цвет — имя из C, толщина — ключ из LW. Толщина 'guide' всегда значит пунктир.
# Порядок строк = порядок слоёв: первая строка снизу, последняя сверху.
# Нет строки — кривая не рисуется; строка, которую код не использовал, — ошибка в save().
def plot(ax, x, y, name, **kw):
    return _curve(ax, lambda **k: ax.plot(x, y, **k)[0], name, **kw)


def stairs(ax, x, y, name, where='post', **kw):
    return _curve(ax, lambda **k: ax.step(x, y, where=where, **k)[0], name, **kw)


def vline(ax, x, name, **kw):
    """Вертикальная линия на всю высоту осей."""
    return _curve(ax, lambda **k: ax.axvline(x, **k), name, **kw)


def hline(ax, y, name, **kw):
    """Горизонтальная линия на всю ширину осей."""
    return _curve(ax, lambda **k: ax.axhline(y, **k), name, **kw)


def _curve(ax, draw, name, **kw):
    if name not in ax.looks:
        return None
    ax.used.add(name)
    color, role = ax.looks[name]
    if role == 'guide':
        kw['dash_capstyle'] = 'round'
    ln = draw(color=C[color], linewidth=lw(ax, role), zorder=1 + list(ax.looks).index(name), **kw)
    if role == 'guide':
        ln.set_dashes(DASHES)
    return ln


# ============ СЕТКА ============
def grid(ax, xmin, xmax, ymin, ymax, nx, ny):
    """Клетка nx×ny на прямоугольнике данных; оси растягиваются ровно на него."""
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    for x in np.linspace(xmin, xmax, nx + 1):
        ax.axvline(x, color=C['grid'], linewidth=lw(ax, 'grid'), zorder=0, clip_on=False)
    for y in np.linspace(ymin, ymax, ny + 1):
        ax.axhline(y, color=C['grid'], linewidth=lw(ax, 'grid'), zorder=0, clip_on=False)


# ============ СОХРАНЕНИЕ ============
def save(fig, name):
    """Пишет out/name.svg (и png, если он есть в FORMATS) и закрывает фигуру."""
    unused = set(fig.axes[0].looks) - fig.axes[0].used
    if unused:
        raise ValueError(f'{name}: в таблице вида есть {sorted(unused)}, но код такую кривую не рисовал')
    OUT.mkdir(exist_ok=True)
    for fmt in FORMATS:
        fig.savefig(OUT / f'{name}.{fmt}', dpi=PNG_DPI, metadata={'Date': None} if fmt == 'svg' else None)
    if SHOW:
        plt.show()
    plt.close(fig)