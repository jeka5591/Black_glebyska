## Повторная сборка Plum

Выполните из корня репозитория в отдельной рабочей копии. Скрипты перезапишут модели в `Models/Plum`. Требуются Python с NumPy, SciPy, Pillow и Blender 4.3.2.

```sh
(cd Tools/Plum && python shape.py)
blender --factory-startup -b --python-exit-code 1 -P Tools/Plum/build.py -- save
```
