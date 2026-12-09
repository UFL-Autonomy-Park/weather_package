import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

from weather_package.tcp_sensor import ReconnectingLineSocket


class WindSensorNode(Node):
    def __init__(self):
        super().__init__('wind_sensor_node')
        self.publisher_speed = self.create_publisher(Float32, 'wind_speed', 10)
        self.publisher_direction = self.create_publisher(Float32, 'wind_direction', 10)

        host = self.declare_parameter('host', '192.168.1.31').value  # Moxa for anemometer
        port = self.declare_parameter('port', 4001).value
        self.conn = ReconnectingLineSocket(host, port, self.get_logger())

        self.timer = self.create_timer(0.2, self.get_wind_data)

    def get_wind_data(self):
        for line in self.conn.poll():
            parts = line.split()
            try:
                speed = float(parts[1])
                heading = float(parts[2])
            except (IndexError, ValueError):
                self.get_logger().warn(f'Unparseable anemometer line: {line!r}')
                continue

            self.get_logger().info(f'Wind Speed: {speed}  Heading: {heading}')
            self.publisher_speed.publish(Float32(data=speed))
            self.publisher_direction.publish(Float32(data=heading))

    def on_shutdown(self):
        self.get_logger().info('Closing socket...')
        self.conn.close()


def main(args=None):
    rclpy.init(args=args)
    node = WindSensorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.on_shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
