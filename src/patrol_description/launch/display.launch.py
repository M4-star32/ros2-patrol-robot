import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    # 定位包路径和 xacro 文件
    pkg_dir = get_package_share_directory('patrol_description')
    xacro_file = os.path.join(pkg_dir, 'urdf', 'patrol_robot.urdf.xacro')

    # 用 xacro 把模板展开成纯 URDF 文本
    robot_description = xacro.process_file(xacro_file).toxml()

    # ① robot_state_publisher：把 URDF 变成 TF + /robot_description 话题
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}],
        output='screen',
    )

    # ② joint_state_publisher_gui：弹窗口，手动拖轮子转（验证 continuous 关节）
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        output='screen',
    )

    # ③ RViz：加载配置显示机器人
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', os.path.join(pkg_dir, 'rviz', 'robot.rviz')],
        output='screen',
    )

    return LaunchDescription([
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz,
    ])
