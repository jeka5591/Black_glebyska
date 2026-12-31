extends "WalkRig.gd"
## Distance-driven walk for the mirror only. X is the model's left, Z its
## forward axis. All distances in the solver refer to the unscaled mesh.
const STEP := .555
const HIP := Vector3(-.004,.842,-.013)
const SPINE := Vector3(-.004,1.093,.0)
const NECK := Vector3(-.004,1.512,.021)
const STANCE := .546
var phase := 0.
var weight := 0.
var direction := Vector3.ZERO
var head := Transform3D.IDENTITY
var _moving := false
var _to_floor := Transform3D.IDENTITY
var _clearance := Rect2()

# Measured on the carriage floor after collision response. Looking around,
# pushing into a wall and the lift moving vertically all give zero travel.
func track_step(travel: Vector3, delta: float, stride: float) -> void:
	travel.y = 0.
	var speed := travel.length()/maxf(delta,.0001)
	if speed > 3. or travel.length() > .15:
		reset()
		return
	if speed > .025:
		var axis := travel.normalized()
		direction = axis if weight == 0. else direction.lerp(axis,1.-exp(-delta*20.))
		phase = fposmod(stride*.5,1.)
	weight = move_toward(weight,smoothstep(.02,.91,speed),delta*(8. if speed > .1 else 5.2))

func reset() -> void:
	weight = 0.
	direction = Vector3.ZERO
	relax()

func relax() -> void:
	if _moving:
		reset_bone_poses()
		head = Transform3D.IDENTITY
		_moving = false

func _around(pivot: Vector3, rotation: Basis) -> Transform3D:
	return Transform3D(rotation,pivot-rotation*pivot)

func pose(facing: Basis, center: Vector3, bounds: Rect2) -> void:
	if weight <= .0001:
		relax()
		return
	_moving = true
	_to_floor = Transform3D(facing.scaled(scale),center)
	_clearance = bounds
	if bounds.has_area():
		# Project the oriented boot footprint onto the two cabin axes.
		var size := facing.x.abs()*.096+facing.z.abs()*.164
		_clearance.position += Vector2(size.x,size.z)
		_clearance.size -= 2.*Vector2(size.x,size.z)
	var motion := facing.transposed()*direction
	var t := phase*TAU
	var swing := cos(t)
	var sway := -sin(t-.13)*weight
	var down := -(.024+.017*cos(2.*t-.42))*weight
	var lift := Vector3(.026*sway,down,0.)
	var pelvis := _around(HIP,Basis(Vector3.UP,(.087*swing*motion.z+.255*motion.x)*weight)
		* Basis(Vector3.BACK,.025*sway))
	pelvis.origin += lift
	var turn := (-.097*cos(t-.15)*motion.z+.16*motion.x)*weight
	var chest := _around(SPINE,Basis(Vector3.UP,turn) * Basis(Vector3.RIGHT,.032*weight)
		* Basis(Vector3.BACK,-.022*sway))
	chest.origin += Vector3(.019*sway,down*.86,0.)
	set_bone_pose(PELVIS,pelvis)
	set_bone_pose(CHEST,chest)
	# Keep the neck seated in the collar, with the gaze steadier than the coat.
	head = _around(NECK,Basis(Vector3.UP,turn*.22)*Basis(Vector3.BACK,-.012*sway))
	head.origin += chest*NECK-NECK
	for i in 2:
		var side := 2.*i-1.
		var u := fposmod(phase+i*.5,1.)
		_arm(i*SIDE,side,u,motion,chest)
		_leg(i*SIDE,side,u,motion,pelvis)

func _arm(offset: int, side: float, u: float, motion: Vector3, chest: Transform3D) -> void:
	var shoulder := Vector3(-.005+side*.197,1.336,-.003)
	var elbow := Vector3(-.005+side*.232,1.064,-.015)
	var wave := cos(TAU*u-.16)
	var swing := wave*motion.z
	var back := (.292*swing+.131*wave*absf(motion.x)+.026)*weight
	var out := side*(.024+.036*absf(motion.x)+.02*absf(wave))*weight
	var upper := chest*_around(shoulder,Basis(Vector3.BACK,out)*Basis(Vector3.RIGHT,back))
	var flex := (.064-.058*swing+.018*sin(u*TAU))*weight
	var lower := upper*_around(elbow,Basis(Vector3.RIGHT,-flex))
	set_bone_pose(offset+ARM,upper)
	set_bone_pose(offset+FOREARM,lower)

func _leg(offset: int, side: float, u: float, motion: Vector3, pelvis: Transform3D) -> void:
	var hip := HIP+Vector3.RIGHT*side*.084
	var knee := Vector3(-.002+side*.095,.503,.023-.008*side)
	var ankle := Vector3(side*.092,.122,.0036-.011*side)
	# The planted foot moves back at floor speed. After toe-off the heel
	# lifts first, the shin folds, and the sole rotates level on landing.
	var swing := clampf((u-STANCE)/(1.-STANCE),0.,1.)
	var contact := STANCE*.5-u+smoothstep(0.,1.,swing)
	var step := contact*STEP*2./scale.y
	var push := smoothstep(.377,.61,u)*(1.-smoothstep(.61,.838,u))
	var landing := 1.-smoothstep(.0,.091,minf(u,1.-u))
	var pitch := (.346*push-.137*landing)*motion.z*weight
	var anchor := Vector3(ankle.x,0.,.216 if pitch>0. else -.107)
	var foot := _around(anchor,Basis(Vector3.RIGHT,pitch))
	# Shorter, wider side steps stop the boots crossing when strafing.
	var lateral := step*motion.x*.365 + side*.079*absf(motion.x)
	var height := .058*pow(sin(swing*PI),2.)
	foot.origin += Vector3(lateral,height,step*motion.z)*weight
	if _clearance.has_area():
		# Constrain the planted foot *before* solving for the knee. At the
		# panel this shortens the back stride instead of losing the heel.
		var sole := _to_floor*(foot*Vector3(ankle.x,.05,.054))
		var pos := Vector2(sole.x,sole.z)
		var fix := pos.clamp(_clearance.position,_clearance.end)-pos
		foot.origin += _to_floor.basis.inverse()*Vector3(fix.x,0.,fix.y)
	var top := pelvis*hip
	var end := foot*ankle
	var axis := top.direction_to(end)
	var d := top.distance_to(end)
	var a := hip.distance_to(knee)
	var b := knee.distance_to(ankle)
	# Two-link IK, with both knees bending forwards even on a backward step.
	var along := (a*a-b*b+d*d)/(2.*d)
	var bend := Vector3(side*.055+.2*motion.x*weight,0.,1.).slide(axis).normalized()
	var mid := top+axis*along+bend*sqrt(maxf(0.,a*a-along*along))
	mid = knee.lerp(mid,smoothstep(0.,.18,weight))
	set_bone_pose(offset+THIGH,_link(hip,knee,top,mid))
	set_bone_pose(offset+SHIN,_link(knee,ankle,mid,end))
	set_bone_pose(offset+BOOT,foot)

func _link(a: Vector3, b: Vector3, start: Vector3, end: Vector3) -> Transform3D:
	var rot := Basis(Quaternion(a.direction_to(b),start.direction_to(end)))
	return Transform3D(rot,start-rot*a)
