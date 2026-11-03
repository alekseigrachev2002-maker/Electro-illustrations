"""Пересобирает все картинки: очищает output/ и запускает main() каждого файла картинки.
Очистка нужна, чтобы в output/ не оставались svg переименованных или удалённых картинок."""
import importlib
import shutil
from pathlib import Path
import style

NOT_PICTURES = {'style', 'build'}   # файлы без картинок


def picture_modules():
    return sorted(p.stem for p in Path(__file__).parent.glob('*.py') if p.stem not in NOT_PICTURES)


def main():
    shutil.rmtree(style.OUT, ignore_errors=True)
    for name in picture_modules():
        print(name)
        importlib.import_module(name).main()
    print(f'{len(list(style.OUT.glob("*.svg")))} svg в {style.OUT}')


if __name__ == '__main__':
    main()
