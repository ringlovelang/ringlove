cmake_minimum_required(VERSION 3.15)
project(InterpCompiled C) # Note: We use C language here

set(BUILD_DIR "${CMAKE_CURRENT_SOURCE_DIR}/interp.build")

file(GLOB NUITKA_SOURCES "${BUILD_DIR}/*.c")

find_package(Python3 REQUIRED COMPONENTS Development)

add_executable(interp_app ${NUITKA_SOURCES})

target_include_directories(interp_app PRIVATE 
    ${BUILD_DIR}
    ${Python3_INCLUDE_DIRS}
)

target_link_libraries(interp_app PRIVATE 
    ${Python3_LIBRARIES}
)

target_compile_definitions(interp_app PRIVATE 
    __NUITKA_NO_ANNOTATIONS__ 
    # Add other Nuitka-specific macros if you see errors about missing constants
)