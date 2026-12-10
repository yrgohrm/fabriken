from fabriken import run_plc


def new_box(sensor_now, name, mem):
    """Positiv flank: True första scanningen som givaren ser en låda."""
    before = mem.before.get(name, False)
    mem.before[name] = sensor_now
    return sensor_now and not before


def scan(io, mem):
    if not mem.started:
        mem.started = True
        mem.before = {}
        mem.queue = []  # färger mellan kameran och röda kolven
        mem.queue_blue = []  # färger mellan röda och blå kolven
        mem.count = 0

    # Start/stopp med självhållning
    mem.running = (io.start_button or mem.running) and not io.stop_button
    io.conveyor = mem.running
    io.lamp_running = mem.running

    io.pusher_red = False
    io.pusher_blue = False

    if new_box(io.camera, "camera", mem):
        mem.queue.append(io.camera_color)
        mem.count = mem.count + 1

    if new_box(io.sensor_red, "red", mem) and mem.queue:
        color = mem.queue.pop(0)
        if color == "red":
            io.pusher_red = True
        else:
            mem.queue_blue.append(color)

    if new_box(io.sensor_blue, "blue", mem) and mem.queue_blue:
        color = mem.queue_blue.pop(0)
        if color == "blue":
            io.pusher_blue = True

    io.sorted_display = mem.count


run_plc("8-1", scan)
