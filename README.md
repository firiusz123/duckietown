# 🚗 Duckietown – Main Workspace

A comprehensive ROS-based autonomous driving stack for Duckiebots, integrating perception, control, sensing, decision-making, and debugging tools in one unified workspace.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Repository Structure](#repository-structure)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Documentation](#documentation)
- [Development](#development)
- [License](#license)

---

## 🎯 Overview

The Duckietown Main Stack provides a complete autonomous driving pipeline for Duckiebots. This repository combines:

- Vision-based perception and line detection
- Multiple control strategies (PID, neural networks, adaptive cruise control)
- Finite state machine for high-level decision making
- AprilTag detection and localization
- Neural network training tools and pretrained models

---

## 📂 Repository Structure

```
Main/
├── apps/                           # High-level applications and demos
├── assets/                         # Supporting assets
│   ├── jupyter/                   # Jupyter notebooks for training & analysis
│   ├── nn_models/                 # Pretrained neural network models
│   ├── rqt/                       # RQT GUI configurations
│   └── tensorflow/                # TensorFlow container & configs
├── docs/                           # Documentation
│   └── packages/                  # Package-specific documentation
├── html/                           # HTML-based outputs
├── images/                         # Image assets and datasets
├── launchers/                      # Top-level ROS launch files
├── NNs/                            # Custom neural network definitions
├── packages/                       # Core ROS packages
│   ├── anti_instagram/            # Color correction & normalization
│   ├── apriltag/                  # AprilTag detection & post-processing
│   ├── binmask/                   # Binary masking for perception
│   ├── complete_image_pipeline/   # Full vision stack
│   ├── controllers/               # Control modules
│   ├── datasync/                  # Sensor & command synchronization
│   ├── debugger/                  # Debugging & visualization tools
│   ├── fsm/                       # Finite State Machine
│   ├── intersection_analyzer/     # Intersection handling
│   ├── led_emitter/               # LED control
│   ├── local_image_processing/    # Lightweight vision nodes
│   └── sensing/                   # Sensor-based error estimation
└── scripts/                        # Utility & container scripts
```

---

## 🚀 Features

### 🔍 Perception Stack
- Complete image processing pipeline with camera calibration
- Line detection and ground projection
- Color normalization using anti-instagram algorithm
- AprilTag detection and pose estimation

### 🎮 Control Modules
- PID controller for lane following
- Neural network-based driving
- Adaptive cruise control (ACC)
- Emergency braking system
- Stop and turn handling

### 🧠 Decision-Making
- Finite State Machine (FSM) orchestrator
- Coordinated control module switching
- Multiple driving mode support

### 📊 Sensing & Data
- Multi-sensor data fusion
- Real-time error estimation
- Command and sensor stream synchronization

### 🤖 Neural Networks
- Training infrastructure with Jupyter notebooks
- Pretrained models for various tasks
- TensorFlow integration and containers

### 🛠️ Debugging Tools
- RQT visualization configurations
- Intersection analysis utilities
- Real-time debugging interfaces

---

## 📦 Installation

### Prerequisites
- Docker
- Git
- ROS Noetic (if running natively)
- Python 3

### Clone the Repository

```bash
git clone https://github.com/firiusz123/duckietown.git
cd duckietown/Main
git submodule update --init --recursive
```

---

## 🐳 Docker Setup

The project is designed to run inside Duckietown-compatible Docker containers.

### Start Container

```bash
./scripts/container_local_start.sh d1
```

This script initializes the container and sets up the complete environment for running experiments.

---

## ▶️ Usage

### Launch Complete Pipeline

Run the full perception and control stack:

```bash
roslaunch complete_image_pipeline all.launch
```

### Launch Individual Modules

**AprilTag Detection**
```bash
roslaunch apriltag apriltag.launch
```

**Lane Following with PID Controller**
```bash
roslaunch controllers pid_lane.launch
```

**Finite State Machine Orchestrator**
```bash
roslaunch fsm fsm.launch
```

### Neural Network Training

1. Navigate to Jupyter notebooks:
   ```bash
   cd assets/jupyter/
   ```

2. Launch Jupyter:
   ```bash
   jupyter notebook
   ```

3. TensorFlow container setup available in `assets/tensorflow/`

---

## 📖 Documentation

- **Package Documentation**: Each package under `packages/` includes its own `README.md`
- **Detailed Guides**: Check `docs/packages/` for in-depth package documentation
- **Visualization**: RQT configurations available in `assets/rqt/`

---

## 🛠️ Development

### Requirements
- **ROS**: Noetic (recommended)
- **Python**: 3.x
- **Container**: Docker required for containerized workflows
- **Tested**: Duckietown software baseline

### Contributing

Contributions are welcome! Please ensure your code follows the existing structure and includes appropriate documentation.

---

## 📜 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## 🔗 Resources

- [Duckietown Project](https://www.duckietown.org/)
- [ROS Documentation](http://wiki.ros.org/)
- [Repository Issues](https://github.com/firiusz123/duckietown/issues)

---

**Made with 🦆 by the Duckietown Community**
**Readme generated by LLM**
