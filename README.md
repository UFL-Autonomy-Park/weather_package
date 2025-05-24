# weather_package

This ROS package runs on startup on Superman (`192.168.1.12`) to monitor wind speed (m/s), direction (deg), and air pressure (hPa). These quantities are published to the following topics, respectively:

```
/wind_speed
/wind_direction
/air_pressure
```

The values are also broadcast to a MQTT server running on the TrueNAS (`192.168.1.32:1883`) under the respective topics
```
homeassistant/sensor/wind_speed
homeassistant/sensor/wind_direction
homeassistant/sensor/air_pressure
```

To run the package, install using `colcon build && source install/setup.bash` and run 

```
ros2 launch weather_package weather.launch.py
```
