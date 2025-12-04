import math
import pylinalg as la
import pygfx as gfx
from rendercanvas.auto import RenderCanvas
from rendercanvas.contexts import WgpuContext
from wgpu.utils.imgui import ImguiRenderer
from imgui_bundle import imgui
from detector import Detector
from helpers import GridHelper, AxesHelper
from state import AppState
from ui import draw_imgui
from event.hits import HitsContainer


def setup() -> AppState:
    """Create graphics state and return it. Called once at start."""
    state = AppState()

    canvas = RenderCanvas(
        size=(1024, 768),
        title="pygfx + ImGui Template with Docking",
        update_mode="continuous",
        #vsync=True,  # Use vsync for accurate 60 FPS
        max_fps=999,
    )
    renderer = gfx.renderers.WgpuRenderer(canvas)

    scene = gfx.Scene()

    # Create a grid
    grid = GridHelper()
    scene.add(grid)
    
    # Make sure that the axes are clearly visible and on top of the grid
    axes = AxesHelper()
    scene.add(axes)
    
    detector = Detector()
    scene.add(detector)

    import json
    import pathlib
    TMP_PATH_JSON = pathlib.Path("/Users/davidenicotra/Projects/VELOvis/Assets/Resources/SampleEvents/velo_event_1.json")
    with open(TMP_PATH_JSON, 'r') as f:
        event_data = json.load(f)
    
    x = event_data['x']
    y = event_data['y']
    z = event_data['z']
    positions = list(zip(x, y, z))
    
    
    
    hits = HitsContainer(
        positions=positions,
        #colors=[(1.0, 0.0, 0.0, 1.0), (0.0, 1.0, 0.0, 1.0), (0.0, 0.0, 1.0, 1.0)],
        #sizes=[0.1, 0.2, 0.3],
    )
    scene.add(hits)

    camera = gfx.PerspectiveCamera(70)
    camera.local.position = (0, 0, 5)

    gfx.OrbitController(camera, register_events=renderer, target=(0, 0, 0))

    # ImGui setup
    state.device = renderer.device
    present = canvas.get_context("wgpu")
    fmt = "bgra8unorm"
    try:
        assert isinstance(present, WgpuContext)
        present.configure(device=state.device, format=fmt)
    except Exception:
        # Some contexts may already be configured; ignore issues here.
        pass
    imgui_renderer = ImguiRenderer(state.device, canvas, fmt)

    # Enable docking
    io = imgui.get_io()
    io.config_flags |= imgui.ConfigFlags_.docking_enable
    # Load existing layout if present
    import os
    if os.path.exists(state.imgui_ini_path):
        try:
            imgui.load_ini_settings_from_disk(state.imgui_ini_path)
        except Exception:
            pass

    # Set external UI function
    imgui_renderer.set_gui(lambda: draw_imgui(state))

    # Store in state
    state.canvas = canvas
    state.renderer = renderer
    state.scene = scene
    state.camera = camera
    state.imgui_renderer = imgui_renderer
    state.detector = detector
    state.grid = grid
    state.axes = axes
    state.hits = hits

    return state


def update(state: AppState, dt: float) -> None:
    """Animate and render one frame. dt is seconds since last frame."""
    assert state.renderer is not None
    assert state.scene is not None
    assert state.camera is not None
    assert state.imgui_renderer is not None


    state.renderer.render(state.scene, state.camera)
    state.imgui_renderer.render()
