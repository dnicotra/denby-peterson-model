#!/bin/bash
# Wrapper script to run main.py while filtering GLFW duplicate class warnings
# These warnings are cosmetic - both glfw and imgui-bundle contain libglfw but don't interfere

uv run main.py "$@" 2>&1 | grep -v "Class GLFW" | grep -v "One of the duplicates"
