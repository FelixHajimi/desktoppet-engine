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
- To make the pet float, turn off `physical_sim`; to keep it in place, leave `motion` alone.
- When `anim_switch` is off the animation data is still there, it simply stops advancing. Useful for screenshots or static presentation.
- Physics runs every frame; after a plugin changes values in `update_func`, they take effect on the next frame, no manual trigger needed.
