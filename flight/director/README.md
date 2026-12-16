# Camera director

Press **P** to freeze the aircraft. Drag with the right mouse button to orbit
and use the wheel or **+ / −** to change the lens. **Tab** switches between
orbit and drone. In the drone, fly with **W A S D**, use **Q / E** to descend
or climb, hold **Shift** to accelerate and right-drag to turn. Press **J**
to save or **P** to resume flight.

## Replay and spotting

- **L** replays up to the last 20 seconds without rewinding the live flight.
  Drag the timeline to hold a frame, or use **← / →** to seek by one second.
  **Home / End** go to the first or last sample. **Enter** pauses or resumes;
  **↓ / ↑** change speed between ¼×, ½× and 1×. **L**, **Space** or **Esc** exits.
- **X** in flight cycles two ground observation points and then returns to
  the flight camera. The local pair depends on the aircraft position at
  selection: Golden Gate, waterfront or SFO. The camera pans and zooms from a
  fixed tripod. Distant terrain and buildings can block the view.
- **G** remains the moving sequence of flyby shots. **H** hides the overlay.

## Focus and export

Depth of field follows the aircraft in cinematic views (off, soft or shallow).
Normal flight retains the original auto-exposure settings without focus blur.

Native capture saves the displayed frame without the photo HUD. The 2× option
renders a separate view of the same 3D world at twice the width and height,
without 2D overlays or lens filters. A 1600 × 900 viewport produces a
3200 × 1800 PNG. The temporary target uses four times the pixels; requests
above 34 megapixels or 16384 pixels on either axis are rejected. Exiting photo
mode before readback cancels the capture. Files use `user://Bay-*.png`.

Run `godot --headless -s tests/director.gd` for camera and timeline checks.
For PNG checks, run `godot --audio-driver Dummy --disable-vsync -s tests/director.gd`
on a Vulkan display with an empty user data directory.
