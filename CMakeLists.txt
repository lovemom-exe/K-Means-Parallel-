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

find_package(Threads REQUIRED)
add_library(kmeans_kernels OBJECT
  src/kmeans/sequential/sequential.cpp
  src/kmeans/parallel/lloyd.cpp
  src/kmeans/parallel/storage.cpp
  src/kmeans/parallel/resource.cpp
  src/kmeans/parallel/assignment.cpp
  src/kmeans/parallel/critical.cpp
  src/kmeans/parallel/atomic.cpp
  src/kmeans/parallel/cluster_lock.cpp
  src/kmeans/parallel/local_reduction.cpp
  src/kmeans/parallel/array_reduction.cpp
  src/kmeans/parallel/fused_reduction.cpp
  src/kmeans/parallel/persistent_region.cpp
  src/kmeans/parallel/cache_aware.cpp
  src/kmeans/parallel/simd.cpp
  src/kmeans/parallel/blocked.cpp
  src/kmeans/parallel/hybrid.cpp
  src/kmeans/parallel/std_thread.cpp
  src/kmeans/parallel/tasks.cpp)

include(CheckCXXSourceCompiles)
set(CMAKE_REQUIRED_LIBRARIES OpenMP::OpenMP_CXX)
check_cxx_source_compiles("
int main() {
  double storage[4] = {}; double* a = storage;
  #pragma omp parallel for reduction(+:a[:4])
  for (int i=0; i<4; ++i) a[i] += i;
  return a[3] == 3 ? 0 : 1;
}" GROUP89_HAVE_ARRAY_REDUCTION)
unset(CMAKE_REQUIRED_LIBRARIES)
target_compile_definitions(kmeans_kernels PUBLIC GROUP89_HAVE_ARRAY_REDUCTION=$<BOOL:${GROUP89_HAVE_ARRAY_REDUCTION}>)
target_compile_options(kmeans_kernels PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(kmeans_kernels PUBLIC group89_common OpenMP::OpenMP_CXX Threads::Threads)
target_link_libraries(kmeans PRIVATE kmeans_kernels)
add_executable(export_initial_centers scripts/export_initial_centers.cpp)
target_link_libraries(export_initial_centers PRIVATE kmeans_kernels)
if(BUILD_TESTING)
  # The standalone suite supplies a mock PointStorage::value, not the POSIX backend.
  add_executable(sequential_test tests/correctness/test_sequential_kmeans.cpp
    src/kmeans/sequential/sequential.cpp)
  target_link_libraries(sequential_test PRIVATE group89_common)
  add_test(NAME sequential_correctness COMMAND sequential_test)
  add_executable(compare_kmeans tests/correctness/compare_kmeans.cpp)
  target_link_libraries(compare_kmeans PRIVATE kmeans_kernels)
  add_test(NAME sequential_vs_parallel COMMAND compare_kmeans)
  set_tests_properties(sequential_vs_parallel PROPERTIES ENVIRONMENT "OMP_DYNAMIC=FALSE" TIMEOUT 90)
  add_test(NAME parallel_correctness COMMAND "${Python3_EXECUTABLE}"
    "${CMAKE_SOURCE_DIR}/tests/correctness/check_parallel.py" "$<TARGET_FILE:kmeans>")
  set_tests_properties(parallel_correctness PROPERTIES TIMEOUT 180)
  add_test(NAME final_cli_integration COMMAND "${Python3_EXECUTABLE}"
    "${CMAKE_SOURCE_DIR}/tests/correctness/check_final_cli.py" "$<TARGET_FILE_DIR:kmeans>")
  set_tests_properties(final_cli_integration PROPERTIES TIMEOUT 180 ENVIRONMENT "OMP_DYNAMIC=FALSE")
endif()
