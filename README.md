# weather_package

This ROS 2 package runs on Superman (`192.168.1.12`) to monitor wind speed (m/s), direction (deg), and air pressure (hPa). These quantities are published to the following topics, respectively:

```
/wind_speed
/wind_direction
/air_pressure
```

The nodes connect to the Moxa NPort serial servers (anemometer `192.168.1.31:4001`, barometer `192.168.1.34:4001`) and reconnect automatically if the connection drops. The address of each can be overridden with the `host` and `port` ROS parameters.

## Running

The package does not start automatically. Build it once:

```
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select weather_package
```

Then, in a terminal that stays open while you need the data:

```
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch weather_package weather.launch.py
```

Stop it with Ctrl+C. If a node exits, the launch file restarts it after 5 seconds.

To make the topics visible to other machines through the discovery server, set these before launching:

```
export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export FASTRTPS_DEFAULT_PROFILES_FILE=~/Documents/super_client_configuration_file.xml
export ROS_DISCOVERY_SERVER=192.168.1.201:11811
```

## Troubleshooting

Each Moxa allows only **one** TCP connection on port 4001. While another client is connected, the nodes log `Connection refused` and keep retrying until the port is free. Only one copy of this launch should run at a time, and nothing else on the network should connect to the Moxas.

To check whether a port is free:

```
timeout 3 bash -c "</dev/tcp/192.168.1.31/4001" && echo open || echo busy
```

If a port stays busy, find out which IP is holding it (shown on the Moxa web console under Monitor) and stop the client on that machine.
