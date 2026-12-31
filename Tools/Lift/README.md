# Lift

Готовые файлы лежат в [Models/Lift](../../Models/Lift). Сборка нужна только при редактировании генератора.

Запустите из этой папки в Linux с Blender 4.3.2, Python 3, NumPy, Pillow и шрифтами DejaVu Sans.

```sh
python3 textures.py
blender -b --factory-startup --python-exit-code 1 -P build.py
```

Первая команда создаёт текстуры, вторая записывает сцену Blender и GLB в локальную папку `output`. При повторном запуске файлы сборки заменяются. Чтобы сделать снимок, откройте полученную сцену в Blender и нажмите F12.

Для Godot скопируйте [Lift.tscn](../../Models/Lift/Lift.tscn), `LiftMirror.gd` и `LiftMirror.gdshader` из `Models/Lift` рядом с полученным `Lift.glb`. В сцене есть источник света и отражение. Подробности в [описании зеркала](../Entrance#зеркало-в-godot).
