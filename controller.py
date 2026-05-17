from controller import Robot
import math
import random

# Create the robot used in the Webots simulation.
robot = Robot()

# Get the simulation time step.
timestep = int(robot.getBasicTimeStep())

# Maximum speed of the E-puck motors.
MAX_SPEED = 6.28

# Get the two wheel motors.
left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")

# Set the motors to velocity control mode.
left_motor.setPosition(math.inf)
right_motor.setPosition(math.inf)

# Start with the robot stopped.
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

# Get the 8 proximity sensors of the E-puck robot.
# These sensors are used to detect obstacles around the robot.
proximity_sensors = []

for i in range(8):
    sensor = robot.getDevice(f"ps{i}")
    sensor.enable(timestep)
    proximity_sensors.append(sensor)

# This variable is used to change the turning direction when the robot is blocked.
escape_direction = 1

# This counter helps detect when the robot spends too much time near a wall.
wall_counter = 0

while robot.step(timestep) != -1:
    # Read all proximity sensors.
    sensor_values = [sensor.getValue() for sensor in proximity_sensors]

    # Detect obstacles on the right side.
    right_obstacle = (
        sensor_values[0] > 300 or
        sensor_values[1] > 300 or
        sensor_values[2] > 200
    )

    # Detect obstacles on the left side.
    left_obstacle = (
        sensor_values[5] > 200 or
        sensor_values[6] > 300 or
        sensor_values[7] > 300
    )

    # Case 1: there are obstacles on both sides.
    # The robot is probably blocked, so it rotates in place.
    if left_obstacle and right_obstacle:
        if random.random() < 0.05:
            escape_direction *= -1

        left_speed = -MAX_SPEED * escape_direction
        right_speed = MAX_SPEED * escape_direction
        wall_counter = 0

    # Case 2: there is an obstacle on the left.
    # The robot turns right to move away from it.
    elif left_obstacle:
        left_speed = MAX_SPEED
        right_speed = -0.5 * MAX_SPEED
        wall_counter += 1

    # Case 3: there is an obstacle on the right.
    # The robot turns left to move away from it.
    elif right_obstacle:
        left_speed = -0.5 * MAX_SPEED
        right_speed = MAX_SPEED
        wall_counter += 1

    # Case 4: there are no obstacles nearby.
    # The robot moves forward with a small random variation.
    # This helps it avoid moving forever in the same straight line.
    else:
        random_bias = random.uniform(-0.15, 0.15)

        left_speed = MAX_SPEED * (0.7 + random_bias)
        right_speed = MAX_SPEED * (0.7 - random_bias)
        wall_counter = 0

    # If the robot has been close to a wall for too long,
    # force a stronger turn to escape from that area.
    if wall_counter > 40:
        if left_obstacle:
            left_speed = MAX_SPEED
            right_speed = -MAX_SPEED
        else:
            left_speed = -MAX_SPEED
            right_speed = MAX_SPEED

        if wall_counter > 60:
            wall_counter = 0

    # Send the final speed values to the motors.
    left_motor.setVelocity(left_speed)
    right_motor.setVelocity(right_speed)