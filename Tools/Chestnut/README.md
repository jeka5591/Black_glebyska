# Сборка Chestnut

Готовые файлы лежат в [Models/Chestnut](../../Models/Chestnut). Для повторной сборки используйте Blender 4.3.2 с дополнением glTF, Node.js 24 и npm. Запускайте команды в этой папке. Текстуры и подготовленная сетка лица уже есть в `data`. Внешние фотографии не нужны.

```bash
blender -b --factory-startup --python-exit-code 1 -P main.py -- store
npm ci
node small.mjs output/Chestnut.glb
blender -b --factory-startup --python-exit-code 1 -P verify.py -- output/Chestnut.blend output/Chestnut.glb output/Chestnut_Lite.glb
```

Первая команда создаёт сцену, упаковывает карты материалов в Blender, сохраняет файл и экспортирует геометрию для игры. Скрипт Node.js готовит обе версии GLB, вычисляет касательные MikkTSpace, настраивает прозрачность прядей и проверяет формат через Khronos glTF Validator. Скрипт `verify.py` заново открывает три файла и проверяет упаковку, масштаб у пола и пересечения кистей с одеждой.

Чтобы сохранить картинки в `output/stills`, выполните команду ниже. Имена камер можно менять. Кадры в репозитории отрендерены в Cycles с последующим подавлением шума Open Image Denoise. Вид мелких волосков и уровень шума зависят от настроек рендера.

```bash
blender -b output/Chestnut.blend --python-exit-code 1 -P stills.py -- Portrait Full Hands
```

Параметры окружения для `stills.py` включают `SAMPLES` (64), `SCALE_PERCENT` (100) и `DENOISE` (включите значением 1 в сборке Blender с поддержкой удаления шума). Камеры хранят ширину и высоту в пользовательских свойствах.

## Как изменить модель

- В `sculpt.py` задаются пропорции лица в миллиметрах, в `features.py` строятся голова, уши, веки, глаза и шея. Оправа находится в `optics.py`.
- В `curls.py` описаны локоны и волосы Cycles. Скрипт `gamehair.py` добавляет к игровым локонам полосы с альфа-маской.
- В `coat.py`, `hands.py`, `joggers.py` и `boots.py` настроены одежда, руки и обувь. После правок рукавов и кистей запустите проверку, приведённую выше.
- Скрипт `pose.py` меняет позу, а `light.py` управляет камерами и светом.

При изменении формы лица или алгоритмов создания текстур перед сборкой обновите файлы в `data`. Для этого нужны Python 3.12, NumPy, SciPy и Pillow.

```bash
python -m pip install numpy scipy pillow
python sculpt.py
python pigments.py
python fibre.py
python cloth.py
```

Происхождение базовой топологии лица описано в [About.txt](About.txt). Условия использования приведены в [LICENSE-MediaPipe.txt](LICENSE-MediaPipe.txt).
