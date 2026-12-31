extends SceneTree
# One isolated process and one immutable bot life per run. All distances in metres.
enum Phase { EMPTY, PENDING, RUNNING, DRAINING }
enum Result { IGNORED, FUTURE, ACCEPTED, ADVANCED, COMPLETED, FAILURE, OBSOLETE }
enum Receipt { ACK, PROGRESS, DONE, FAILED, RELEASED }
const ROAM := 5
const RECOVER := 6
const OBSERVE := 7
const EPS := 0.003
var pipe: FileAccess
var process: Dictionary
var body := CharacterBody3D.new()
var nav: RID
var region: RID
var mode: String
var hz: int
var output: String
var goals: Array[Vector3] = []
var speed := 2.0
var frame := -1
var ready_by := 0
var now := 0
var route := PackedVector3Array()
var corner := 1
var token := Vector2i.ZERO
var delayed := Vector2i.ZERO
var releasing := false
var recovered := false
var issued_at := 0
var last_progress := 0
var best_mm := 0
var initial_length := 0.0
var stopped_at := Vector3.ZERO
var target_count := 1
var stats := {"arrivals": [], "events": [], "collisions": 0, "points": [],
              "stops": 0, "progress": 0, "late": 0, "distance": 0.0, "observed": 0}
var finished := false
var transcript := HashingContext.new()

func obstacle(center: Vector3, size: Vector3) -> void:
    var solid := StaticBody3D.new()
    var shape := CollisionShape3D.new()
    var box := BoxShape3D.new()
    box.size = size
    shape.shape = box
    solid.position = center
    solid.add_child(shape)
    root.add_child(solid)

func course() -> void:
    # One connected walkable strip around the centre barrier plus a disconnected island.
    var mesh := NavigationMesh.new()
    var verts := PackedVector3Array()
    for z in [-5, -3, 4]:
        for x in [-20, -2, 2, 20]:
            verts.append(Vector3(x, 0, z))
    verts.append_array(PackedVector3Array([Vector3(23,0,-1), Vector3(25,0,-1),
                                         Vector3(25,0,1), Vector3(23,0,1)]))
    mesh.vertices = verts
    for i in [0, 1, 2, 4, 6]:
        mesh.add_polygon(PackedInt32Array([i, i+1, i+5, i+4]))
    mesh.add_polygon(PackedInt32Array([12,13,14,15]))
    nav = NavigationServer3D.map_create()
    region = NavigationServer3D.region_create()
    NavigationServer3D.region_set_map(region, nav)
    NavigationServer3D.region_set_navigation_mesh(region, mesh)
    NavigationServer3D.map_set_active(nav, true)
    obstacle(Vector3.ZERO, Vector3(2, 2, 4))
    var shape := CollisionShape3D.new()
    var sphere := SphereShape3D.new()
    sphere.radius = 0.25
    shape.shape = sphere
    body.add_child(shape)
    root.add_child(body)

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    mode = args[1]
    hz = int(args[2])
    output = args[3]
    Engine.physics_ticks_per_second = hz
    course()
    ready_by = Time.get_ticks_msec() + 5000
    body.position = Vector3(-14, 0, 0)
    goals.append(Vector3(-4, 0, 0))
    match mode:
        "short", "held": goals[0].x = -11
        "long", "interrupt": pass
        "detour":
            body.position.x = -6
            goals[0].x = 6
        "slow": speed = 0.7
        "ceiling": speed = 0.5
        "late_block":
            obstacle(Vector3(-5,0,0), Vector3(0.4,2,4))
        "blocked":
            # The physics-only gate is deliberately absent from the navigation mesh.
            obstacle(Vector3(-11.5,0,0), Vector3(0.4,2,4))
            goals.append(Vector3(-16,0,0))
        "island": goals[0].x = 24
        "late":
            goals[0].x = -12
            goals.append(body.position)
            target_count = 3
        "tour":
            body.position = Vector3(-16,0,-2)
            goals.clear()
            for row in range(5):
                for col in range(8):
                    goals.append(Vector3(-15 + (col if row%2==0 else 7-col),0,row-2))
            target_count = goals.size()
        _: finish("unknown scenario"); return
    process = OS.execute_with_pipe(args[0], args.slice(4), true)
    if not process.has("stdio"):
        finish("driver failed to start")
        return
    pipe = process.stdio
    transcript.start(HashingContext.HASH_SHA256)
    stats["packets"] = 0
    stats["scenario"] = mode
    stats["hz"] = hz
    stats["start"] = [body.position.x, body.position.z]

