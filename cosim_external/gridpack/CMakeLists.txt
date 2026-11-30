cmake_minimum_required(VERSION 3.18)
project(cpsguard_gridpack_federate LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(MPI REQUIRED)
find_package(HELICS REQUIRED)
find_package(GridPACK REQUIRED)

add_executable(gridpack_helics_federate gridpack_helics_federate.cpp)
target_link_libraries(gridpack_helics_federate
    PRIVATE
        MPI::MPI_CXX
        HELICS::helics-shared
        GridPACK::gridpack_pf
)
