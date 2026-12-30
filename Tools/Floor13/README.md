# Сборка «13 этажа»

Запускайте из корня репозитория. Нужны Blender 4.3.2, Python 3, NumPy, SciPy, Pillow и шрифты Liberation из папки `/usr/share/fonts/truetype/liberation`. Скрипты создают карты материалов без исходных видео. Общая библиотека геометрии лежит в [Entrance/primitives.py](../Entrance/primitives.py).

```sh
python Tools/Floor13/shaders.py
python Tools/Floor13/finishes.py
python Tools/Floor13/paper.py
blender -b --factory-startup --python-exit-code 1 -P Tools/Floor13/build.py -- save
blender -b Models/Floor13/Floor13.blend --python-exit-code 1 -P Tools/Floor13/validate.py
blender -b Models/Floor13/Floor13.blend --python-exit-code 1 -P Tools/Entrance/stills.py -- Hall East West Panel Stencil Bank Latch Chute
```

Сборка пишет в `Models/Floor13`. Переменная `MODEL_OUT` принимает абсолютный путь к другой папке. Тест проверяет 3 780 лучей у створок, сплошность пола, проходы, распахнутую дверь, упаковку текстур в Blender и автономность соседнего GLB.
