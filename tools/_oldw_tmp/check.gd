extends SceneTree
func _init() -> void:
	var ps: PackedScene = load("res://Assets/Models/old_man.glb")
	var n: Node3D = ps.instantiate()
	print("ROOT ", n.name, " class=", n.get_class())
	for c in n.get_children():
		print("  child ", c.name, " : ", c.get_class(), " pos=", c.position)
	var head: Node3D = n.get_node_or_null("Head")
	var body: Node3D = n.get_node_or_null("Body")
	print("head=", head != null, " body=", body != null)
	var head_center := Vector3.ZERO
	var top := -1e9
	for m in [head]:
		var mi := m as MeshInstance3D
		var aabb: AABB = mi.get_aabb()
		print("   head mesh ", mi.name, " surfaces=", mi.mesh.get_surface_count(), " aabb_pos=", aabb.position, " aabb_size=", aabb.size, " mat0=", mi.mesh.surface_get_material(0).resource_name if mi.mesh.surface_get_material(0) != null else "-")
		top = max(top, (mi.transform * aabb.position).y + aabb.size.y)
	for m in [body]:
		var mi := m as MeshInstance3D
		var aabb: AABB = mi.get_aabb()
		print("   body mesh ", mi.name, " surfaces=", mi.mesh.get_surface_count(), " aabb_pos=", aabb.position, " aabb_size=", aabb.size)
		for s in mi.mesh.get_surface_count():
			print("      surf ", s, " mat=", mi.mesh.surface_get_material(s).resource_name, " verts=", mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX].size())
	print("head global pos ~", head.position, " face top est ", top)
	head.rotation = Vector3(0.0, PI, 0.0)
	print("after rotate head pos=", head.position)
	quit()
