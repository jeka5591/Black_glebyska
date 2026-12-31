# Black_glebyska

## Игра для Windows

**[Скачать Black Glebyska для Windows 10 и 11, 64 бита](https://github.com/jeka5591/Black_glebyska/raw/refs/tags/windows-x64-v0.4.1/Black_Glebyska_Windows_x64.zip)** · ZIP, 98,7 МБ · версия 0.4.1

[Скачать предыдущую версию 0.4.0 для Windows x64](https://github.com/jeka5591/Black_glebyska/raw/refs/tags/windows-x64-v0.4.0/Black_Glebyska_Windows_x64.zip)

Распакуйте архив целиком и запустите `Black_Glebyska.exe`. Оставьте `Black_Glebyska.pck` рядом с программой. Устанавливать Godot не нужно. У сборки нет цифровой подписи.

В начале главы Женя спит лицом к стене. Камера приближается к его затылку. Когда на экране появятся звёзды над подушкой, нажмите **E**, чтобы встать. В подсказках, списке вещей, паузе и настройках стекло преломляет фон без размытия. Буквы и значки остаются чёткими.

Повернитесь к зеркалу в лифте и сделайте пару шагов. В отражении Женя двигает руками, сгибает колени и переносит вес с ноги на ногу. Чтобы увидеть ноги, отойдите к панели и слегка опустите взгляд. **WASD** или стрелки позволяют отойти от панели и ходить по кабине во время поездки. [Посмотреть ходьбу Жени в зеркале](https://github.com/jeka5591/Black_glebyska/raw/refs/heads/main/Screenshots/Story/WalkInMirror.mp4) · MP4, 3 с.

В главном меню откройте **Настройки → Графика**. Во время игры нажмите **Esc → Графика**. Результат виден сразу, пока игра на паузе. По умолчанию выбрано высокое качество. На мощном ПК можно включить «Ультра».

| Женя в зеркале | Настройки в паузе |
| --- | --- |
| [![Женя в кабине](Screenshots/Story/Stride.png)](Screenshots/Story/Stride.png) | [![Графика](Screenshots/Story/Preview.png)](Screenshots/Story/Preview.png) |

После пробуждения сходите поесть, соберите рюкзак и наденьте форму. После поездки на машине наберите **1950** на домофоне. Вызовите первый лифт слева, войдите в кабину и выберите **13** на панели. На верхней площадке можно дойти до квартир.

Ходьба — **WASD** или стрелки. Осмотр — мышь. Действие — **E** или левая кнопка мыши. Цифры можно набирать на клавиатуре и на самих панелях. **Esc** открывает паузу.

[Главное меню](https://github.com/jeka5591/Black_glebyska/blob/windows-x64-v0.4.1/Menu.png) · [Управление и исходники Godot](Menu) · [SHA-256](https://github.com/jeka5591/Black_glebyska/blob/windows-x64-v0.4.1/SHA256SUMS.txt)

[Все кадры из игры](Screenshots/Story) · [Заставка](Screenshots/Story/Zhenya.png) · [Пробуждение](Screenshots/Story/Wake.png) · [Домофон](Screenshots/Story/Keypad.png) · [Верхний холл в зеркале](Screenshots/Story/Mirror13.png) · [Прибытие](Screenshots/Story/Lift.png)

## 3D-модели

Готовые файлы находятся в `Models`. В Blender 4.3 и новее открывайте `.blend`. Для Godot 4 скопируйте нужный `.glb` в папку проекта. Текстуры встроены. Вариант `_Lite` содержит меньше треугольников.

| Папка | Содержимое | Как восстановлено |
| --- | --- | --- |
| [Chestnut](Models/Chestnut) | Каштановые кудри, прямоугольные очки и тёмно-синий пуховик с V-образной стёжкой | Статичная модель по семи фото. В полной версии 1 101 362 треугольника, в Lite — 159 083 |
| [Frost](Models/Frost) | Персонаж в серо-голубой шапке, чёрном пуховике и с футбольным рюкзаком | Новая статичная модель по видео. В полной версии 881 717 треугольников, в Lite — 108 562 |
| [Amber](Models/Amber) | Персонаж с длинной волнистой чёлкой, круглыми очками и чёрным рюкзаком | Новая статичная модель по видео. В полной версии 571 324 треугольника, в Lite — 92 730 |
| [December](Models/December) | Персонаж в прямоугольных очках, зимней куртке и синем шарфе | Новая статичная модель по видео. В полной версии 707 640 треугольников, в Lite — 105 414 |
| [Lift](Models/Lift) | Лифт с двумя рядами ромбов на потолке, зеркалом и панелью на 13 этажей | Кабина по видео и снимкам, объявления перерисованы |
| [Room](Models/Room) | Мансардная комната с застеклённой закрытой дверью, ПК, формой и рюкзаком | Планировка и обстановка по видео и снимкам с примерными размерами |
| [Plum](Models/Plum) | Резиновая модель с регулятором изгиба Flex | Повторная сборка по сохранившемуся коду |
| [Entrance](Models/Entrance) | Крыльцо, домофон CYFRAL, тамбур, лифтовый холл и кабина | Подъезд по двум видео. У ближнего лифта обе пары створок открываются вместе. Дверь и домофон также доступны отдельно |
| [13 этаж](Models/Floor13) | Два лифта, шкаф «ПК-13», четыре квартиры, электрощит и мусоропровод | По трём видео. Размеры примерные, мелкий текст объявлений воссоздан |

### Рендеры

13 этаж · [Холл](Models/Floor13/Hall.png) · [Квартиры](Models/Floor13/West.png) · [Трафареты](Models/Floor13/Stencil.png) · [Электрощит](Models/Floor13/Panel.png) · [Все снимки и модель](Models/Floor13)

Chestnut · [Портрет](Models/Chestnut/Portrait.png) · [В полный рост](Models/Chestnut/Full.png) · [Кисти и манжеты](Models/Chestnut/Hands.png) · [Сборка](Tools/Chestnut)

Frost · [Портрет](Models/Frost/Portrait.png) · [В полный рост](Models/Frost/Full.png) · [Со спины](Models/Frost/Reverse.png) · [Рюкзак](Models/Frost/Pack.png) · [Кроссовки](Models/Frost/Footwear.png)

Amber · [Портрет](Models/Amber/Portrait.png) · [В полный рост](Models/Amber/Full.png) · [Рюкзак](Models/Amber/Reverse.png) · [Отметина на ногте](Models/Amber/Thumb.png)

December · [Портрет](Models/December/Portrait.png) · [В полный рост](Models/December/Full.png) · [Со спины](Models/December/Reverse.png)

[Лифт](Models/Lift/Hall.png) · [Комната](Models/Room/Interior.png) · [Дверь](Models/Entrance/Entrance.png) · [Домофон](Models/Entrance/Intercom.png)

Подъезд · [Крыльцо](Models/Entrance/Porch.png) · [Холл](Models/Entrance/Aisle.png) · [Открытый лифт](Models/Entrance/Connected.png) · [Из кабины](Models/Entrance/Reverse.png) · [Плитка](Models/Entrance/Wear.png) · [Управление в Godot](Models/Entrance/Walk.txt)

Снимок Plum хранится в собственной папке модели. В [Tools](Tools) расположены скрипты для редактирования и повторной сборки.

В репозиторий входят восстановленные версии. Побайтовое совпадение со старыми файлами не проверено. Исходные личные видео не включены.
