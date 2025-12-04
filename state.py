from typing import Optional, Any
from dataclasses import dataclass, field
import os
import pygfx as gfx
from detector import Detector
from helpers import GridHelper, AxesHelper
from event.hits import HitsContainer


@dataclass(eq=False)
class AppState:
    fps: float = 0.0
    _fps_alpha: float = 0.1  # smoothing factor for EMA
    
    # objects populated by setup()
    canvas: Optional[Any] = None
    renderer: Optional[Any] = None
    scene: Optional[gfx.Scene] = None
    camera: Optional[gfx.Camera] = None
    imgui_renderer: Optional[Any] = None
    device: Optional[Any] = None
    
    # Helpers
    grid: Optional[GridHelper] = None
    axes: Optional[AxesHelper] = None
    
    detector: Optional[Detector] = None

    # Event containers
    hits: Optional[HitsContainer] = None
    
    # ImGui ini path for layout persistence
    imgui_ini_path: str = field(default_factory=lambda: os.path.join(os.getcwd(), "imgui.ini"))
