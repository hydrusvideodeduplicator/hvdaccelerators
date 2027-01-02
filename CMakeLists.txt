cmake_minimum_required(VERSION 3.15...3.26)
project(${SKBUILD_PROJECT_NAME} LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17 CACHE STRING "C++ version selection")
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Python COMPONENTS Interpreter Development)
find_package(pybind11 CONFIG)

# Find Threads for C++ multithreading.
set(CMAKE_THREAD_PREFER_PTHREAD TRUE)
set(THREADS_PREFER_PTHREAD_FLAG ON)
find_package(Threads REQUIRED)

# This compiles pdq which produces the library file that will be linked below.
add_subdirectory(pdq)

# This compiles pdq which produces the library file that will be linked below.
add_subdirectory(vpdq)

pybind11_add_module(vpdq MODULE src/main.cpp src/search.cpp)
pybind11_strip(vpdq) # Reduce the size by stripping.

# std::bitset::count() is only compiled to the popcnt instruction on x86-64 with this flag.
# Searching is many times slower without it. Almost every x86-64 CPU has popcount now so this is fine.
if(NOT MSVC AND CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|AMD64|amd64)$")
    target_compile_options(vpdq PRIVATE -mpopcnt)
endif()

target_link_libraries(vpdq PUBLIC pdqlib)
target_link_libraries(vpdq PUBLIC vpdqlib)

install(TARGETS vpdq DESTINATION ${SKBUILD_PROJECT_NAME})
