import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Int8

WINDOW = 'aruco_node'


class ArucoNode(Node):
    def __init__(self):
        super().__init__('aruco_node')
        self.bridge = CvBridge()
        # OpenCV 4.5.4 (Ubuntu 22.04 apt) uses the pre-4.7 ArUco API
        self.dictionary = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        self.params = cv2.aruco.DetectorParameters_create()

        self.pub = self.create_publisher(Int8, '/direction', 10)
        self.create_subscription(Image, '/image_raw', self.on_image, 10)
        cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE)

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        corners, ids, _ = cv2.aruco.detectMarkers(
            frame, self.dictionary, parameters=self.params)

        h, w = frame.shape[:2]
        mid = h // 2
        cv2.line(frame, (0, mid), (w - 1, mid), (0, 255, 0), 2)

        if ids is not None and len(corners) > 0:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            cx, cy = corners[0][0].mean(axis=0)
            cv2.circle(frame, (int(cx), int(cy)), 5, (0, 0, 255), -1)
            if cy != mid:
                direction = 1 if cy < mid else -1
                self.pub.publish(Int8(data=direction))
                self.get_logger().info(f'marker y={int(cy)}, direction={direction}')

        cv2.imshow(WINDOW, frame)
        cv2.waitKey(1)


def main():
    rclpy.init()
    node = ArucoNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
