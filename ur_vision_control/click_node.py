import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Int8

WINDOW = 'click_node'


class ClickNode(Node):
    def __init__(self):
        super().__init__('click_node')
        self.bridge = CvBridge()
        self.frame = np.zeros((480, 640, 3), dtype=np.uint8)

        self.pub = self.create_publisher(Int8, '/direction', 10)
        self.create_subscription(Image, '/image_raw', self.on_image, 10)

        cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback(WINDOW, self.on_click)
        self.create_timer(0.03, self.on_timer)

    def on_image(self, msg):
        self.frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def on_click(self, event, x, y, flags, param):
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        mid = self.frame.shape[0] // 2
        if y == mid:
            return
        direction = 1 if y < mid else -1
        self.pub.publish(Int8(data=direction))
        self.get_logger().info(f'click y={y}, direction={direction}')

    def on_timer(self):
        view = self.frame.copy()
        h, w = view.shape[:2]
        cv2.line(view, (0, h // 2), (w - 1, h // 2), (0, 255, 0), 2)
        cv2.imshow(WINDOW, view)
        cv2.waitKey(1)


def main():
    rclpy.init()
    node = ClickNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
