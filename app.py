import math
import pylinalg as la
import pygfx as gfx
from rendercanvas.auto import RenderCanvas
from rendercanvas.contexts import WgpuContext
from wgpu.utils.imgui import ImguiRenderer
from imgui_bundle import imgui

from state import AppState
from ui import draw_imgui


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

    # Cube primitive
    cube_geom = gfx.box_geometry(1, 1, 1)
    cube_mat = gfx.MeshPhongMaterial(color=(0.2, 0.4, 0.6, 1.0))
    cube = gfx.Mesh(cube_geom, cube_mat)
    scene.add(cube)

    # Add lighting
    light = gfx.DirectionalLight()
    light.local.position = (3, 5, 3)
    scene.add(light)
    scene.add(gfx.AmbientLight(intensity=0.3))

    camera = gfx.PerspectiveCamera(70)
    camera.local.position = (0, 0, 5)

    gfx.OrbitController(camera, register_events=renderer, target=cube.local.position)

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
    state.cube = cube

    return state


def update(state: AppState, dt: float) -> None:
    """Animate and render one frame. dt is seconds since last frame."""
    assert state.renderer is not None
    assert state.scene is not None
    assert state.camera is not None
    assert state.imgui_renderer is not None

    # Rotate cube
    if state.cube is not None:
        state._angle = (state._angle + state.rotation_speed * dt) % math.tau
        # Use pylinalg to compute quaternion around Y axis
        state.cube.local.rotation = la.quat_from_axis_angle((0.0, 1.0, 0.0), state._angle)

    state.renderer.render(state.scene, state.camera)
    state.imgui_renderer.render()
