extends Node2D
const GRASS: Texture2D = preload("res://pinned/tile_grass_xuan.png")
const TREE: Texture2D = preload("res://pinned/tree_0.png")
const TINT := Color("#52617A")

func _draw() -> void:
	for y in range(4):
		for x in range(5):
			draw_texture_rect(GRASS,Rect2(x*32,y*32,32,32),false,TINT)
	draw_texture(TREE,Vector2(32,4),TINT)
