# Copilot Instructions for pygfx + ImGui Template

## Architecture Overview

This is a real-time 3D rendering application combining **pygfx** (WebGPU-based graphics) with **Dear ImGui** (UI) via `imgui-bundle`. The architecture follows a setup-update loop pattern:

- `main.py` - Entry point driving the continuous render loop at target FPS
- `app.py` - Contains `setup()` (initialization) and `update()` (per-frame logic)
- `state.py` - Single `AppState` class holding all mutable application state
- `ui.py` - ImGui docking layout and UI panels

**Critical**: All state flows through `AppState` - never use global variables or module-level state.

## Key Technical Details

### Rendering Pipeline
- **pygfx** uses `WgpuRenderer` with WebGPU backend
- Canvas configured with `update_mode="continuous"` for game-loop style rendering
- `PanZoomController` handles camera interaction automatically
- Scene graph: add objects to `scene`, then render with `renderer.render(scene, camera)`

### ImGui Integration
- Docking enabled via `io.config_flags |= imgui.ConfigFlags_.docking_enable`
- Layout persisted to `imgui.ini` automatically on each frame
- `ImguiRenderer` from `wgpu.utils.imgui` bridges pygfx and ImGui
- Use `imgui_renderer.set_gui(lambda: draw_imgui(state))` pattern

### State Management
All mutable state lives in `AppState` with clear naming:
- Public properties: user-facing settings (e.g., `rotation_speed`)
- Internal properties: prefixed with `_` (e.g., `_angle` for animation tracking)
- Optional types for objects initialized in `setup()` (e.g., `canvas: Optional[Any]`)

## Development Workflow

### Running the Application
```bash
uv run main.py              # Run with default 60 FPS
uv run main.py --fps 120    # Run at 120 FPS
./run.sh                     # Suppress GLFW duplicate class warnings (macOS)
```

### Adding New Features
1. **New UI controls**: Add to `ui.py` within existing windows or create new `imgui.begin()` blocks
2. **New 3D objects**: Create in `setup()`, add to scene, store reference in `AppState`
3. **Animation/logic**: Implement in `update()` using `dt` for time-based calculations
4. **Settings**: Add to `AppState.__init__()` with sensible defaults

### Mathematics & Transforms
Use **pylinalg** for linear algebra operations:
```python
# Rotation example from app.py
state.cube.local.rotation = la.quat_from_axis_angle((0.0, 1.0, 0.0), angle)
```

## Project-Specific Conventions

### FPS Tracking
FPS uses exponential moving average (EMA) with alpha=0.1 for smooth display:
```python
state.fps = (1 - state._fps_alpha) * state.fps + state._fps_alpha * inst_fps
```

### Type Hints
- Use `Optional[Any]` for objects initialized after `__init__()` (wgpu/pygfx types are complex)
- Prefer explicit None checks: `assert state.canvas is not None` before use

### Error Handling
ImGui persistence operations wrapped in try-except to gracefully handle filesystem issues without crashing the render loop.

## Known Quirks

**macOS GLFW Warnings**: Both `glfw` and `imgui-bundle` bundle libglfw, causing "duplicate class" warnings. These are cosmetic and don't affect functionality. Use `./run.sh` to filter them out.

**Context Configuration**: Canvas context may already be configured in some environments - the try-except in `setup()` handles this gracefully.
