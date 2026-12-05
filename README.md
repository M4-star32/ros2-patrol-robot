# ROS 2 Autonomous Patrol Robot

基于 ROS 2 Jazzy + Gazebo Harmonic + Nav2 实现的自主巡检移动机器人系统，采用 Git Flow 分支协作模型。

## 项目目标

本项目用于实现一个具备以下能力的移动机器人软件系统：

- SLAM 建图与地图保存
- AMCL 定位与 Nav2 自主导航
- 多点巡检任务管理
- 任务暂停、恢复与取消
- 导航失败检测与故障恢复
- 节点和传感器状态诊断
- Fast DDS 通信性能测试与 QoS 优化
- 自动化测试与 Docker 部署

## 技术栈

- Ubuntu 24.04
- ROS 2 Jazzy
- C++17 / Python 3
- Gazebo Harmonic（gz sim）
- ros_gz_bridge（ROS 2 ↔ Gazebo 桥接）
- SLAM Toolbox（2D 激光建图）
- Nav2（导航框架）+ AMCL（定位）
- Fast DDS
- BehaviorTree.CPP
- GoogleTest
- Docker

## 系统架构

系统采用「仿真 → 感知 → 建图/定位 → 导航 → 任务」分层架构：

```text
┌─────────────────────────────────────────────┐
│  任务层   patrol_task_manager               │ 多点巡检任务管理
├─────────────────────────────────────────────┤
│  导航层   patrol_navigation (Nav2 + AMCL)   │ 自主导航
├─────────────────────────────────────────────┤
│  建图层   slam_toolbox                      │ SLAM 建图 / 定位
├─────────────────────────────────────────────┤
│  感知层   lidar / imu / odom / joint_states │ 传感器数据
├─────────────────────────────────────────────┤
│  仿真层   patrol_simulation (Gazebo)        │ 仿真世界 + 桥接
└─────────────────────────────────────────────┘
```

数据流：Gazebo 传感器 → ros_gz_bridge → ROS 话题 → slam_toolbox 建图 → Nav2 导航 → `/cmd_vel` → DiffDrive 驱动。

## 仓库结构

```text
src/
  patrol_description/   机器人 URDF/Xacro 模型与传感器插件
  patrol_simulation/    Gazebo 仿真世界、桥接配置、spawn 启动
  patrol_navigation/    SLAM 建图、Nav2 导航、AMCL 定位配置
  patrol_bringup/       汇总启动文件
  patrol_interfaces/    自定义消息/服务/动作接口
  patrol_task_manager/  多点巡检任务管理
  patrol_diagnostics/   节点与传感器状态诊断
  dds_benchmark/        Fast DDS 通信性能测试
docs/                   设计文档和开发记录
docker/                 Docker 开发环境
scripts/                启动、测试和数据处理脚本
```

## 快速开始

```bash
# 1. 编译
cd ~/patrol_robot_ws
colcon build --symlink-install
source install/setup.bash

# 2. 一键启动建图（仿真 + SLAM + RViz）
ros2 launch patrol_navigation mapping.launch.py

# 3. 遥控扫图（另开终端）
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# 4. 保存地图
ros2 run nav2_map_server map_saver_cli -f ~/patrol_robot_ws/src/patrol_navigation/maps/patrol_map
```

## 当前进度

- [x] 差速机器人建模 + Gazebo 仿真 + RViz 可视化
- [x] SLAM 建图（slam_toolbox）+ 地图保存
- [ ] AMCL 定位 + Nav2 自主导航
- [ ] 多点巡检任务管理
- [ ] 导航失败检测与故障恢复
- [ ] 节点和传感器状态诊断
- [ ] Fast DDS 通信性能测试
- [ ] Docker 部署
