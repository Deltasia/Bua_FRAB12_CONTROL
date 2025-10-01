from setuptools import find_packages, setup

package_name = 'ROS2_PACKAGE'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools','rclpy'],
    zip_safe=True,
    maintainer='plakhem',
    maintainer_email='plakhem@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    # entry_points={
    #     'console_scripts': [
    #         # "test_node = ROS2_PACKAGE.try_node:main"
    #     ],
    # },

    # ขอพุชหน่อย
    # แก้ไขตรงนี้
    entry_points={
    'console_scripts': [
        'KeyboardControl = ROS2_PACKAGE.keyboard_control:main',
        'KeyConSub = ROS2_PACKAGE.key_control_sub:main',
    ],
},

)
