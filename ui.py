from imgui_bundle import imgui
from typing import Any
from state import AppState


def draw_imgui(state: AppState) -> None:
    # Create dockspace
    viewport = imgui.get_main_viewport()
    imgui.set_next_window_pos(viewport.work_pos)
    imgui.set_next_window_size(viewport.work_size)

    window_flags = (
        imgui.WindowFlags_.no_title_bar |
        imgui.WindowFlags_.no_collapse |
        imgui.WindowFlags_.no_resize |
        imgui.WindowFlags_.no_move |
        imgui.WindowFlags_.no_bring_to_front_on_focus |
        imgui.WindowFlags_.no_nav_focus |
        imgui.WindowFlags_.no_background
    )

    imgui.push_style_var(imgui.StyleVar_.window_rounding, 0.0)
    imgui.push_style_var(imgui.StyleVar_.window_padding, (0.0, 0.0))
    imgui.begin("DockSpace", None, window_flags)
    imgui.pop_style_var(2)

    dockspace_id = imgui.get_id("MyDockSpace")
    imgui.dock_space(dockspace_id, (0.0, 0.0), imgui.DockNodeFlags_.passthru_central_node)
    imgui.end()


    # Detector UI
    if state.detector is not None:
        state.detector.ui()
    # Grid UI
    if state.grid is not None:
        state.grid.ui()
        
    if state.axes is not None:
        state.axes.ui()
        
    # Hits UI
    if state.hits is not None:
        state.hits.ui()

    # Stats window (always visible)
    imgui.begin("Stats", None, imgui.WindowFlags_.no_resize | imgui.WindowFlags_.always_auto_resize)
    # Determine current rendering resolution from the canvas
    logical_w = logical_h = 0
    physical_w = physical_h = 0
    if state.canvas is not None:
        if hasattr(state.canvas, "get_logical_size"):
            try:
                logical_w, logical_h = state.canvas.get_logical_size()
            except Exception:
                pass
        elif hasattr(state.canvas, "size") and isinstance(state.canvas.size, tuple):
            logical_w, logical_h = state.canvas.size
        if hasattr(state.canvas, "get_physical_size"):
            try:
                physical_w, physical_h = state.canvas.get_physical_size()
            except Exception:
                pass
    imgui.text(f"FPS: {state.fps:0.1f}")
    imgui.text("Frame time: {0:.2f} ms".format((1.0 / state.fps * 1000.0) if state.fps > 0 else 0.0))
    if physical_w > 0 and physical_h > 0:
        imgui.text(f"Window: {int(physical_w)} x {int(physical_h)}")
    if logical_w > 0 and logical_h > 0:
        imgui.text(f"Rendering: {int(logical_w)} x {int(logical_h)}")

    gpu_name = "Unknown"
    try:
        if state.device is not None and hasattr(state.device, "adapter_info"):
            gpu_name = state.device.adapter_info.device
    except Exception:
        pass
    imgui.text(f"GPU: {gpu_name}")
    imgui.end()
