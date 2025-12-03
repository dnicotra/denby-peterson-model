# pygfx + Dear ImGui Template

A real-time 3D rendering application template combining **[pygfx](https://github.com/pygfx/pygfx)** (WebGPU-based graphics) with **[Dear ImGui](https://github.com/ocornut/imgui)** (via [imgui-bundle](https://github.com/pthom/imgui_bundle)) for creating interactive 3D applications with professional UI docking layouts.

## Features

- ⚡ **WebGPU-based rendering** - Modern GPU acceleration via `wgpu` and `pygfx`
- 🎮 **Continuous game-loop architecture** - Smooth 60+ FPS rendering
- 🖼️ **ImGui docking** - Professional multi-window UI with persistent layouts
- 📊 **Real-time stats** - FPS monitoring, GPU info, and resolution display
- 🎯 **Interactive 3D camera** - Orbit controls with mouse/trackpad
- 🔄 **State management** - Clean separation of concerns via `AppState`
- 🎨 **Animated 3D scene** - Example rotating cube with Phong shading

## Screenshot

The template includes a rotating 3D cube with dockable UI panels showing controls and real-time stats:

![Template Screenshot](docs/screenshot.png)
*(Stats panel shows FPS, frame time, resolution, and GPU info; Controls panel adjusts rotation speed)*

## Requirements

- **Python 3.13+**
- **uv** package manager ([installation instructions](https://github.com/astral-sh/uv))

## Installation

1. Clone the repository:
```bash
git clone <your-repository-url>
cd template
```

2. Install dependencies using `uv`:
```bash
uv sync
```

That's it! The `uv` tool will automatically create a virtual environment and install all required dependencies.

## Usage

### Basic Run

```bash
uv run main.py
```

### macOS Users

On macOS, you may see harmless Objective-C warnings about duplicate GLFW classes (both `glfw` and `imgui-bundle` include libglfw). Use the provided wrapper script to suppress these:

```bash
./run.sh
```

### UI Layout

The application uses ImGui docking, allowing you to:
- **Drag panel headers** to dock/undock windows
- **Resize panels** by dragging borders
- **Persist layout** - Your window arrangement is automatically saved to `imgui.ini`

## Project Structure

```
.
├── main.py           # Entry point - continuous render loop
├── app.py            # setup() and update() functions
├── state.py          # AppState class - all mutable state
├── ui.py             # ImGui docking layout and UI panels
├── run.sh            # macOS wrapper to filter GLFW warnings
├── pyproject.toml    # Project metadata and dependencies
└── README.md         # This file
```

### Architecture

The application follows a **setup-update loop** pattern:

1. **`main.py`** - Drives the continuous render loop at target FPS
2. **`app.py`** - Contains:
   - `setup()` - One-time initialization of graphics resources
   - `update(state, dt)` - Per-frame logic and rendering
3. **`state.py`** - Single `AppState` class holding all mutable application state
4. **`ui.py`** - ImGui docking layout and UI panel definitions

**Critical design principle**: All state flows through `AppState` - no global variables or module-level state.

## Development

### Adding New Features

**New UI Controls**:
```python
# In ui.py, within draw_imgui() or new imgui.begin() blocks
imgui.begin("My New Panel")
changed, val = imgui.slider_float("My Setting", state.my_value, 0.0, 10.0)
if changed:
    state.my_value = val
imgui.end()
```

**New 3D Objects**:
```python
# In app.py setup() function
my_object = gfx.Mesh(gfx.sphere_geometry(radius=0.5), gfx.MeshPhongMaterial())
scene.add(my_object)
state.my_object = my_object  # Store in AppState
```

**Animation Logic**:
```python
# In app.py update() function
state.my_object.local.position = (math.sin(state._angle) * 2, 0, 0)
```

**New Settings**:
```python
# In state.py AppState.__init__()
self.my_setting = 1.0  # Public setting
self._my_internal_value = 0.0  # Internal state (prefixed with _)
```

### Mathematics

The template uses **[pylinalg](https://github.com/pygfx/pylinalg)** for linear algebra operations:

```python
import pylinalg as la

# Rotation example from app.py
rotation_quat = la.quat_from_axis_angle((0.0, 1.0, 0.0), angle)
cube.local.rotation = rotation_quat
```

### State Management Conventions

- **Public properties**: User-facing settings (e.g., `rotation_speed`)
- **Internal properties**: Prefixed with `_` (e.g., `_angle` for animation tracking)
- **Optional types**: For objects initialized in `setup()` (e.g., `canvas: Optional[Any]`)

### FPS Tracking

FPS uses exponential moving average (EMA) with `alpha=0.1` for smooth display:
```python
inst_fps = 1.0 / dt
state.fps = (1 - state._fps_alpha) * state.fps + state._fps_alpha * inst_fps
```

## Dependencies

Core dependencies (auto-installed via `uv sync`):

- **[pygfx](https://github.com/pygfx/pygfx)** (≥0.15.3) - High-performance 3D rendering
- **[imgui-bundle](https://github.com/pthom/imgui_bundle)** (≥1.92.5) - Dear ImGui Python bindings
- **[wgpu](https://github.com/pygfx/wgpu-py)** (≥0.28.1) - WebGPU implementation for Python
- **[glfw](https://github.com/FlorianRhiem/pyGLFW)** (≥2.10.0) - Window and input handling
- **[pylinalg](https://github.com/pygfx/pylinalg)** (≥0.4.0) - Linear algebra utilities

## Known Issues

### macOS GLFW Warnings

On macOS, you may see warnings like:
```
objc[12345]: Class GLFWContentView is implemented in both /path/one and /path/two. 
One of the two will be used. Which one is undefined.
```

**These are cosmetic and don't affect functionality.** Both `glfw` and `imgui-bundle` bundle libglfw internally, but they coexist without issues. Use `./run.sh` to filter these warnings from output.

## Customization

### Window Settings

Edit in `app.py` `setup()` function:
```python
canvas = RenderCanvas(
    size=(1024, 768),      # Window size (default: 1024x768)
    title="My App Title",  # Window title
    max_fps=999,           # Maximum FPS (or use vsync=True for locked 60)
)
```

### Camera Position

```python
camera.local.position = (0, 0, 5)  # X, Y, Z coordinates
```

### Lighting

```python
# Directional light
light = gfx.DirectionalLight()
light.local.position = (3, 5, 3)
scene.add(light)

# Ambient light (global illumination)
scene.add(gfx.AmbientLight(intensity=0.3))
```

## Contributing

This is a template repository. Feel free to fork and customize for your own projects!

## License

[Add your license here]

## Resources

- [pygfx Documentation](https://docs.pygfx.org/)
- [Dear ImGui Documentation](https://github.com/ocornut/imgui)
- [WebGPU Specification](https://www.w3.org/TR/webgpu/)
- [imgui-bundle Repository](https://github.com/pthom/imgui_bundle)
