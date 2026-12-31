# Ночная глава

Игра находится в [Menu](../../Menu). Её можно открыть отдельно от моделей и скриптов для Blender. Сцена `adventure/Story.tscn` подключает одну камеру от первого лица, интерфейс, комнату и обе площадки лифта.

## Устройство

- `Story.gd` переключает планы камеры, пробуждение, выход к столу, сборы и переезд. Пауза останавливает таймеры, ходьбу, звуки, створки и саму кабину.
- `attic/Bedroom.gd` ставит Женю на кровать, приглушает окно и технику и выключает плафон. Плед, тени жалюзи и тетради создаются при запуске. Исходные GLB комнаты и Жени совпадают с файлами в `Models/Room` и `Models/Chestnut`.
- `Hints.gd` рисует подсказки. В `Keycap.gdshader` преломление меняется от центра к кромке. Шейдер берёт исходное изображение с нулевого уровня детализации. Буква E рисуется после преломления.
- `Street.gd` ведёт от лестницы к домофону и до квартир. Кабина, камера и коллизии движутся вместе. Двери первого этажа закрываются до старта. После остановки те же створки открываются в проём первого лифта на верхней площадке. Второй лифт и дверь к мусоропроводу неподвижны.
- `Panels.gd` находит кнопки по координатам их 3D-моделей, подсвечивает вызов и меняет индикатор этажей. Отражение строит `location/LiftMirror.gd`.
- `VideoSettings.gd` хранит настройки в `user://menu.cfg`. В `adventure/SceneLook.gd` заданы разрешения зеркала, режимы сглаживания и теней. `Finish.gdshader` обрабатывает объёмный свет, контактные тени и цвет до отрисовки интерфейса.
- `ReflectionActor.gd` поворачивает копию модели Жени вместе с камерой. Основная камера исключает слой 19 с персонажем. Камера зеркала исключает стекло и экранный шейдер. Персонаж движется в локальных координатах кабины и следует за ней до верхней площадки.
- `CabinMetal.gdshader` использует шесть проекций пустой закрытой кабины для бликов на стали. Готовая карта входит в проект. Если поменяется отделка, запустите `godot --path Menu --script "$(pwd)/Tools/Story/bake_car.gd"` из корня репозитория в графическом сеансе. После сохранения карты обновите импорт. Зеркало по-прежнему строит отражение с текущей позиции игрока.
- `sounds.py` синтезирует двенадцать эффектов, включая автомобиль, шаги и звуки лифта. Для пересборки нужны NumPy, SciPy и FFmpeg с libvorbis. Все готовые звуки уже есть в проекте.

## Проверки

Выполните из корня репозитория в Godot 4.7.2. Тесты не записывают настройки пользователя.

```sh
godot --headless --path Menu --import
godot --headless --path Menu --fixed-fps 60 --script res://tests/story_test.gd -- --demo-test
godot --headless --path Menu --fixed-fps 60 --script res://tests/story_test.gd -- --demo-test --reverse
godot --path Menu --script res://tests/menu_test.gd -- --demo-test
```

Первый маршрут использует мышь на панелях. Второй меняет порядок сборов и использует обе группы цифровых клавиш. Для проверки меню нужно обычное графическое окно. Переменная окружения `MENU_SHOTS` позволяет сохранять кадры в существующую папку.

В отдельную папку можно распаковать готовый ZIP и проверить его данные тем же тестом. Передайте Godot путь к `Black_Glebyska.pck` через `--main-pack` и абсолютный путь к `Menu/tests/story_test.gd` через `--script`.

## Экспорт

Профиль Windows Desktop требует шаблонов экспорта Godot 4.7.2. Для компактной сборки используйте чистую копию проекта. Команды для Bash из корня репозитория приведены ниже.

```sh
work=$(mktemp -d)
mkdir -p "$work/project" "$work/Black_Glebyska/licenses"
git archive HEAD:Menu | tar -xf - -C "$work/project"
godot --headless --path "$work/project" --import
python3 Tools/Story/desktop_textures.py "$work/project"
godot --headless --path "$work/project" --import
godot --headless --path "$work/project" --export-release "Windows Desktop" "$work/Black_Glebyska/Black_Glebyska.exe"
cp Tools/Story/Readme.txt "$work/Black_Glebyska/"
cp Menu/fonts/*.txt Menu/adventure/attic/LICENSE-MediaPipe.txt "$work/Black_Glebyska/licenses/"
sed -n '/^Contains a modified/,$p' Models/Chestnut/About.txt > "$work/Black_Glebyska/licenses/character-notice.txt"
```

Перед упаковкой добавьте [лицензию Godot](https://github.com/godotengine/godot/blob/4.7.2-stable/LICENSE.txt) и [уведомления о сторонних компонентах](https://github.com/godotengine/godot/blob/4.7.2-stable/COPYRIGHT.txt) в `licenses`. Сохраните рядом EXE и PCK. Сценарий `desktop_textures.py` меняет настройки импорта извлечённых текстур только в указанной копии. Размеры моделей, рисунки меню и мелкий текст на кнопках сохранены.
