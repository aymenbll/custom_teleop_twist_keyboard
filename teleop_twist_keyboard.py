import sys
import threading
import select # <-- For the timeout

import geometry_msgs.msg
import rcl_interfaces.msg
import rclpy

if sys.platform == 'win32':
    import msvcrt
    import time
else:
    import termios
    import tty

msg = """
This node takes keypresses from the keyboard and publishes them
as Twist/TwistStamped messages.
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
"""

# Format: (lin_x, lin_y, lin_z, ang_x, ang_y, ang_z)
moveBindings = {
    # Linear (Lowercase)
    'w': ( 1,  0,  0,  0,  0,  0),
    's': (-1,  0,  0,  0,  0,  0),
    'a': ( 0,  1,  0,  0,  0,  0),
    'd': ( 0, -1,  0,  0,  0,  0),
    'q': ( 0,  0,  1,  0,  0,  0),
    'e': ( 0,  0, -1,  0,  0,  0),
    
    # Rotational (Uppercase / SHIFT + Key)
    'W': ( 0,  0,  0,  0,  1,  0),
    'S': ( 0,  0,  0,  0, -1,  0),
    'A': ( 0,  0,  0,  1,  0,  0),
    'D': ( 0,  0,  0, -1,  0,  0),
    'Q': ( 0,  0,  0,  0,  0,  1),
    'E': ( 0,  0,  0,  0,  0, -1),
}

# Remapped to numbers to avoid conflict with WASDQE
speedBindings = {
    '1': (1.1, 1.1),
    '2': (.9, .9),
    '3': (1.1, 1),
    '4': (.9, 1),
    '5': (1, 1.1),
    '6': (1, .9),
}

def getKey(settings, timeout=0.1):
    if sys.platform == 'win32':
        start_time = time.time()
        while (time.time() - start_time) < timeout:
            if msvcrt.kbhit():
                return msvcrt.getwch()
            time.sleep(0.01)
        return '' 
    else:
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)
        if rlist:
            key = sys.stdin.read(1)
        else:
            key = '' 
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def saveTerminalSettings():
    if sys.platform == 'win32':
        return None
    return termios.tcgetattr(sys.stdin)

def restoreTerminalSettings(old_settings):
    if sys.platform == 'win32':
        return
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

def vels(speed, turn):
    return 'currently:\tlinear speed %.2f\tangular speed %.2f ' % (speed, turn)

def main():
    settings = saveTerminalSettings()

    rclpy.init()
    node = rclpy.create_node('teleop_twist_keyboard')

    read_only_descriptor = rcl_interfaces.msg.ParameterDescriptor(read_only=True)
    stamped = node.declare_parameter('stamped', False, read_only_descriptor).value
    frame_id = node.declare_parameter('frame_id', '', read_only_descriptor).value
    speed = node.declare_parameter('speed', 0.5, read_only_descriptor).value
    turn = node.declare_parameter('turn', 1.0, read_only_descriptor).value

    if not stamped and frame_id:
        raise Exception("'frame_id' can only be set when 'stamped' is True")

    if stamped:
        TwistMsg = geometry_msgs.msg.TwistStamped
    else:
        TwistMsg = geometry_msgs.msg.Twist

    # NOTE: Change 'cmd_vel' here if you want to hardcode your custom topic
    pub = node.create_publisher(TwistMsg, 'cmd_vel', 10)

    spinner = threading.Thread(target=rclpy.spin, args=(node,))
    spinner.start()

    x = 0.0
    y = 0.0
    z = 0.0
    th_x = 0.0
    th_y = 0.0
    th_z = 0.0
    status = 0.0

    twist_msg = TwistMsg()

    if stamped:
        twist = twist_msg.twist
        twist_msg.header.stamp = node.get_clock().now().to_msg()
        twist_msg.header.frame_id = frame_id
    else:
        twist = twist_msg

    try:
        print(msg)
        print(vels(speed, turn))
        while True:
            key = getKey(settings, timeout=0.1)
            
            if key in moveBindings.keys():
                x = moveBindings[key][0]
                y = moveBindings[key][1]
                z = moveBindings[key][2]
                th_x = moveBindings[key][3]
                th_y = moveBindings[key][4]
                th_z = moveBindings[key][5]
                
            elif key in speedBindings.keys():
                speed = speed * speedBindings[key][0]
                turn = turn * speedBindings[key][1]
                print(vels(speed, turn))
                if (status == 14):
                    print(msg)
                status = (status + 1) % 15
                
            elif key == '': # Timeout (Key released)
                x = 0.0
                y = 0.0
                z = 0.0
                th_x = 0.0
                th_y = 0.0
                th_z = 0.0
                
            else:
                x = 0.0
                y = 0.0
                z = 0.0
                th_x = 0.0
                th_y = 0.0
                th_z = 0.0
                if (key == '\x03'): # CTRL-C
                    break

            if stamped:
                twist_msg.header.stamp = node.get_clock().now().to_msg()

            # Apply speeds to the linear and angular axes
            twist.linear.x = x * speed
            twist.linear.y = y * speed
            twist.linear.z = z * speed
            twist.angular.x = th_x * turn
            twist.angular.y = th_y * turn
            twist.angular.z = th_z * turn
            pub.publish(twist_msg)

    except Exception as e:
        print(e)

    finally:
        if stamped:
            twist_msg.header.stamp = node.get_clock().now().to_msg()

        # Zero out all velocities on shutdown
        twist.linear.x = 0.0
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        twist.angular.x = 0.0
        twist.angular.y = 0.0
        twist.angular.z = 0.0
        pub.publish(twist_msg)
        
        rclpy.shutdown()
        spinner.join()
        restoreTerminalSettings(settings)

if __name__ == '__main__':
    main()