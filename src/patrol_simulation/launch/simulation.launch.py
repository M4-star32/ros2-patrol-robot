import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, SetParameter
import xacro


def generate_launch_description():
    sim_pkg_dir = get_package_share_directory('patrol_simulation')
    desc_pkg_dir = get_package_share_directory('patrol_description')

    world_file = os.path.join(sim_pkg_dir, 'worlds', 'patrol_world.sdf')
    xacro_file = os.path.join(desc_pkg_dir, 'urdf', 'patrol_robot.urdf.xacro')
    bridge_file = os.path.join(sim_pkg_dir, 'config', 'bridge.yaml')

    robot_description = xacro.process_file(xacro_file).toxml()

    # ① Gazebo 仿真（加载世界）
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py'
            )
        ),
        launch_arguments={'gz_args': '-r ' + world_file}.items(),
    )

    # ② Robot State Publisher（发布 /robot_description + TF）
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}, {'use_sim_time': True}],
        output='screen',
    )

    # ③ 把机器人 spawn 进 Gazebo（从 /robot_description 话题读取模型）
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'patrol_world',        # 关键！指定生成到 patrol_world 世界
            '-topic', 'robot_description',
            '-name', 'patrol_robot',
            '-x', '0.0', '-y', '0.0', '-z', '0.1',
        ],
        output='screen',
    )


    # ④ ROS <-> Gazebo 话题桥接
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['--ros-args', '-p', 'config_file:=' + bridge_file],
        output='screen',
    )

    return LaunchDescription([
        SetParameter(name='use_sim_time', value=True),
        gz_sim,
        robot_state_publisher,
        TimerAction(period=5.0, actions=[spawn_robot]),  # 等 Gazebo 5 秒后再生成机器人
        bridge,
    ])
