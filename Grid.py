import numpy as np
import matplotlib.pyplot as plt


def create_grid_checkered(xmin, xmax, ymin, ymax, nx, ny, figsize, linewidth=2):
    x_range = xmax - xmin
    y_range = ymax - ymin
    ratio = (y_range / ny) / (x_range / nx)

    width = x_range
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect(1 / ratio)
    ax.set_xlim(xmin-0.02, xmax+0.02)
    ax.set_ylim(ymin-0.02, ymax+0.02)
    for i in np.linspace(xmin, xmax, nx + 1):
        plt.axvline(i, color="#d5d5d5", linestyle='-', linewidth=linewidth)
    for i in np.linspace(ymin, ymax, ny + 1):
        plt.axhline(i, color="#d5d5d5", linestyle='-', linewidth=linewidth)


def create_grid_points(xmin, xmax, ymin, ymax, nx, ny, figsize, markersize=3):
    x_range = xmax - xmin
    y_range = ymax - ymin
    ratio = (y_range / ny) / (x_range / nx)
    width = x_range
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect(1 / ratio)
    ax.set_xlim(xmin - 0.1, xmax + 0.1)
    ax.set_ylim(ymin - 0.1, ymax + 0.1)
    x_points = np.linspace(xmin, xmax, nx + 1)
    y_points = np.linspace(ymin, ymax, ny + 1)
    X, Y = np.meshgrid(x_points, y_points)

    plt.scatter(X, Y, color="#252525", s=markersize ** 2, marker='.', edgecolors='none')

x = 30
y = 7
create_grid_checkered(0, x, 0, y, x, y, (25, 50))
plt.axis('off')
plt.savefig("grid6.svg", bbox_inches='tight', pad_inches=0)
plt.show()