## 1.差速机器人建模 + Gazebo 仿真 + RViz 可视化

### 本周目标
1. 用 URDF/Xacro 建立差速驱动巡检机器人模型
2. 在 Gazebo Harmonic 中搭建仿真世界并 spawn 机器人
3. 集成 2D 激光雷达、IMU 传感器并打通 ROS2 ↔ Gazebo 通信
4. 在 RViz 中完成 RobotModel / LaserScan / Odometry 可视化验证

### 完成内容
### 1. 机器人建模（patrol_description）
- 7 个 link：base_footprint（根，无惯性）、base_link（圆柱 r=0.15/h=0.15）、
  left/right_wheel（r=0.033）、caster_wheel（万向轮球）、laser_link、imu_link
- 差速驱动 DiffDrive 插件：wheel_separation=0.16、wheel_radius=0.033
- OdometryPublisher、JointStatePublisher（显式指定 /model/patrol_robot/joint_state）
- 物理参数修正：车身 clearance=0.03 离地、驱动轮 mu1/mu2=1.0、万向轮 mu1/mu2=0.01

#### 2. 传感器集成
- gpu_lidar：10Hz、量程 0.15~10m、360°、发布 /scan
- imu：100Hz、发布 /imu

#### 3. 仿真环境（patrol_simulation）
- 创建 patrol_world（围墙 + 纸箱障碍物）
- spawn 机器人（指定 -world patrol_world，TimerAction 延迟 5s）
- ros_gz_bridge 桥接：cmd_vel / odom / joint_states / scan / imu / tf

#### 4. RViz 可视化
- 配置 RobotModel、LaserScan、Odometry、TF 显示项
- 传感器数据 Reliability Policy 设为 Reliable（匹配 bridge）

### 遇到的问题与解决
| # | 现象 | 原因 | 解决 |
|---|------|------|------|
| 1 | 机器人不出现 | spawn 未指定 -world，默认塞进不存在的 world | 加 -world patrol_world |
| 2 | 机器人不动 | gz_args 缺 -r（默认暂停）+ base_link 贴地摩擦大 | 加 -r + clearance 离地 |
| 3 | odom 坐标系缺失 | diff_drive 默认 frame 带前缀且 TF 未桥接 | 加 frame_id/child_frame_id + 桥接 /model/patrol_robot/tf |

### 验证结果
- [x] 机器人能按 cmd_vel 在 Gazebo 中运动
- [x] /scan、/imu、/odom 话题正常发布
- [x] RViz 中 RobotModel、LaserScan、Odometry 均正常显示
- [x] TF 树完整：odom → base_footprint → base_link → laser_link / imu_link / wheels
