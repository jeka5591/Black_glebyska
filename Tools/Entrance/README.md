# Сборка подъезда

Проверено на Linux в Blender 4.3.2. Нужны Python 3, NumPy, SciPy, Pillow и шрифт DejaVu Sans Bold из пакета `fonts-dejavu-core`. Перед сборкой проверьте наличие исходной кабины `Models/Lift/Lift.blend`.

Запускайте команды из корня репозитория. Сборка заменяет модели и описание в `Models/Entrance`. Задайте переменную `MODEL_OUT` и полный путь к исходной кабине в `LIFT_SOURCE`, если хотите записать результат в другую папку.

```sh
(cd Tools/Entrance && python materials.py && python surface.py && python details.py)
blender --factory-startup -b --python-exit-code 1 -P Tools/Entrance/build.py -- save
blender -b Models/Entrance/Entrance.blend --python-exit-code 1 -P Tools/Entrance/validate.py -P Tools/Entrance/intersections.py
```

Скрипты генерируют текстуры локально в `comm` и `maps`. Личные видео для повторной сборки не нужны. В `landing.py` задаются размеры холла, плитка и порталы. В `cabin.py` выполняются установка кабины и синхронизация створок. В `light.py` настроены свет и камеры.

Проверки охватывают свободное сечение проходов, перепад порога, упаковку текстур и пересечения створок на каждом из 61 кадров. Для второго лифта скрипт `validate.py` проверяет 1 260 лучей около направляющих, порога и центрального шва. Все лучи должны упираться в детали лифта.

Для съёмки отдельных кадров и упаковки проекта Godot выполните из корня репозитория

```sh
blender -b Models/Entrance/Entrance.blend --python-exit-code 1 -P Tools/Entrance/stills.py -- Reverse Wear Connected
python Tools/Entrance/package_demo.py --out Entrance_Godot.zip
```

После распаковки архива можно проверить проход туда и обратно. Замените `demo` на путь к папке с `project.godot`. Для проверки игровой версии используйте `Menu` вместо `demo`.

```sh
godot --headless --path demo --import
godot --headless --path demo --fixed-fps 60 --script "$PWD/Tools/Entrance/verify.gd"
godot --headless --path demo --fixed-fps 60 --script "$PWD/Tools/Entrance/verify_mirror.gd"
```


### Зеркало в Godot

В игре открывайте `Entrance.tscn`. Файл `Entrance.glb` хранит геометрию и материалы. Сценарий `LiftMirror.gd` подменяет материал поверхности `Polished mirror` шейдером `LiftMirror.gdshader`. В отдельном `SubViewport` камера отражается относительно плоскости стекла, а границы стекла задают асимметричную проекцию. Слой 20 зарезервирован для самого зеркала, чтобы исключить повторную отрисовку его поверхности. Режим GL Compatibility поддерживается.

При повороте камеры от зеркала, на паузе и при закрытой кабине для игрока в холле отражение не вычисляется. Проверка охватывает проекцию углов стекла, переходы между этими режимами и движение створок.
