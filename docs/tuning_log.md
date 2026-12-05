# 调参日志（tuning_log）

> 第 6 步：调试地图质量。原则：每次只改少量参数，改前记录、改后对比。

## 最终结论

地图达到「可用」标准：结构正确（主房间 + 走廊）、箱子清晰、漂移轻微，可直接进入导航阶段。

剩余「墙线断续 / 假墙重影」是「长直墙 + 大空地 + 窄走廊」场景下 2D 激光 SLAM 的**固有退化**，非参数配置问题；根治靠导航阶段的 IMU 融合（robot_localization EKF）。

## 排查记录（按教程顺序：TF → 时间戳 → 里程计 → 雷达 → SLAM 参数）

### 1. TF 与坐标方向 ✅ 通过
- TF 树完整：`odom → base_footprint → base_link → {laser_link, imu_link, left/right_wheel, caster}`
- odom 方向：发 `cmd_vel linear.x=0.2`，odom.x 以 0.2 m/s 精确增长 → 方向正确

### 2. 时间戳与 use_sim_time ✅ 通过
- `simulation.launch.py` 已加 `SetParameter(use_sim_time=true)`
- `bridge.yaml` 已补 `/clock` 桥接
- 时间戳为仿真时间，use_sim_time 生效

### 3. 里程计 ✅ 通过
- odom 由 Gazebo `OdometryPublisher` 发布（50Hz），为**真值、无漂移**
- 线速度、角速度均精确（实测 `angular.z=0.2` 与指令一致）

### 4. 雷达配置 ✅ 通过
- gpu_lidar：10Hz、360°、samples=720、range 0.25~10m
- 雷达点与地图墙体重合，实时位姿准确

### 5. SLAM 参数 ⚠️ 根因：扫描匹配在特征贫乏场景退化
- 排查确认 odom（真值）、激光（无噪声）、转角（精确）全部准确 → 漂移唯一来源为扫描匹配退化
- **关键实验**：关闭扫描匹配（`use_scan_matching=false`）后地图反而恶化（重影 + `TF_OLD_DATA` 报错）
  → 已回滚；扫描匹配在此场景是「必要但会退化」，不能简单关闭
- 结论：参数保持官方默认值，病根不在 SLAM 参数，而在场景特征贫乏

## 已尝试的修改及结果

| 修改 | 结果 | 状态 |
|---|---|---|
| 墙体 0.2 → 0.4m（8 面墙） | 近距离墙线扫实 | ✅ 保留 |
| lidar samples 360 → 720 | 墙命中射线翻倍 | ✅ 保留 |
| use_scan_matching true → false | 地图重影 + TF_OLD_DATA，更差 | ❌ 已回滚 true |
| use_scan_barycenter true → false | 同上 | ❌ 已回滚 true |
| transform_timeout 0.2 → 0.5 | 更不准 | ❌ 已回滚 0.2 |
| minimum_travel_distance 0.5 → 0.2 | 更不准 | ❌ 已回滚 0.5 |

## 下一步

- 进入导航阶段：加载地图 + AMCL 定位 + Nav2 导航
- 根治漂移：`robot_localization` EKF 融合 `/imu` 与 `/odom`（导航阶段标准配置）
