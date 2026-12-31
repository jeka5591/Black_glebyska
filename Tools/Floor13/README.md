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

Сборка пишет в `Models/Floor13`. Переменная `MODEL_OUT` принимает абсолютный путь к другой папке. Тест проверяет 3 780 лучей у створок, сплошность пола, проходы, закрытую дверь к мусоропроводу, упаковку текстур в Blender и автономность соседнего GLB.

### Прогулка в Godot 4.7.2

Соберите проект из готовой модели и проверьте проходы и коллизии.

```sh
python Tools/Floor13/package_demo.py --out Floor13_Godot.zip
unzip -q Floor13_Godot.zip -d demo13
godot --headless --path demo13 --import
godot --headless --path demo13 --fixed-fps 60 --script "$PWD/Tools/Floor13/verify.gd"
godot --path demo13
```

[Управление](Walk.txt). Дверь к мусоропроводу входит в неподвижную коллизию. Проверка подводит игрока к ней в трёх точках, подаёт команды с клавиатуры и мыши и проверяет, что створка остаётся на месте и проход заблокирован. Вторая дверь со стеклом на противоположном конце холла постоянно открыта в сторону квартир.

Для экспорта установите шаблоны Godot 4.7.2 и выберите профиль **Windows Desktop**. В версии для загрузки большинство текстур JPEG сжаты при импорте в режиме Lossy с качеством 0,88. Для надписей, дисплеев, документов и пожарного шкафа сохранены исходные настройки импорта. При распространении добавьте лицензию Godot и уведомления о сторонних компонентах.
