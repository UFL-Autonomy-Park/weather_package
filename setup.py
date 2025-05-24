import os
from setuptools import find_packages, setup
from glob import glob

package_name = 'weather_package' 

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*.launch.py'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='wyatt',
    maintainer_email='uflautonomypark@gmail.com',
    description='Package for weather station nodes including wind speed and air pressure.', 
    license='TODO: License declaration', 
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'wind_speed_node = weather_package.wind_speed_node:main',
            'pressure_node = weather_package.air_pressure_node:main'
        ],
    },
)
