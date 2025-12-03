"""Minimal pygfx + ImGui template with docking.

main() drives a continuous loop at target FPS.

Note: On macOS, you may see Objective-C warnings about duplicate GLFW classes.
These are harmless - both the glfw package and imgui-bundle include libglfw,
but they coexist without issues. Use ./run.sh to suppress these warnings.
"""

import time
#import argparse
from rendercanvas.auto import loop
from imgui_bundle import imgui

from app import setup, update


def main():
    #parser = argparse.ArgumentParser(description="Run template with setup/update loop")
    #args = parser.parse_args()
    state = setup()

    # Internal dt tracker
    last_time = time.perf_counter()

    def animate():
        nonlocal last_time
        now = time.perf_counter()
        dt = now - last_time
        last_time = now
        
        # Update FPS (exponential moving average)
        if dt > 0:
            inst_fps = 1.0 / dt
            state.fps = (1 - state._fps_alpha) * state.fps + state._fps_alpha * inst_fps if state.fps > 0 else inst_fps
        
        update(state, dt)
        assert state.canvas is not None
        state.canvas.request_draw()
        
        # Persist docking/layout to disk
        try:
            imgui.save_ini_settings_to_disk(state.imgui_ini_path)
        except Exception:
            pass

    # Hook our animate into the rendercanvas loop and run
    assert state.canvas is not None
    state.canvas.request_draw(animate)
    loop.run()


if __name__ == "__main__":
    main()
