"""Модели: фильтры, АЦП, ШИМ, цветовые преобразования, ВАХ.
Здесь нет matplotlib: всё можно посчитать и проверить без рисования."""
import numpy as np


# ============ ФИЛЬТРЫ ============
def ema(x, k):
    """Экспоненциальное среднее: y += (x - y) * k. Цикл оставлен, он читается как формула с урока."""
    y = np.zeros(len(x))
    s = float(x[0])
    for i in range(len(x)):
        s = s + (x[i] - s) * k
        y[i] = s
    return y


def ema_tau(k, dt):
    """Постоянная времени EMA, с: за tau ступенька проходит 1 - 1/e."""
    return -dt / np.log(1 - k)


def moving_average(x, n):
    """Бегущее среднее по n последним отсчётам; до n-го отсчёта буфер добит нулями."""
    return np.convolve(x, np.ones(n) / n, mode='full')[:len(x)]


def block_average(x, t, n):
    """Синхронное среднее по окнам из n отсчётов. Возвращает ступеньку (t, y),
    замкнутую до конца сигнала."""
    m = len(x) // n
    y = np.asarray(x)[:m * n].reshape(m, n).mean(1)
    tt = np.asarray(t)[:m * n:n]
    return np.append(tt, t[-1]), np.append(y, y[-1])


# ============ АЦП ============
def to_levels(x, vmin, vmax, levels):
    """Перевод напряжения в шкалу уровней 0..levels (дробная)."""
    return (x - vmin) / (vmax - vmin) * levels


def quantize(x_lv, levels):
    """Номер уровня АЦП: целое от 0 до levels - 1."""
    return np.floor(np.clip(x_lv, 0, levels - 1e-9))


# ============ ШИМ ============
def pwm(duty, periods, min_frac):
    """ШИМ из сигнала скважности duty (0..1), periods периодов на всю длину.
    Скважность берётся в середине периода; импульс или пауза короче min_frac периода
    не выводятся (как у реального таймера)."""
    spp = len(duty) // periods
    out = np.zeros(len(duty))
    for n in range(periods):
        start = n * spp
        d = duty[start + spp // 2]
        if d >= 1 - min_frac:
            high = spp
        elif d <= min_frac:
            high = 0
        else:
            high = int(round(d * spp))
        out[start:start + high] = 1
    return out


# ============ ЦВЕТ ============
def wheel_to_rgb(phase, sat):
    """Цветовое колесо 0..255 → (r, g, b) 0..255. sat — размах канала, при sat=255 наклон 3."""
    base = 255 - sat
    k = sat / 85
    r = np.where(phase < 85, 255 - k * phase,
                 np.where(phase < 170, base, base + k * (phase - 170)))
    g = np.where(phase < 85, base + k * phase,
                 np.where(phase < 170, 255 - k * (phase - 85), base))
    b = np.where(phase < 85, base,
                 np.where(phase < 170, base + k * (phase - 85), 255 - k * (phase - 170)))
    return r, g, b


def temperature_to_rgb(temp):
    """Температура, °C → (r, g, b) 0..255: синий до 23, через зелёный к красному после 33."""
    r = np.where(temp < 28, 0, np.where(temp < 33, 51 * (temp - 28), 255))
    g = np.where(temp < 23, 0,
                 np.where(temp < 28, 51 * (temp - 23), np.where(temp < 33, -51 * (temp - 33), 0)))
    b = np.where(temp < 23, 255, np.where(temp < 28, -51 * (temp - 28), 0))
    return r, g, b


# ============ ДИОД ============
def diode_iv(u, i0, k):
    """ВАХ диода (Шокли): I = I0 (e^(kU) - 1)."""
    return i0 * (np.exp(k * u) - 1)
