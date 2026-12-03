## 1. 项目目标

实现一个基于ROS 2的自主巡检移动机器人系统，重点展示机器人软件工程、任务调度、故障恢复和通信优化能力。

## 2. 系统模块

### patrol_description

负责机器人URDF/Xacro模型、关节和传感器坐标定义。

### patrol_simulation

负责Gazebo世界、机器人生成和仿真传感器配置。

### patrol_navigation

负责SLAM Toolbox、AMCL和Nav2配置。

### patrol_interfaces

负责自定义msg、srv和action。

### patrol_task_manager

负责多点巡检、任务状态机、暂停、恢复、取消和失败重试。

### patrol_diagnostics

负责节点心跳、传感器频率和系统健康状态监控。

### patrol_bringup

负责完整系统的一键启动。

### dds_benchmark

负责Fast DDS通信延迟、吞吐量和丢包测试。

## 3. 初始节点关系

```text
Gazebo
  ├── /scan
  ├── /odom
  └── /imu
        ↓
SLAM / AMCL
        ↓
Nav2
        ↓
Patrol Task Manager
        ↓
Diagnostics