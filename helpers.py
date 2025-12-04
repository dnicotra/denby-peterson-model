import pygfx as gfx
from imgui_bundle import imgui

class GridHelper(gfx.GridHelper):
    def __init__(self, size=100, divisions=100, color1=(1, 1, 1), color2=(0.5, 0.5, 0.5)):
        super().__init__(size=size, divisions=divisions, color1=color1, color2=color2)
        
    def ui(self) -> None:
        imgui.begin("Grid")
        changed, _ = imgui.checkbox("Visible", self.visible)
        if changed:
            self.visible = not self.visible
        
        self.material: gfx.Material
        opacity_changed, opacity = imgui.slider_float("Opacity", self.material.opacity, 0.0, 1.0)
        if opacity_changed:
            self.material.opacity = opacity
        imgui.end()
        
class AxesHelper(gfx.AxesHelper):
    def __init__(self, size=1.0, thickness=2):
        super().__init__(size=size, thickness=thickness)
        self.local.position = (0, 0.001, 0)  # Slight offset to avoid z-fighting with grid
        
    
    def ui(self) -> None:
        imgui.begin("Axes")
        changed, _ = imgui.checkbox("Visible", self.visible)
        if changed:
            self.visible = not self.visible
        imgui.end()