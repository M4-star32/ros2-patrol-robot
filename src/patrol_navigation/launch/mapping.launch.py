import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    nav_pkg_dir = get_package_share_directory('patrol_navigation')
    sim_pkg_dir = get_package_share_directory('patrol_simulation')

    slam_params_file = os.path.join(nav_pkg_dir, 'config', 'slam_toolbox.yaml')
    rviz_config_file = os.path.join(nav_pkg_dir, 'config', 'mapping.rviz')

    # ① 仿真环境：Gazebo + Robot State Publisher + spawn + ROS-Gazebo 桥接
    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(sim_pkg_dir, 'launch', 'simulation.launch.py')
        ),
    )

    # ② SLAM Toolbox（建图）
    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_params_file,
            {'use_sim_time': True},
        ],
    )

    # ③ 生命周期管理器（自动 configure + activate slam_toolbox）
    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_slam',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {'autostart': True},
            {'node_names': ['slam_toolbox']},
        ],
    )

    # ④ RViz（显示地图 + 激光 + 机器人模型）
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}],
        # WSL2 下强制软件渲染，规避 GLSL 着色器兼容问题
        additional_env={'LIBGL_ALWAYS_SOFTWARE': '1'},
        output='screen',
    )

    return LaunchDescription([
        simulation,
        slam_toolbox,
        lifecycle_manager,
        rviz,
    ])
