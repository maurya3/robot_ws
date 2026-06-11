cmake_minimum_required(VERSION 3.8)
project(hub_navigation)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  launch
  params
  maps
  rviz
  config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
