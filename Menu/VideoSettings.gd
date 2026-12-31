extends RefCounted
## The same validated preferences drive the main menu, pause panel and all
## three locations. Presets intentionally leave the user's brightness alone.
enum Row { QUALITY, LIGHT, SHADOW, AA, REFLECTION, BRIGHTNESS, RESET, BACK }
const TITLES := ["Качество", "Освещение", "Тени", "Сглаживание", "Зеркало", "Яркость", "По умолчанию", "Назад"]
const TIPS := [
	"Меняет все параметры, кроме яркости.",
	"Свет от ламп и глубина затенения в углах.",
	"Чёткость теней от предметов и жалюзи.",
	"Сглаживает края предметов и мелкие детали.",
	"Разрешение отражения в лифте.",
	"Яркость сцены. Интерфейс остаётся прежним.",
	"Вернуть высокое качество и яркость 100%.",
	"Настройки сохраняются автоматически.",
]
const LABELS := [
	["Низкое", "Среднее", "Высокое", "Ультра", "Вручную"],
	["Базовое", "Мягкое", "Кино", "Ультра"],
	["Выкл", "Средние", "Высокие", "Ультра"],
	["Выкл", "MSAA 2×", "MSAA 4×", "MSAA 8×"],
	["Низкое", "Среднее", "Высокое", "Ультра"],
]
const KEYS := ["lighting", "shadows", "antialiasing", "mirror", "brightness"]
const PROFILES := [[0,0,0,0], [1,1,1,1], [2,2,1,2], [3,3,2,3]]
const DEFAULT := 2
const LIGHT_MIN := 70
const LIGHT_MAX := 140
const STEP := 5
var values := [2,2,1,2,100]

func preset() -> int:
	var found := PROFILES.find(values.slice(0,4))
	return 4 if found == -1 else found

func set_preset(index: int) -> void:
	values = PROFILES[clampi(index,0,3)].duplicate() + [values[4]]

func display(row: int) -> String:
	if row == Row.QUALITY:
		return LABELS[0][preset()]
	if row == Row.BRIGHTNESS:
		return str(values[4]) + "%"
	return LABELS[row][values[row-1]]

func adjust(row: int, step: int) -> void:
	match row:
		Row.QUALITY:
			var current := preset()
			set_preset(posmod(current+step,4) if current != 4 else DEFAULT)
		Row.RESET:
			set_preset(DEFAULT)
			values[4] = 100
		Row.BRIGHTNESS:
			values[4] = clampi(values[4]+STEP*step,LIGHT_MIN,LIGHT_MAX)
		Row.LIGHT, Row.SHADOW, Row.AA, Row.REFLECTION:
			values[row-1] = posmod(values[row-1]+step,4)

func store(cfg: ConfigFile) -> void:
	for i in KEYS.size():
		cfg.set_value("video",KEYS[i],values[i])

func read(cfg: ConfigFile) -> void:
	adjust(Row.RESET,0)
	for i in KEYS.size():
		var value = cfg.get_value("video",KEYS[i],values[i])
		if typeof(value) != TYPE_INT:
			continue
		if i == 4:
			values[i] = clampi(snappedi(value,STEP),LIGHT_MIN,LIGHT_MAX)
		elif value >= 0 and value <= 3:
			values[i] = value
