cmake_minimum_required(VERSION 3.23)
project(Group89 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_package(OpenMP REQUIRED COMPONENTS CXX)
add_library(group89_common STATIC src/common/input.cpp)
target_include_directories(group89_common PUBLIC include)
target_compile_options(group89_common PRIVATE -Wall -Wextra -Wpedantic)

foreach(problem IN ITEMS dot_product kmeans)
  add_executable(${problem} src/${problem}/main.cpp src/${problem}/core.cpp)
  target_link_libraries(${problem} PRIVATE group89_common OpenMP::OpenMP_CXX)
  target_compile_options(${problem} PRIVATE -Wall -Wextra -Wpedantic)
endforeach()

add_executable(openmp_probe tests/infra/openmp_probe.cpp)
target_link_libraries(openmp_probe PRIVATE OpenMP::OpenMP_CXX)

include(CTest)
if(BUILD_TESTING)
  find_package(Python3 REQUIRED COMPONENTS Interpreter)
  add_test(NAME openmp_two_threads COMMAND openmp_probe)
  set_tests_properties(openmp_two_threads PROPERTIES
    ENVIRONMENT "OMP_DYNAMIC=FALSE;OMP_THREAD_LIMIT=2"
  )
  add_executable(input_probe tests/infra/input_probe.cpp)
  target_link_libraries(input_probe PRIVATE group89_common)
  add_test(NAME io_and_cli
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_SOURCE_DIR}/tests/infra/check_cli.py"
    "$<TARGET_FILE:input_probe>" "$<TARGET_FILE:dot_product>" "$<TARGET_FILE:kmeans>")
  add_test(NAME dot_product_correctness
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_SOURCE_DIR}/tests/correctness/test_dot_product.py"
    --binary "$<TARGET_FILE:dot_product>")
  set_tests_properties(dot_product_correctness PROPERTIES
    ENVIRONMENT "OMP_DYNAMIC=FALSE"
  )
endif()
