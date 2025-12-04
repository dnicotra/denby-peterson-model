import pygfx as gfx
from imgui_bundle import imgui, portable_file_dialogs  # type: ignore
import json
import os
from typing import Dict, Any, List


class Module(gfx.Mesh):
    def __init__(self, z: int, xy_size: int, thickness: float = 0.1):
        geometry = gfx.box_geometry(xy_size, xy_size, thickness)  # type: ignore
        material = gfx.MeshBasicMaterial(color=(0.2, 0.7, 0.3), wireframe=True)
        super().__init__(geometry, material)
        self.world.position = (0, 0, z)
        self.z = z
        self.xy_size = xy_size
        self.thickness = thickness


class Detector(gfx.Group):

    def __init__(self):
        super().__init__()
        self.open_json_file_selection = None
        self.save_json_file_selection = None
        # UI state for push/pop
        self.ui_z = 0
        self.ui_xy_size = 10
        # Recent files
        self.recent_file_path = os.path.join(os.getcwd(), "recent.json")
        self.recent_files: List[str] = self._load_recent_files()
        self.show_recent_menu = False
        
    def add_module(self, z: int, xy_size: int = 10, thickness: float = 0.1) -> None:
        module = Module(z, xy_size, thickness)
        self.add(module)
    
    def push_module(self, z: int, xy_size: int) -> None:
        """Add a module to the end of the detector."""
        self.add_module(z, xy_size)
    
    def pop_module(self) -> tuple[int, int] | None:
        """Remove the last module and return its z and xy_size values."""
        if len(self.children) > 0:
            last_child = self.children[-1]
            if isinstance(last_child, Module):
                z = last_child.z
                xy_size = last_child.xy_size
                self.remove(last_child)
                return (z, xy_size)
        return None

    def _load_recent_files(self) -> List[str]:
        """Load recent files from the JSON file."""
        if not os.path.exists(self.recent_file_path):
            return []
        try:
            with open(self.recent_file_path, 'r') as f:
                data = json.load(f)
                return data.get("recent_detector_json", [])
        except Exception as e:
            print(f"✗ Error loading recent files: {e}")
            return []
    
    def _save_recent_files(self) -> None:
        """Save recent files to the JSON file."""
        try:
            data = {"recent_detector_json": self.recent_files}
            with open(self.recent_file_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"✗ Error saving recent files: {e}")
    
    def _add_to_recent(self, file_path: str) -> None:
        """Add a file to the recent files list (max 5 entries)."""
        # Remove if already exists
        if file_path in self.recent_files:
            self.recent_files.remove(file_path)
        # Add to front
        self.recent_files.insert(0, file_path)
        # Keep only last 5
        self.recent_files = self.recent_files[:5]
        # Save to disk
        self._save_recent_files()
    
    def _load_json_from_path(self, file_path: str) -> None:
        """Load JSON configuration from a specific file path."""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            self.from_json(data)
            self._add_to_recent(file_path)
            print(f"✓ Loaded detector configuration from: {file_path}")
        except Exception as e:
            print(f"✗ Error loading JSON from {file_path}: {e}")

    def to_json(self) -> Dict[str, Any]:
        """Export detector configuration to JSON-serializable dict."""
        modules = []
        for child in self.children:
            if isinstance(child, Module):
                modules.append({
                    "z": child.z,
                    "xy_size": child.xy_size
                })
        return {
            "modules": modules
        }
    
    def from_json(self, data: Dict[str, Any]) -> None:
        """Load detector configuration from JSON-serializable dict."""
        # Clear existing modules
        for child in list(self.children):
            self.remove(child)
        
        # Add modules
        for module_data in data.get("modules", []):
            self.add_module(
                z=module_data["z"],
                xy_size=module_data["xy_size"]
            )
    
    def ui(self) -> None:
        imgui.begin("Detector")
        
        module_count = len(self.children)
        imgui.text(f"Module Count: {module_count}")
        
        if imgui.begin_table("Modules", 3, imgui.TableFlags_.borders | imgui.TableFlags_.row_bg, outer_size=imgui.ImVec2(-1, 150)):
            imgui.table_setup_column("Index")
            imgui.table_setup_column("Z Pos")
            imgui.table_setup_column("XY Size")
            imgui.table_headers_row()
            for i, child in enumerate(self.children):
                if isinstance(child, Module):
                    imgui.table_next_row()
                    imgui.table_set_column_index(0)
                    imgui.text(f"{i}")
                    imgui.table_set_column_index(1)
                    imgui.text(f"{child.z}")
                    imgui.table_set_column_index(2)
                    imgui.text(f"{child.xy_size}")
                    
            imgui.end_table()
        
        imgui.separator()
        imgui.text("Module Editor")
        
        # Input fields for z and xy_size
        _, self.ui_z = imgui.input_int("Z Pos", self.ui_z)
        _, self.ui_xy_size = imgui.input_int("XY Size", self.ui_xy_size)
        
        # Push and Pop buttons on same row
        available_width = imgui.get_content_region_avail().x
        button_width = available_width * 0.5 - imgui.get_style().item_spacing.x * 0.5
        
        if imgui.button("Push", imgui.ImVec2(button_width, 0)):
            self.push_module(self.ui_z, self.ui_xy_size)
        
        imgui.same_line()
        
        if imgui.button("Pop", imgui.ImVec2(button_width, 0)):
            result = self.pop_module()
            if result:
                self.ui_z, self.ui_xy_size = result
        
        imgui.separator()
        
        # Load and Save buttons on same row
        available_width = imgui.get_content_region_avail().x
        button_width = available_width * 0.5 - imgui.get_style().item_spacing.x * 0.5
        
        # From JSON button with right-click context menu
        if imgui.button("From JSON", imgui.ImVec2(button_width, 0)):
            self.open_json_file_selection = portable_file_dialogs.open_file(
                "Load Detector Configuration", 
                filters=["JSON Files", "*.json"]
            )
        
        # Right-click context menu for recent files
        if imgui.begin_popup_context_item("recent_files_popup"):
            imgui.text("Recent Files")
            imgui.separator()
            
            if len(self.recent_files) == 0:
                imgui.text_disabled("No recent files")
            else:
                for file_path in self.recent_files:
                    # Show only filename in menu, full path as tooltip
                    filename = os.path.basename(file_path)
                    if imgui.menu_item(filename, "", False)[0]:
                        self._load_json_from_path(file_path)
                    if imgui.is_item_hovered():
                        imgui.set_tooltip(file_path)
            
            imgui.end_popup()
        
        imgui.same_line()
        
        if imgui.button("To JSON", imgui.ImVec2(button_width, 0)):
            self.save_json_file_selection = portable_file_dialogs.save_file(
                "Save Detector Configuration", 
                filters=["JSON Files", "*.json"], 
                default_path="detector_config.json"
            )
            
        if self.open_json_file_selection and self.open_json_file_selection.ready():
            file_path = self.open_json_file_selection.result()
            if file_path and len(file_path) > 0:
                self._load_json_from_path(file_path[0])
            self.open_json_file_selection = None
        
        if self.save_json_file_selection and self.save_json_file_selection.ready():
            file_path = self.save_json_file_selection.result()
            if file_path:
                try:
                    with open(file_path, 'w') as f:
                        json.dump(self.to_json(), f, indent=2)
                    print(f"✓ Saved detector configuration to: {file_path}")
                except Exception as e:
                    print(f"✗ Error saving JSON: {e}")
            self.save_json_file_selection = None

        imgui.end()
    
    
    