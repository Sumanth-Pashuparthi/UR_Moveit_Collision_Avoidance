##Author:Sumanth Pashuparthi

# UR5e Collision-Free Path Planning Demo

A ROS 2 + MoveIt 2 + RViz2 simulation demonstrating automated collision-free path planning for a UR5e robotic arm.

## Project Structure

```
ur5e_path_planning_demo/
├── launch/
│   └── path_planning_demo.launch.py        # Main system launcher
├── ur5e_path_planning_demo/
│   ├── __init__.py                         # Python package init
│   ├── obstacle_manager.py                 # Manages collision objects
│   └── path_planning_node.py               # Demonstrates path planning
├── resource/
│   └── ur5e_path_planning_demo             # ROS2 package discovery
├── package.xml                             # Package dependencies
├── setup.py                                # Python package setup
├── setup.cfg                               # Package configuration
└── README.md                               # This documentation
```

### Component Descriptions

**`path_planning_demo.launch.py`**
- Event-driven launcher that starts all system components sequentially
- Manages URSim → UR Control → MoveIt → Obstacle Manager → Path Planning pipeline
- Provides 15-second VNC setup window for External Control configuration

**`obstacle_manager.py`**
- Adds static collision objects (cubes, walls) to MoveIt planning scene
- Updates planning scene every 3 seconds with new obstacle configurations
- Demonstrates dynamic obstacle management capabilities

**`path_planning_node.py`**
- Main demonstration node showing collision-free path planning
- Cycles through predefined joint positions requiring obstacle avoidance
- Uses MoveIt2 action interface for planning and execution

## Installation & Dependencies

### Prerequisites
```bash
# ROS 2 Humble
sudo apt install ros-humble-desktop-full

# UR Robot packages
sudo apt install ros-humble-ur-robot-driver
sudo apt install ros-humble-ur-moveit-config
sudo apt install ros-humble-moveit
```

### Build Instructions
```bash
# Create workspace
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

# Clone project
EXtract this ZIP file inside the src folder

# Build
cd ~/ros2_ws
colcon build --packages-select ur5e_path_planning_demo
source install/setup.bash
```

## Running the Simulation

### 1. Launch System
```bash
ros2 launch ur5e_path_planning_demo path_planning_demo.launch.py
```

### 2. Configure URSim (First Time Setup)

During the 15-second setup window:

1. **Open VNC interface**: `http://192.168.56.101:6080/vnc.html`

2. **Power on robot**: Click Power button, wait for initialization

3. **Create External Control program**:
   - Navigate: `Program Robot → Create New Program`
   - Program name: `ExternalControl`
   - Add command: `+ → URCaps → External Control`
   - Save: `File → Save Program`

4. **Load and run program**:
   - Load the saved `ExternalControl` program
   - Press Play  button
   - Status should show: "External Control: Waiting for connection"

### 3. Verify Operation

- **RViz opens** with robot model and planning scene
- **Obstacles appear** as colored boxes in 3D view
- **Robot moves** between predefined positions automatically
- **Collision-free paths** are planned and executed

## Expected Behavior

1. **System starts** in sequence (URSim → Control → MoveIt → Obstacles → Planning)
2. **Obstacles added** to workspace (cubes positioned strategically)
3. **Robot moves** through 3 positions in cycle:
   - Home: `[0°, -90°, 0°, -90°, -90°, 0°]`
   - Position 1: `[-228°, -90°, 90°, -90°, -90°, 0°]`
   - Position 2: `[-137°, -90°, 90°, -90°, -90°, 0°]`
4. **Paths planned** automatically around obstacles using RRTConnect
5. **Continuous demonstration** of collision avoidance

---

**ROS 2**: Humble | **MoveIt**: 2.5+ | **Platform**: Ubuntu 22.04  
**Hardware**: URSim (simulation) | **Language**: Python 3.10+
