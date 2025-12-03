from typing import Optional, Any
import os
import pygfx as gfx


class AppState:
    def __init__(self):
        self.rotation_speed = 0.8  # radians per second (cube spin)
        self.fps: float = 0.0
        self._fps_alpha: float = 0.1  # smoothing factor for EMA
        # objects populated by setup()
        self.canvas: Optional[Any] = None
        self.renderer: Optional[Any] = None
        self.scene: Optional[gfx.Scene] = None
        self.camera: Optional[gfx.Camera] = None
        self.imgui_renderer: Optional[Any] = None
        self.device: Optional[Any] = None
        self.cube: Optional[Any] = None

        self._angle: float = 0.0  # internal cube rotation angle
        # ImGui ini path for layout persistence
        self.imgui_ini_path: str = os.path.join(os.getcwd(), "imgui.ini")
