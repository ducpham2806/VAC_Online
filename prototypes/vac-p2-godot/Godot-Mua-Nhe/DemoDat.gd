extends Node2D
const GRASS: Texture2D = preload("res://pinned/tile_grass_xuan.png")
const SOIL: Texture2D = preload("res://pinned/tile_tilled_wet.png")

func _draw() -> void:
	for y in range(3):
		for x in range(5):
			draw_texture(GRASS,Vector2(x*32,y*32))
	draw_texture(SOIL,Vector2(32,32))
	draw_texture(SOIL,Vector2(64,32))
	draw_texture(SOIL,Vector2(96,32))
