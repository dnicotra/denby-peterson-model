import pygfx as gfx
from imgui_bundle import imgui
import numpy as np

class HitsContainer(gfx.Points):
    
    def generate_material(self, size_mode: str, color_mode: str, size=None, color=None) -> gfx.PointsMaterial:
        return gfx.PointsMaterial(
            size_mode=size_mode,
            color_mode=color_mode,
            size=size, # type: ignore
            color=color, # type: ignore
            size_space="world",
        )
    
    def generate_geometry(self, positions, colors=None, sizes=None) -> gfx.Geometry:
        params = {}
        params['positions'] = gfx.Buffer(np.array(positions).astype(np.float32).data)
        if colors is not None:
            params['colors'] = gfx.Buffer(np.array(colors).astype(np.float32).data)
        if sizes is not None:
            params['sizes'] = gfx.Buffer(np.array(sizes).astype(np.float32).data)
            
        
        geometry = gfx.Geometry(
            **params
        )
        return geometry

    def __init__(self, positions, colors=None, sizes=None):
        self.size = 0.1
        self.color = (1.0, 0.0, 0.0, 1.0)
        self.positions = positions
        self.colors = colors
        self.sizes = sizes
        self.ui_visible = True
        
        _material = self.generate_material(
            size_mode="uniform" if sizes is None else "vertex",
            color_mode="uniform" if colors is None else "vertex",
            size=self.size,
            color=self.color,
        )
        _geometry = self.generate_geometry(positions, colors, sizes)
        
        super().__init__(_geometry, _material)
        
        
    def ui(self) -> None:
        imgui.begin("Hits")
        imgui.text(f"Count: {len(self.positions)}")

        _, self.visible = imgui.checkbox("Visible", self.visible)
            
        self.material : gfx.PointsMaterial
        changed_size, self.size = imgui.slider_float("Size", self.size, 0.01, 5.0)
        if changed_size:
            self.material.size = self.size

        changed_color, color = imgui.color_edit4("Color", list(self.color))
        if changed_color:
            self.color = tuple(color)
            self.material.color = self.color
    
            
        imgui.end()