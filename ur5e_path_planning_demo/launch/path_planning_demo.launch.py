from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    RegisterEventHandler,
    TimerAction,
    LogInfo
)
from launch.event_handlers import OnProcessStart, OnExecutionComplete
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Robot configuration arguments
    ur_type_arg = DeclareLaunchArgument(
        'ur_type',
        default_value='ur5e',
        description='Type of UR robot'
    )
    
    robot_ip_arg = DeclareLaunchArgument(
        'robot_ip',
        default_value='192.168.56.101',
        description='IP address of the robot'
    )

    # Get launch configurations
    ur_type = LaunchConfiguration('ur_type')
    robot_ip = LaunchConfiguration('robot_ip')

    # 1. Start the robot simulator
    start_ursim = ExecuteProcess(
        cmd=['ros2', 'run', 'ur_robot_driver', 'start_ursim.sh'],
        name='start_ursim', output='screen'
    )

    # 2. Connect to robot (no RViz yet)
    ur_control = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('ur_robot_driver'), 'launch', 'ur_control.launch.py'
            ])
        ]),
        launch_arguments={'ur_type': ur_type, 'robot_ip': robot_ip, 'launch_rviz': 'false'}.items()
    )

    # 3. Start motion planning with RViz
    ur_moveit = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('ur_moveit_config'), 'launch', 'ur_moveit.launch.py'
            ])
        ]),
        launch_arguments={'ur_type': ur_type, 'launch_rviz': 'true'}.items()
    )

    # 4. Add obstacles to the scene
    obstacle_manager = Node(
        package='ur5e_path_planning_demo', executable='obstacle_manager',
        name='obstacle_manager', output='screen'
    )

    # 5. Start path planning demo
    path_planning = Node(
        package='ur5e_path_planning_demo', executable='path_planning_demo',
        name='path_planning_demo', output='screen'
    )


    
    # When simulator starts -> wait 8s -> start robot control
    start_control = RegisterEventHandler(
        OnProcessStart(target_action=start_ursim, on_start=[
            LogInfo(msg="Simulator started! Starting robot control in 8 seconds..."),
            TimerAction(period=8.0, actions=[ur_control])
        ])
    )

    # When robot control ready -> give 15s for VNC setup -> start MoveIt
    start_moveit = RegisterEventHandler(
        OnExecutionComplete(target_action=ur_control, on_completion=[
            LogInfo(msg="Robot connected! Connect to VNC now: http://192.168.56.101:6080/vnc.html"),
            LogInfo(msg="In URSim: Programs → External Control → Play (you have 15 seconds)"),
            TimerAction(period=15.0, actions=[
                LogInfo(msg="Starting MoveIt with RViz..."),
                ur_moveit
            ])
        ])
    )

    # When MoveIt ready -> wait 5s -> start obstacle manager
    start_obstacles = RegisterEventHandler(
        OnExecutionComplete(target_action=ur_moveit, on_completion=[
            TimerAction(period=5.0, actions=[
                LogInfo(msg="Starting obstacle manager..."),
                obstacle_manager
            ])
        ])
    )

    # When obstacles start -> wait 8s for setup -> start path planning
    start_planning = RegisterEventHandler(
        OnProcessStart(target_action=obstacle_manager, on_start=[
            LogInfo(msg="Adding obstacles... Path planning starts in 8 seconds"),
            TimerAction(period=8.0, actions=[
                LogInfo(msg="Starting path planning demo..."),
                path_planning
            ])
        ])
    )


    return LaunchDescription([
        # Arguments
        ur_type_arg,
        robot_ip_arg,
        
        # Startup sequence
        LogInfo(msg="Starting UR5e complete system..."),
        start_ursim,
        start_control,
        start_moveit, 
        start_obstacles,
        start_planning
    ])