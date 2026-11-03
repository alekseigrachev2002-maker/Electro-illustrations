# Electro-illustrations

Графики для методички по Arduino. Запуск любого файла кладёт его картинки в `output/`.

- `style.py` — вид: палитра, толщины линий по ролям, слои, холст, пунктир, сетка, сохранение.
- `signals.py` — модели: EMA, бегущее и синхронное среднее, АЦП, ШИМ, цветовые преобразования, ВАХ.
- остальные файлы — по одному на тему; проверочные начинаются с `quiz_`.

## Толщины и слои

Цвет — какая это величина (одна и та же во всех картинках). Толщина — роль линии в этой картинке:
`key` 3 pt (о чём картинка, поверх), `side` 2 pt (исходный или побочный сигнал), `guide` 1.5 pt (пунктир, всегда сзади), `grid` 1 pt.
Числа заданы для графика шириной 12" на месте 6.2 ед. в Canva. `new_figure(w, h, place)` пересчитывает их под ширину графика и место на странице, поэтому на странице толщины одинаковые везде (у CRT место 3.8).

## Картинки

| Картинка | Файл | Тип | Где в методичке |
| --- | --- | --- | --- |
| adc | adc.py | урок | |
| crt_curve, crt_curve_log | crt.py | урок | |
| crt_gradient_linear, crt_gradient_gamma | crt.py | урок | |
| filters_average, filters_ema | filters.py | урок | |
| grid | grid.py | бланк | |
| palette | palette.py | служебная | |
| pwm | pwm.py | урок | |
| temperature | temperature.py | урок | |
| volume_sound, volume_ema | volume.py | урок | |
| volume_switch_sound, volume_switch_threshold | volume.py | урок | |
| quiz_hsv | quiz_hsv.py | проверочная | |
| quiz_pwm | quiz_pwm.py | проверочная | |
| quiz_vac | quiz_vac.py | проверочная | |
