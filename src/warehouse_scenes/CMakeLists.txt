cmake_minimum_required(VERSION 3.8)
project(warehouse_scenes)

find_package(ament_cmake REQUIRED)

install(DIRECTORY scenes
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
