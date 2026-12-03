# ROS 2 Autonomous Patrol Robot

基于ROS 2、Nav2和Fast DDS实现的自主巡检移动机器人系统。

## 项目目标

本项目用于实现一个具备以下能力的移动机器人软件系统：

- SLAM建图与地图保存
- AMCL定位与Nav2自主导航
- 多点巡检任务管理
- 任务暂停、恢复与取消
- 导航失败检测与故障恢复
- 节点和传感器状态诊断
- Fast DDS通信性能测试与QoS优化
- 自动化测试与Docker部署

## 技术栈

- Ubuntu 24.04
- ROS 2 Jazzy
- C++17
- Python 3
- Gazebo
- Nav2
- SLAM Toolbox
- Fast DDS
- BehaviorTree.CPP
- GoogleTest
- Docker

## 系统架构

待补充。

## 仓库结构

```text
src/       ROS 2功能包
docs/      设计文档和开发记录
docker/    Docker开发环境
scripts/   启动、测试和数据处理脚本