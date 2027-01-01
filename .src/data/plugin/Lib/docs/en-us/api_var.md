# Runtime State

## Variable: runtime state

The main window reads and writes it every timer tick; plugins get it through `api.v`.

- `press_pos` position when the button was pressed
- `position` current position
- `motion` current velocity
- `physical_sim` whether physics simulation runs
- `anim_switch` whether animations play
- `last_pos` previous position

## Read and write notes

- `position` and `motion` are both `[x, y]` pairs; assign the whole pair when changing them, do not modify just one half.
- Turning `physical_sim` off stops physics entirely: the pet stays where it is and neither gravity nor the edges act on it any more; turn it back on to let the pet fall again.
- Turning `anim_switch` off only stops the velocity based switching; the current animation keeps looping. To really freeze on one frame, use `api.main_window.movie.setPaused(True)`.
- Physics runs every frame; after a plugin changes values in `update_func`, they take effect on the next frame, no manual trigger needed.

[Back to the overview](overview.md)
