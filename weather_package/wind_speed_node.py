import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import socket
import paho.mqtt.client as mqtt

class WindSensorNode(Node):
    def __init__(self):
        super().__init__('wind_sensor_node')
        self.publisher_speed = self.create_publisher(Float32, 'wind_speed', 10)
        self.publisher_direction = self.create_publisher(Float32, 'wind_direction', 10)

        self.TCP_IP = "192.168.1.31"  # Static IP of anemometer
        self.TCP_PORT = 4001

        # MQTT Configuration
        self.MQTT_BROKER = "192.168.1.32"  # Change to your Mosquitto broker's IP
        self.MQTT_PORT = 1883
        self.MQTT_TOPIC_SPEED = "homeassistant/sensor/wind_speed"
        self.MQTT_TOPIC_DIRECTION = "homeassistant/sensor/wind_direction"

        # MQTT Client Setup
        self.mqtt_client = mqtt.Client(client_id="WindSensor", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.mqtt_client.connect(self.MQTT_BROKER, self.MQTT_PORT, 60)

        # TCP Connection to Anemometer
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.TCP_IP, self.TCP_PORT))
        self.get_logger().info('TCP connected, ctrl+c to stop')

        self.timer = self.create_timer(1, self.get_wind_data)

    def get_wind_data(self):
        data = self.sock.recv(1024)
        if not data:
            return

        decoded_data = data.decode()
        parts = decoded_data.split()

        header = parts[0]
        speed = float(parts[1])
        heading = float(parts[2])
        checksum = parts[3]

        self.get_logger().info(f'Wind Speed: {speed}')
        self.get_logger().info(f'Heading: {heading}')

        self.publish_wind_speed(speed)
        self.publish_wind_direction(heading)

    def publish_wind_speed(self, speed):
        msg = Float32()
        msg.data = speed  # Should be a positive float
        self.publisher_speed.publish(msg)
        self.mqtt_client.publish(self.MQTT_TOPIC_SPEED, speed)

    def publish_wind_direction(self, direction):
        msg = Float32()
        msg.data = direction  # Should be a float from 0 to 360 degrees
        self.publisher_direction.publish(msg)
        self.mqtt_client.publish(self.MQTT_TOPIC_DIRECTION, direction)

    def on_shutdown(self):
        self.get_logger().info("Closing socket and MQTT connection...")
        self.sock.close()
        self.mqtt_client.disconnect()


def main(args=None):
    rclpy.init(args=args)
    wind_sensor_node = WindSensorNode()
    try:
        rclpy.spin(wind_sensor_node)
    except KeyboardInterrupt:
        pass
    finally:
        wind_sensor_node.on_shutdown()
        wind_sensor_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