func finish(problem := "") -> void:
    if finished:
        return
    finished = true
    if pipe:
        pipe.close()
    if region.is_valid():
        NavigationServer3D.free_rid(region)
        NavigationServer3D.free_rid(nav)
    stats["elapsed_ms"] = now
    stats["end"] = [body.position.x, body.position.z]
    if not problem.is_empty():
        push_error(problem)
        quit(1)
        return
    stats["transcript"] = transcript.finish().hex_encode()
    var file := FileAccess.open(output, FileAccess.WRITE)
    if not file:
        quit(2)
        return
    file.store_string(JSON.stringify(stats))
    file.close()
    quit()

func exchange(words: PackedInt32Array) -> PackedInt32Array:
    words.resize(8)
    var request := words.to_byte_array()
    pipe.store_buffer(request)
    pipe.flush()
    var response := pipe.get_buffer(24)
    transcript.update(request)
    transcript.update(response)
    stats.packets += 1
    var result := response.to_int32_array()
    if result.size() != 6:
        finish("short reply from driver")
        result.resize(6)
    return result

func send_receipt(key: Vector2i, kind: int, progress := 0, quiet := false) -> int:
    return exchange(PackedInt32Array([1, key.x, key.y, kind, progress, int(quiet), now, 0]))[0]

func path_to(id: int) -> PackedVector3Array:
    var goal := goals[id-1]
    var path := NavigationServer3D.map_get_path(nav, body.position, goal, true)
    if path.size() < 2 or path[0].distance_to(body.position) > EPS or path[-1].distance_to(goal) > EPS:
        return PackedVector3Array()
    return path

func remaining() -> float:
    var length := body.position.distance_to(route[corner])
    for i in range(corner+1,route.size()):
        length += route[i-1].distance_to(route[i])
    return length

func log_event(kind: String, key: Vector2i, extra := {}) -> void:
    var event := {"t": now, "event": kind, "serial": key.x, "route": key.y,
                  "x": body.position.x, "z": body.position.z}
    event.merge(extra)
    stats.events.append(event)

func accept(key: Vector2i) -> void:
    token = key
    route = path_to(key.y)
    if route.is_empty() or send_receipt(key,Receipt.ACK) != Result.ACCEPTED:
        finish("unusable route or rejected acknowledgment")
        return
    corner = 1
    initial_length = remaining()
    best_mm = 0
    issued_at = now
    last_progress = now
    log_event("accepted", key, {"metres": initial_length, "corners": route.size()})

func stop_motion(reason: String) -> void:
    log_event(reason, token, {"age": now-issued_at, "since_progress": now-last_progress,
                             "remaining": remaining(), "best_mm": best_mm})
    route.clear()
    stopped_at = body.position
    releasing = true

func drive(delta: float) -> void:
    var before := body.position
    var offset := route[corner] - before
    var collision := body.move_and_collide(offset.limit_length(speed*delta))
    if collision:
        stats.collisions += 1
    stats.distance += body.position.distance_to(before)
    while corner+1 < route.size() and body.position.distance_to(route[corner]) <= EPS:
        corner += 1
    # Credit only actual post-collision reduction of the frozen path.
    var mm := int(floor((initial_length - remaining()) * 1000.0))
    if mm >= best_mm + 50:
        if send_receipt(token,Receipt.PROGRESS,mm) != Result.ADVANCED:
            finish("current progress rejected")
            return
        stats.progress += 1
        best_mm = mm
        last_progress = now
    if corner == route.size()-1 and body.position.distance_to(goals[token.y-1]) <= EPS:
        if send_receipt(token,Receipt.DONE) != Result.COMPLETED:
            finish("current completion rejected")
            return
        stats.arrivals.append(token.y)
        if mode == "late" and stats.arrivals.size() == 1:
            # Bind the issuing serial before waiting. This fires during a later trip.
            create_timer(1.4,true,true).timeout.connect(queue_old.bind(token))
        stop_motion("arrived")

