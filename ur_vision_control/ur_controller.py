import rclpy
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Int8
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

JOINTS = [
    'shoulder_pan_joint',
    'shoulder_lift_joint',
    'elbow_joint',
    'wrist_1_joint',
    'wrist_2_joint',
    'wrist_3_joint',
]
LIFT = JOINTS.index('shoulder_lift_joint')

# -1.57 is straight up, 0 is horizontal
LIFT_MIN = -1.6
LIFT_MAX = -0.4


class URController(Node):
    def __init__(self):
        super().__init__('ur_controller')
        self.step = self.declare_parameter('step', 0.1).value
        self.move_time = self.declare_parameter('move_time', 1.0).value

        self.positions = None
        self.busy_until = self.get_clock().now()

        self.pub = self.create_publisher(
            JointTrajectory, '/scaled_joint_trajectory_controller/joint_trajectory', 10)
        self.create_subscription(JointState, '/joint_states', self.on_joints, 10)
        self.create_subscription(Int8, '/direction', self.on_direction, 10)

    def on_joints(self, msg):
        joints = dict(zip(msg.name, msg.position))
        if all(name in joints for name in JOINTS):
            self.positions = [joints[name] for name in JOINTS]

    def on_direction(self, msg):
        if msg.data not in (1, -1):
            return
        if self.positions is None:
            self.get_logger().warn('No joint states yet', throttle_duration_sec=2.0)
            return
        now = self.get_clock().now()
        if now < self.busy_until:
            return

        target = list(self.positions)
        # smaller shoulder_lift angle means a higher arm
        target[LIFT] -= msg.data * self.step
        if (msg.data == 1 and target[LIFT] < LIFT_MIN) or \
                (msg.data == -1 and target[LIFT] > LIFT_MAX):
            self.get_logger().warn('Limit reached', throttle_duration_sec=2.0)
            return

        self.send(target)
        self.busy_until = now + Duration(seconds=self.move_time)
        self.get_logger().info('up' if msg.data == 1 else 'down')

    def send(self, positions):
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(seconds=self.move_time).to_msg()

        msg = JointTrajectory()
        msg.joint_names = JOINTS
        msg.points = [point]
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = URController()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
