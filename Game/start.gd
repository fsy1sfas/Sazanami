extends Node

func _ready():
	var args=OS.get_cmdline_user_args()
	var scene="main"
	if args.has("--replay"):scene="race"
	elif args.has("--challenge"):scene="challenge"
	get_tree().call_deferred("change_scene_to_file","res://"+scene+".tscn")
