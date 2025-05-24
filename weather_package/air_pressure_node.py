import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import socket
import paho.mqtt.client as mqtt

class PressureSensorNode(Node):
    def __init__(self):
        super().__init__('pressure_sensor_node')
        self.publisher_pressure = self.create_publisher(Float32, 'air_pressure', 10)

        self.TCP_IP = "192.168.1.34"  # Static IP of anemometer
        self.TCP_PORT = 4001

        # MQTT Configuration
        self.MQTT_BROKER = "192.168.1.32"  # Change to your Mosquitto broker's IP
        self.MQTT_PORT = 1883
        self.MQTT_TOPIC_PRESSURE = "homeassistant/sensor/air_pressure"

        # MQTT Client Setup
        self.mqtt_client = mqtt.Client(client_id="PressureSensor", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.mqtt_client.connect(self.MQTT_BROKER, self.MQTT_PORT, 60)

        # TCP Connection to Barometer
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.TCP_IP, self.TCP_PORT))
        self.get_logger().info('TCP connected, ctrl+c to stop')

        self.timer = self.create_timer(1, self.get_pressure_data)

    def get_pressure_data(self):
        try:
            data = self.sock.recv(1024).decode().strip()
            if not data:
                return
                
            # Assume ASCII output is just the pressure value like "1013.5"
            pressure_val = float(data.split()[0])
            self.get_logger().info(f'Pressure: {pressure_val} hPa')

            msg = Float32()
            msg.data = pressure_val
            self.publisher_pressure.publish(msg)
            self.mqtt_client.publish(self.MQTT_TOPIC_PRESSURE, pressure_val)

        except Exception as e:
            self.get_logger().error(f"Failed to read pressure: {e}")



    def publish_pressure(self, pressure):
        msg = Float32()
        msg.data = pressure
        self.publisher_pressure.publish(msg)
        self.mqtt_client.publish(self.MQTT_TOPIC_PRESSURE, str(pressure))

    def on_shutdown(self):
        self.get_logger().info("Closing socket and MQTT connection...")
        self.sock.close()
        self.mqtt_client.disconnect()


def main(args=None):
    rclpy.init(args=args)
    pressure_sensor_node = PressureSensorNode()
    try:
        rclpy.spin(pressure_sensor_node)
    except KeyboardInterrupt:
        pass
    finally:
        pressure_sensor_node.on_shutdown()
        pressure_sensor_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