func queue_old(key: Vector2i) -> void:
    delayed = key

func map_ready() -> bool:
    # The first iteration may still have no polygons. Require a known connected
    # path even for the negative test that uses a disconnected destination.
    if NavigationServer3D.map_get_iteration_id(nav) == 0:
        return false
    var endpoint := Vector3(6,0,0)
    var check := NavigationServer3D.map_get_path(nav, Vector3(-6,0,0), endpoint, true)
    return check.size() >= 2 and check[-1].distance_to(endpoint) <= EPS

func _physics_process(delta: float) -> bool:
    if finished:
        return false
    if frame < 0 and not map_ready():
        if Time.get_ticks_msec() >= ready_by:
            finish("navigation map not ready")
        else:
            OS.delay_msec(1)
        return false
    frame += 1
    now = roundi(frame*1000.0/hz)
    if now > 40000:
        finish("course time limit")
        return false
    # At the start of this step the position is the result of the last step.
    if frame > 0:
        stats.points.append([roundi((frame-1)*1000.0/hz),body.position.x,body.position.z])
    var urgent := mode == "interrupt" and now >= 4200 and not recovered
    var ids := PackedInt32Array()
    var first: int = stats.arrivals.size()+1 if mode == "tour" else 1
    for id in range(first,mini(goals.size()+1,first+4)):
        if id == token.y or not path_to(id).is_empty():
            ids.append(id)
    var command := PackedInt32Array([0,now,ids.size()])
    command.append_array(ids)
    command.resize(8)
    command[7] = int(urgent)
    var reply := exchange(command)
    if finished:
        return false
    if reply[5] != stats.stops + int(not releasing and reply[4] == Phase.DRAINING):
        finish("stop counter mismatch")
        return false
    if delayed != Vector2i.ZERO:
        if token.y != delayed.y or token.x == delayed.x or reply[4] != Phase.RUNNING:
            finish("late event missed the same-destination window")
            return false
        if send_receipt(delayed,Receipt.RELEASED,0,true) != Result.IGNORED:
            finish("old event interfered with current command")
            return false
        log_event("late_ignored",delayed,{"current":token.x})
        stats.late += 1
        delayed = Vector2i.ZERO
    if releasing:
        if reply[1] or reply[4] != Phase.DRAINING or body.position != stopped_at:
            finish("new motion before confirmed release")
        elif mode == "held":
            if now-issued_at >= 7500:
                log_event("held",token)
                finish()
        elif send_receipt(token,Receipt.RELEASED,0,true) != Result.OBSOLETE:
            finish("release failed")
        else:
            log_event("released",token)
            releasing = false
            token = Vector2i.ZERO
            if stats.arrivals.size() == target_count or (stats.stops > 0 and mode != "blocked" and not urgent):
                finish()
    elif token != Vector2i.ZERO:
        if reply[1]:
            finish("overlapping command")
        elif reply[4] == Phase.DRAINING:
            stats.stops += 1
            if urgent:
                create_timer(0.4,true,true).timeout.connect(queue_old.bind(token))
            stop_motion("stopped")
        elif reply[4] == Phase.RUNNING:
            drive(delta)
        else:
            finish("lost current command")
    elif reply[1] and reply[3] == ROAM and reply[2] in ids:
        accept(Vector2i(reply[1],reply[2]))
    elif urgent and reply[1] and reply[3] == RECOVER:
        # Instantaneous test signal only. The body must be at rest throughout.
        var recovery := Vector2i(reply[1],0)
        if body.position != stopped_at or send_receipt(recovery,Receipt.ACK) != Result.ACCEPTED or send_receipt(recovery,Receipt.DONE,0,true) != Result.COMPLETED:
            finish("invalid recovery handoff")
        else:
            log_event("recovered",recovery)
            recovered = true
    elif reply[1] and reply[3] == OBSERVE:
        var observation := Vector2i(reply[1],0)
        if send_receipt(observation,Receipt.ACK) != Result.ACCEPTED or send_receipt(observation,Receipt.DONE,0,true) != Result.COMPLETED:
            finish("unsettled observation")
        stats.observed += 1
        if mode == "island" and now >= 1000:
            finish()
    else:
        finish("unexpected decision")
    return false
