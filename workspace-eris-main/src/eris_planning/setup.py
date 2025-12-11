from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'eris_planning'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), 
         glob('launch/*.launch.[pxy][yma]*', recursive=True)),
        (os.path.join('share', package_name, 'config'), 
         glob('config/*.yaml', recursive=True)),
        (os.path.join('share', package_name, 'scripts'), 
         glob('scripts/*.py', recursive=True)),
        (os.path.join('lib', package_name), 
         glob('eris_planning/*.py', recursive=True)),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='adsarver',
    maintainer_email='ads00024@mix.wvu.edu',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'motion_planner = eris_planning.motion_planner:main',
            'servo_helper = eris_planning.servo_helper:main',
        ],
    },
)
