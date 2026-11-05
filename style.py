"""Вид всех иллюстраций: палитра, толщина линий, холст, кривые по таблице вида, сетка, сохранение."""
import colorsys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.transforms import Bbox, TransformedBbox

# ============ ВЫВОД ============
SHOW = False  # True: показать картинки после сохранения (для просмотра)
OUT = Path(__file__).parent / 'illustrations_svg'  # готовые svg, в git не кладутся

plt.rcParams.update({
    'savefig.transparent': True,  # фон страницы просвечивает сквозь картинку
    'svg.hashsalt': 'electro',  # одинаковые id в svg при повторном запуске
    'svg.fonttype': 'none',  # если появится текст, он останется текстом
})

# ============ ЦВЕТ ============
# Порядок появления величин: синий, оранжевый, красный. Внутри урока величина сохраняет цвет.
C = {
    'signal': '#007fc1',  # первая величина
    'result': '#f16727',  # вторая
    'second': '#d01717',  # третья
    'r': '#d01717', 'g': '#00a000', 'b': '#1a53ff',  # светодиод: каналы цвета
    'guide': '#176292',  # пунктиры и основа градиентов
    'grid': '#d5d5d5',  # клетка
}


def lightness_ramp(base, t, l_min, l_max, saturation=1, brightness=1):
    """Шкала светлоты цвета base: t = 0..1 → светлота l_min..l_max, тон base сохраняется.
    saturation — множитель насыщенности base (0 = серая шкала), brightness — множитель светлоты."""
    h, _, s = colorsys.rgb_to_hls(*to_rgb(base))
    s = min(s * saturation, 1)
    lum = np.clip((l_min + np.clip(t, 0, 1) * (l_max - l_min)) * brightness, 0, 1)
    return [colorsys.hls_to_rgb(h, l, s) for l in lum]


# ============ РАЗМЕРЫ НА СТРАНИЦЕ ============
# Всё задано в размерах страницы: картинка вставляется в Canva без масштабирования смысла.
# Окно — прямоугольник данных, его ширина на странице = place. Вокруг поле MARGIN.
# В Canva полная ширина картинки = place + 2·MARGIN (6.2 см при place = 6).
CM = 1 / 2.54  # дюймов в сантиметре
PLACE = 6  # ширина окна на странице по умолчанию, см
MARGIN = 0.1  # поле с каждой стороны, см

# key — о чём картинка, side — исходный или побочный сигнал, guide — пунктир, grid — клетка
LW = {'key': 0.55, 'side': 0.45, 'guide': 0.3, 'grid': 0.2}  # pt на странице
DASHES = (3, 2)  # в долях толщины линии: штрих растёт вместе с толщиной


# ============ КАРТИНКА ============
class Picture:
    """Одна картинка: окно данных place см в ширину, высота по пропорции w : h, вокруг поле margin.
    margin = 0 — для заливок без линий (градиенты): обрезать нечего, а поле исказило бы пропорции.

    looks = {имя кривой: (цвет, роль)}: цвет — ключ C, роль — ключ LW, роль 'guide' — пунктир.
    Порядок строк = порядок слоёв: первая снизу, последняя сверху.
    Кривая, которой нет в looks, не рисуется; строка, которую код не нарисовал, — ошибка в save.

    Окно = данные, если пределы не заданы явно (ax.set_xlim / set_ylim).
    Линии обрезаются по окну, расширенному на половину своей толщины: линия на краю окна
    видна целиком, а кривая, уходящая за край, кончается по кромке этой линии."""

    def __init__(self, w, h, looks=None, place=PLACE, margin=MARGIN):
        self.w = place * CM  # окно, дюймы
        self.h = self.w * h / w
        m = margin * CM
        fw, fh = self.w + 2 * m, self.h + 2 * m
        self.fig = plt.figure(figsize=(fw, fh))
        self.ax = self.fig.add_axes([m / fw, m / fh, self.w / fw, self.h / fh])
        self.ax.axis('off')
        self.ax.margins(0)
        self.looks = looks or {}
        self.used = set()

    # ---- кривые по таблице вида ----
    def plot(self, x, y, name):
        return self._curve(name, lambda **k: self.ax.plot(x, y, **k)[0])

    def stairs(self, values, edges, name):
        """Ступенька: values[i] на отрезке [edges[i], edges[i+1]], len(edges) = len(values) + 1."""
        return self._curve(name, lambda **k: self.ax.stairs(
            values, edges, baseline=None, fill=False, joinstyle='round', capstyle='projecting', **k))

    def vline(self, x, name):
        """Вертикальная линия на всю высоту окна."""
        return self._curve(name, lambda **k: self.ax.axvline(x, **k))

    def hline(self, y, name):
        """Горизонтальная линия на всю ширину окна."""
        return self._curve(name, lambda **k: self.ax.axhline(y, **k))

    def _curve(self, name, draw):
        if name not in self.looks:
            return None
        self.used.add(name)
        color, role = self.looks[name]
        artist = draw(color=C[color], linewidth=LW[role], zorder=1 + list(self.looks).index(name))
        if role == 'guide':
            artist.set_linestyle((0, DASHES))
            if isinstance(artist, Line2D):
                artist.set_dash_capstyle('round')
            else:
                artist.set_capstyle('round')
        self._clip(artist, LW[role])
        return artist

    def _clip(self, artist, lw):
        """Обрезка по окну, расширенному на половину толщины линии."""
        d = lw / 2 / 72  # дюймы
        dx, dy = d / self.w, d / self.h
        artist.set_clip_box(TransformedBbox(Bbox([[-dx, -dy], [1 + dx, 1 + dy]]), self.ax.transAxes))

    # ---- цветовая полоса ----
    def swatches(self, colors):
        """Полоса одинаковых клеток colors слева направо, окно ровно по ней."""
        n = len(colors)
        # каждая клетка тянется до правого края, следующая ложится поверх:
        # на стыках нет просветов от сглаживания
        for i, color in enumerate(colors):
            self.ax.add_patch(Rectangle((i, 0), n - i, 1, facecolor=color, edgecolor='none', zorder=i))
        self.ax.set_xlim(0, n)
        self.ax.set_ylim(0, 1)

    # ---- клетка ----
    def grid(self, xmin, xmax, ymin, ymax, nx, ny):
        """Клетка nx×ny, окно ровно по ней."""
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        style = dict(color=C['grid'], linewidth=LW['grid'], zorder=0)
        for x in np.linspace(xmin, xmax, nx + 1):
            self._clip(self.ax.axvline(x, **style), LW['grid'])
        for y in np.linspace(ymin, ymax, ny + 1):
            self._clip(self.ax.axhline(y, **style), LW['grid'])

    # ---- сохранение ----
    def save(self, name):
        """Пишет illustrations_svg/name.svg и закрывает фигуру."""
        unused = set(self.looks) - self.used
        if unused:
            raise ValueError(f'{name}: в таблице вида есть {sorted(unused)}, но код такую кривую не рисовал')
        OUT.mkdir(exist_ok=True)
        self.fig.savefig(OUT / f'{name}.svg', metadata={'Date': None})
        if SHOW:
            plt.show()
        plt.close(self.fig)