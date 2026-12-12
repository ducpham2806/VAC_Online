extends "res://CoopArt.gd"
## Visuals follow the session. Animation time never advances a recipe.

const CLAY_POT := preload("res://asset/noi-dat.glb")
const RICE_BOWL := preload("res://asset/bat-com.glb")

const STEAM_FRAME_MS := 95
const STEAM_STILL := 2

var steam: Sprite3D
var fire: Node3D
var bowl: Node3D
var soup: Node3D
var pot: Node3D
var cooking_pot: Node3D
var lid: AnimationPlayer
var reduced_motion := false

func _light() -> void:
	super._light()
	camera.size = 8.55
	camera.h_offset = 3.32
	camera.v_offset = 0.48

func _build_slots() -> void:
	pass

func _yard() -> void:
	var kitchen := (load("res://art/KitchenSet.tscn") as PackedScene).instantiate() as Node3D
	add_child(kitchen)
	cooking_pot = kitchen.get_node("CookingPot")
	lid = cooking_pot.find_child("AnimationPlayer", true, false) as AnimationPlayer
	pot = CLAY_POT.instantiate()
	pot.name = "NoiDat"
	pot.position = cooking_pot.position
	add_child(pot)

	bowl = RICE_BOWL.instantiate()
	bowl.name = "BatCom"
	bowl.position = kitchen.get_node("MealAnchor").position
	add_child(bowl)
	soup = (load("res://art/fish_soup_bowl.glb") as PackedScene).instantiate()
	soup.name = "BatCanh"
	soup.position = bowl.position
	add_child(soup)

	steam = Sprite3D.new()
	steam.texture = load("res://art/steam-atlas.png")
	steam.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	steam.hframes = 8
	steam.pixel_size = 0.046
	steam.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	steam.position = pot.position + Vector3.UP * 1.48
	add_child(steam)
	fire = _group(self, kitchen.get_node("Stove").position + Vector3(0, 0.39, 0.82))
	for i in 3:
		_piece(fire, "cone", Vector3((i - 1) * 0.14, 0, 0.02),
			Vector3(0.17, 0.25 if i == 1 else 0.18, 0.12), Color("#ff9636"))
	var glow := OmniLight3D.new()
	glow.position = Vector3(0, 0.04, 0.24)
	glow.omni_range = 0.85
	glow.light_color = Color("#ff9c37")
	glow.light_energy = 0.85
	fire.add_child(glow)
	show_state("")

func show_state(state: String, is_soup := false) -> void:
	steam.visible = state == "cooking"
	fire.visible = steam.visible
	bowl.visible = state == "ready" and not is_soup
	soup.visible = state == "ready" and is_soup
	_update_motion()

func set_reduced_motion(enabled: bool) -> void:
	reduced_motion = enabled
	_update_motion()

func _update_motion() -> void:
	var animate := steam.visible and not reduced_motion
	pot.visible = not animate
	cooking_pot.visible = animate
	set_process(animate)
	if animate:
		lid.play("PotLidLift")
		lid.pause()
		_process(0.0)
	else:
		lid.stop()
		steam.frame = STEAM_STILL

func _process(_delta: float) -> void:
	# Re-entry resumes the same visual phase. The imported animation stays read-only.
	var now := Time.get_ticks_msec()
	lid.seek(fmod(now * 0.001, lid.current_animation_length), true)
	steam.frame = floori(float(now) / STEAM_FRAME_MS) % steam.hframes
