# QNX Neutrino RTOS 8.0 — x86_64 CMake Toolchain (QEMU x86_64 / VirtualBox)
set(CMAKE_SYSTEM_NAME QNX)
set(CMAKE_SYSTEM_PROCESSOR x86_64)

if(DEFINED ENV{QNX_HOST})
  set(QNX_HOST "$ENV{QNX_HOST}")
else()
  message(FATAL_ERROR "QNX_HOST not set. Source qnxsdp-env.sh from QNX SDP 8.0 first.")
endif()

if(DEFINED ENV{QNX_TARGET})
  set(QNX_TARGET "$ENV{QNX_TARGET}")
else()
  message(FATAL_ERROR "QNX_TARGET not set. Source qnxsdp-env.sh from QNX SDP 8.0 first.")
endif()

set(CMAKE_C_COMPILER "${QNX_HOST}/usr/bin/qcc")
set(CMAKE_C_COMPILER_TARGET "gcc_ntox86_64")
set(CMAKE_CXX_COMPILER "${QNX_HOST}/usr/bin/q++")
set(CMAKE_CXX_COMPILER_TARGET "gcc_ntox86_64_cxx")
set(CMAKE_AR "${QNX_HOST}/usr/bin/ntox86_64-ar" CACHE FILEPATH "QNX Archiver")

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_FLAGS_INIT "-Vgcc_ntox86_64 -D_QNX_SOURCE -O2 -Wall")

set(CMAKE_FIND_ROOT_PATH "${QNX_TARGET}")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
