cmake_minimum_required(VERSION 3.22)
project(manip_bringup)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(launch_testing_ament_cmake REQUIRED)
  add_launch_test(test/test_sim_smoke.py TIMEOUT 300)
  add_launch_test(test/test_moveit_smoke.py TIMEOUT 300)
endif()

ament_package()