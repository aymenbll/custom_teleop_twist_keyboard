# Custom 6-DOF Keyboard Teleop for ROS 2

This is a modified, "gaming-style" version of the standard ROS 2 teleop_twist_keyboard. It has been specifically rewritten to provide 6 Degrees of Freedom (6-DOF) control using a familiar WASD/QE layout, making it ideal for testing custom hardware, Cartesian robots, and drones.

## Key Features
Gaming Layout: Uses WASD + QE for linear movement and SHIFT + WASD + QE for rotational movement.

Cartesian Focused: Separates translation and rotation cleanly.

Dead-man's Switch: Automatically stops publishing movement commands if a key is released (0.1-second timeout), preventing runaway robots.

## Installation (Build from Source)
Since this is a custom modification, you will need to clone and build it inside your ROS 2 workspace.

1. Create a workspace (if you don't have one) and navigate to the source directory:

```Bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```
2. Clone this repository:

```Bash
git clone https://github.com/aymenbll/custom_teleop_twist_keyboard.git
```
3. Navigate back to the root of your workspace and build the package:

```Bash
cd ~/ros2_ws
colcon build --packages-select teleop_twist_keyboard
```

4. Source your workspace to overlay this package on top of your system's ROS 2 installation:

```Bash
source install/setup.bash
```

## Running the Node
To launch the default teleop controller:

```Bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
Publishing to a Custom Topic
By default, this node publishes geometry_msgs/msg/Twist messages to the /cmd_vel topic. If your robot or wrapper listens to a different topic, you can remap it from the command line without changing the code:

```Bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args --remap cmd_vel:=/my_custom_topic
```

## Usage Controls
Once running, ensure your terminal window remains in focus. The node translates your keystrokes into velocity commands based on the following layout:

```Plaintext
---------------------------
Linear Movement (Lowercase):
   q    w    e
   a    s    d

w/s : Move Forward/Backward (+/- x)
a/d : Move Left/Right (+/- y)
q/e : Move Up/Down (+/- z)

---------------------------
Rotational Movement (Hold SHIFT):
   Q    W    E
   A    S    D

W/S : Pitch Up/Down (+/- angular y)
A/D : Roll Left/Right (+/- angular x)
Q/E : Yaw Left/Right (+/- angular z)

---------------------------
Speed Controls:
1/2 : Increase/Decrease ALL speeds by 10%
3/4 : Increase/Decrease ONLY linear speed by 10%
5/6 : Increase/Decrease ONLY angular speed by 10%

anything else : stop
CTRL-C to quit
```
