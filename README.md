# weather_package

This ROS package runs on startup on Superman (`192.168.1.12`) to monitor wind speed (m/s), direction (deg), and air pressure (hPa). These quantities are published to the following topics, respectively:

```
/wind_speed
/wind_direction
/air_pressure
```

The nodes connect to the Moxa NPort serial servers (anemometer `192.168.1.31:4001`, barometer `192.168.1.34:4001`) and reconnect automatically if the connection drops. The address of each can be overridden with the `host` and `port` ROS parameters.

To run the package, install using `colcon build && source install/setup.bash` and run 

```
ros2 launch weather_package weather.launch.py
```
