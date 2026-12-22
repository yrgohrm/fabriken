from fabriken import start_level, wait

level = start_level("8-1")


def sort_box(camera, pusher, color):
    """Knuffar ner lådan om kameran ser rätt färg."""
    if camera.color == color:
        pusher.push()


def count_boxes():
    """Hur många lådor som ligger i behållarna sammanlagt."""
    total = 0
    for box_bin in [level.red_bin, level.blue_bin, level.other_bin]:
        total = total + box_bin.count
    return total


running = False

while True:
    if level.start_button.is_pressed:
        running = True
    if level.stop_button.is_pressed:
        running = False

    if running:
        level.conveyor.start()
        level.lamp_running.on()
        sort_box(level.camera_red, level.pusher_red, "red")
        sort_box(level.camera_blue, level.pusher_blue, "blue")
    else:
        level.conveyor.stop()
        level.lamp_running.off()

    level.sorted_display.show(count_boxes())
    wait(0.05)
