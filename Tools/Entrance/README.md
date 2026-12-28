## Повторная сборка входной двери

Нужны Blender 4.3.2, Python, NumPy, SciPy, Pillow и шрифт DejaVu Sans Bold из пакета fonts-dejavu-core. Команды для Linux выполняются в корне репозитория и перезаписывают файлы в `Models/Entrance`.

```sh
(cd Tools/Entrance && python surface.py && python materials.py)
blender --factory-startup -b --python-exit-code 1 -P Tools/Entrance/build.py -- save
```
