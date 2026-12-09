import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

from weather_package.tcp_sensor import ReconnectingLineSocket


class PressureSensorNode(Node):
    def __init__(self):
        super().__init__('pressure_sensor_node')
        self.publisher_pressure = self.create_publisher(Float32, 'air_pressure', 10)

        host = self.declare_parameter('host', '192.168.1.34').value  # Moxa for barometer
        port = self.declare_parameter('port', 4001).value
        self.conn = ReconnectingLineSocket(host, port, self.get_logger())

        self.timer = self.create_timer(0.2, self.get_pressure_data)

    def get_pressure_data(self):
        for line in self.conn.poll():
            # Assume ASCII output is the pressure value first, like "1013.5"
            try:
                pressure_val = float(line.split()[0])
            except (IndexError, ValueError):
                self.get_logger().warn(f'Unparseable barometer line: {line!r}')
                continue

            self.get_logger().info(f'Pressure: {pressure_val} hPa')
            self.publisher_pressure.publish(Float32(data=pressure_val))

    def on_shutdown(self):
        self.get_logger().info('Closing socket...')
        self.conn.close()


def main(args=None):
    rclpy.init(args=args)
    node = PressureSensorNode()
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
