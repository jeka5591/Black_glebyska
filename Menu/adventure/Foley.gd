extends Node
## A small voice pool allows the lift chime to overlap the motor and doors.
const CLIPS := {
	"drive": preload("sounds/drive.ogg"),
	"slide": preload("sounds/slide.ogg"),
	"ride": preload("sounds/ride.ogg"),
	"arrival": preload("sounds/arrival.ogg"),
	"door": preload("sounds/door.ogg"),
	"key": preload("sounds/key.ogg"),
	"latch": preload("sounds/latch.ogg"),
	"denied": preload("sounds/denied.ogg"),
	"zip": preload("sounds/zip.ogg"),
	"cloth": preload("sounds/cloth.ogg"),
	"step": preload("sounds/step.ogg"),
	"breath": preload("sounds/breath.ogg"),
}

func play(clip: String, gain := -8.0, speed := 1.0) -> void:
	var sound := AudioStreamPlayer.new()
	sound.stream = CLIPS[clip]
	sound.volume_db = gain
	sound.pitch_scale = speed
	sound.finished.connect(sound.queue_free)
	add_child(sound)
	sound.play()

func pause_sounds(paused: bool) -> void:
	for child in get_children():
		child.stream_paused = paused

func stop_all() -> void:
	for child in get_children():
		child.stop()
		child.stream = null
		child.queue_free()
