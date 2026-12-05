## ISSUE-1：机器人 spawn 成功但无法移动


- 问题现象：机器人成功出现在 Gazebo 世界中，但用键盘或者命令行发出命令后，机器人完全不动。命令、桥接、DiffDrive 插件、物理引擎经排查全部正常（日志确认 DiffDrive 订阅了正确话题、无 joint 报错、sim_time 持续增长
- 预期结果：可以使用键盘让机器人在世界中避开障碍物自由移动
- 原因分析：base_link 圆柱的底部正好落在 z=0，和轮子底部平齐。车身整个底面贴在地面上产生巨大摩擦，两个小驱动轮无法使机器人移动
- 解决方法：给车身加离地间隙 使车身底部抬离地面 3cm；重算 `wheel_z`、`caster_z` 让轮子和万向轮底部仍精确贴地；并给左右驱动轮加摩擦 `<mu1>/<mu2>=1.0`

## ISSUE-2：仿真中没有 /clock 话题

- 问题现象：`ros2 topic list` 看不到 `/clock`，slam_toolbox 使用 `use_sim_time` 时无法获取仿真时间
- 预期结果：`/clock` 持续发布仿真时间
- 原因分析：`bridge.yaml` 只配置了 6 条桥接（cmd_vel/odom/joint_states/scan/imu/tf），漏配了 clock。ros_gz_bridge 只桥接配置文件里声明的条目
- 解决方法：在 `bridge.yaml` 末尾补一条 clock 桥接（`gz.msgs.Clock` → `rosgraph_msgs/msg/Clock`，GZ_TO_ROS）

## ISSUE-3：slam_toolbox 启动后不建图（无 /map 输出）

- 问题现象：`mapping.launch.py` 启动后，slam_toolbox 日志停在 `Node using stack size`，不订阅 /scan、不发 /map
- 预期结果：slam_toolbox 自动开始建图
- 原因分析：slam_toolbox 是生命周期节点（Lifecycle Node），`main()` 只负责 spin，不会自动 configure + activate，故停在未配置状态
- 解决方法：在 `mapping.launch.py` 中加 `nav2_lifecycle_manager` 节点（autostart=true），管理 slam_toolbox 的 configure/activate

## ISSUE-4：墙线断续、漂移、出现假墙

- 问题现象：SLAM 地图中墙面断续（散点状）、走廊漂移、机器人走多后出现重影假墙
- 原因分析：
  1. 墙体厚度 0.2m 过薄，激光在远处易夹缝漏过
  2. 场景为「长直墙 + 大空地 + 窄走廊」，特征贫乏，扫描匹配沿墙方向退化
- 解决方法：加厚墙体至 0.4m、提高激光采样至 720；根治漂移需 IMU 融合（robot_localization EKF），留待导航阶段
