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

## 2. SLAM 建图（slam_toolbox）

### 本周目标
1. 打通仿真时间：桥接 `/clock`，统一 `use_sim_time`
2. 配置 slam_toolbox 完成 2D 激光建图
3. 编写一站式 `mapping.launch.py`（仿真 + SLAM + RViz）
4. 遥控扫图并保存地图（`.pgm` + `.yaml`）

### 完成内容

#### 1. 仿真时间打通
- `bridge.yaml` 补 `/clock` 桥接（`gz.msgs.Clock` → `rosgraph_msgs/msg/Clock`）
- `simulation.launch.py` 加 `SetParameter(use_sim_time=true)`

#### 2. SLAM 配置（patrol_navigation）
- 新建 `config/slam_toolbox.yaml`（Ceres 求解器、odom/map/base 坐标系、mapping 模式）
- 新建 `config/mapping.rviz`（Map + RobotModel + LaserScan + Odometry + TF）
- 新建 `launch/mapping.launch.py`：复用 `simulation.launch.py` + slam_toolbox + lifecycle_manager + rviz2
- 补 `package.xml` 依赖：slam_toolbox、nav2_map_server、nav2_lifecycle_manager
- 补 `CMakeLists.txt`：`install(config launch maps)`

#### 3. 关键坑：slam_toolbox 是生命周期节点
- slam_toolbox 的 `main()` 只负责 spin，不会自动 configure + activate
- 用 `nav2_lifecycle_manager`（autostart=true）管理其生命周期

#### 4. 环境优化
- 墙体加厚 0.2 → 0.4m（原薄墙激光易夹缝漏过）
- 激光采样 360 → 720（提高分辨率，墙命中射线翻倍）

### 遇到的问题与解决
| # | 现象 | 原因 | 解决 |
|---|------|------|------|
| 1 | 无 /clock | bridge.yaml 漏配 clock | 补 clock 桥接 |
| 2 | 无 /map、echo 无输出 | slam_toolbox 未激活 | lifecycle_manager autostart |
| 3 | 墙线断续、漂移、假墙 | 扫描匹配在长直墙场景退化 | 加厚墙 + 提高采样

### 验证结果
- [x] `/clock` 话题正常发布（仿真时间）
- [x] slam_toolbox 自动 configure + activate
- [x] `/map` 话题发布地图（width/height > 0）
- [x] `map → odom` 变换正常发布
- [x] 地图保存为 `patrol_map.pgm` + `patrol_map.yaml`
