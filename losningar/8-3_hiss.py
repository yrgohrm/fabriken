from fabriken import start_level, wait

level = start_level("8-3")

buttons = [level.call_1, level.call_2, level.call_3]
calls = []  # våningar som hissen ska till, i tur och ordning
last_floor = 1  # våningen hissen senast var vid
wait_until = 0  # hissen står still tills den här tiden (dörrarna)
direction = "still"


def read_buttons():
    """Lägg till nya anrop sist i listan."""
    for i in range(3):
        floor = i + 1
        if buttons[i].is_pressed and floor not in calls:
            calls.append(floor)


while True:
    read_buttons()

    here = level.elevator.floor
    if here is not None:
        last_floor = here
        level.floor_display.show(last_floor)

    if direction == "still":
        if calls and level.time >= wait_until:
            if calls[0] > last_floor:
                direction = "up"
                level.elevator.move_up()
            elif calls[0] < last_floor:
                direction = "down"
                level.elevator.move_down()
            else:
                calls.pop(0)  # hissen är redan där
    elif here == calls[0]:
        level.elevator.stop()  # framme
        direction = "still"
        calls.pop(0)
        wait_until = level.time + 1

    wait(0.05)
