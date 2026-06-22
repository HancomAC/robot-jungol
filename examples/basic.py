from robot import Beeper, JsonDrawer, Robot, Wall, World


def turn_right(robot):
    for _ in range(3):
        robot.turn_left()


world = World(width=4, height=4, walls=[Wall((1, 0), (2, 0))], drawer=JsonDrawer())
world.add_piece(Beeper(position=(2, 2)))

robot = Robot(position=(0, 0), direction="R", beepers=2)
world.add_piece(robot)

robot.set_trace("#222222")
robot.move()
robot.turn_left()
robot.move()
robot.drop_beeper()
turn_right(robot)
robot.move()
