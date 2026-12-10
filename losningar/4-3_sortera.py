from fabriken import start_level, wait

level = start_level("4-3")

# Bandet går hela tiden – kolven hinner knuffa lådan medan den åker förbi.
level.conveyor.start()
for i in range(8):
    level.camera.wait_for_box()
    if level.camera.color == "blue":
        level.pusher.push()
