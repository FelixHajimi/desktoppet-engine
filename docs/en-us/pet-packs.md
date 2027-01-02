[← Back to the index](index.md)

# Pet Packs

A pet is a folder under `data/pets/` containing a `config.json` and an image directory. No code is involved.

## Layout

```tree
data/pets/Test/
├─ config.json          required
├─ resource/image/      required: idle.gif, moving.gif, icon.gif
└─ plugin/              optional: pet-scoped plugin zips (scanned before data/plugin/, same id wins)
```

The folder name is free-form; the engine identifies pets by the `id` inside `config.json`.

## config.json

```json
{
    "id": "test",
    "name": "Test",
    "description": {
        "zh-cn": "测试宠物",
        "en-us": "Test pet"
    },
    "author": "FelixHajimi",
    "icon": "",
    "version": ["pre-0.0"],
    "pet_size": [128, 128],
    "load_plugin": ["pet-tools"],
    "acceleration": [0, 1],
    "elasticity": {
        "left": 15,
        "right": 15,
        "top": 0,
        "bottom": 10
    },
    "friction": {
        "left": 0,
        "right": 0,
        "top": 0,
        "bottom": 5
    }
}
```

| Key            | Type               | Description                                                                                                                | Recommended                  |
| -------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| `id`           | string             | Unique id referenced by `load_pet` in `setting.json`                                                                       | -                            |
| `name`         | string             | Display name, also the window title                                                                                        | -                            |
| `description`  | `{language: text}` | Text for the About dialog; one language is enough                                                                          | -                            |
| `author`       | string             | Shown in the About dialog                                                                                                  | -                            |
| `icon`         | string             | File name used as the window icon; an empty string means the global default                                                | -                            |
| `version`      | `[version, ...]`   | Engine versions this pack supports. Must contain the engine's `VERSION` (`pre-0.0`), otherwise startup exits immediately | `["pre-0.0"]`              |
| `pet_size`     | `[w, h]`           | Window size and animation scale, in pixels                                                                                 | `[128, 128]`                 |
| `load_plugin`  | `[id, ...]`        | Plugin ids loaded at startup                                                                                               | `[]`                         |
| `acceleration` | `[x, y]`           | Added to velocity every frame; positive `y` is downward                                                                    | `[0, 0.8~2]`                 |
| `elasticity`   | `{edge: percent}`  | Percentage of velocity kept when hitting that edge                                                                         | `bottom=10`, `left/right=15` |
| `friction`     | `{edge: pixels}`   | Velocity removed per frame while touching that edge                                                                        | `bottom=5`, others `0`       |

Only list the edges you care about in `elasticity` and `friction`; missing edges are filled with `0` at the start of every frame. `version` is checked once at startup: if the engine's `VERSION` is not listed, the process exits without a message, so old packs need the new version added after an engine upgrade. All other keys have no defaults, and a missing one aborts construction of the config object, see the [FAQ](faq.md).

## Assets

The engine requests assets by file name, so a pet only ships the files it wants to override. Lookup order:

1. `data/pets/[pet]/resource/image/[file name]`
2. `data/resource/image/movie/[file name]` (animations)
3. `data/resource/image/icon/[file name]` (icons)
4. `default.gif` inside the matching directory under `data/resource/image/`

Two file names are requested by the engine itself:

| File name    | Purpose                           |
| ------------ | --------------------------------- |
| `idle.gif`   | Played while velocity is zero     |
| `moving.gif` | Played while velocity is not zero |

The icon is whatever `config.json` puts in `icon`; when empty the global `icon/default.gif` is used.

Every animation is scaled to `pet_size`, so the source GIFs do not have to match the display size — but the aspect ratio should, otherwise the pet is distorted.

## Physics model

A 20 ms timer drives the simulation, roughly 50 frames per second. Each frame runs these steps in order:

1. **Fill defaults**: missing `elasticity` / `friction` edges become `0`.
2. **Accelerate**: `motion[0] += acceleration[0]`, `motion[1] += acceleration[1]`.
3. **Edge collision**: left, right, top, bottom are checked in that order. On a hit, the velocity component is negated and multiplied by that edge's `elasticity / 100`, and the position snaps back to the edge. The four checks form an `if / elif` chain, so **at most one collision is handled per frame**.
4. **Edge friction**: when the position sits exactly on an edge, the velocity perpendicular to it is reduced by that edge's `friction`; it is clamped to zero once the magnitude drops below the friction value.
5. **Advance**: velocity is rounded to three decimals, then added to the position.

Velocity and position are in pixels per frame, with no real-time integration, so a change in frame rate does not change the feel.

### Tuning notes

- Falls too slowly: raise `acceleration[1]` or `friction.bottom`.
- Bounces too many times: lower `elasticity.bottom` (a percentage, `10` keeps 10% each bounce).
- Sticks to a wall: `friction.left` / `right` is too high; keep horizontal friction at `0`.
- Wants to hover: set `acceleration` to `[0, 0]`, or change it live with the [Command Line](bundled-plugins.md).

None of these require a restart when changed from the command line plugin.

## Animation switching

Every frame picks an animation from the current velocity:

- with the switch on (the default) and `motion[0] >= 0.001` or `motion[1] >= 0.001`, it asks for `moving.gif`;
- otherwise it asks for `idle.gif`.

`load_movie` only sets the file and jumps to the first frame when the requested file name differs from the current one, so animations are not restarted every frame. Plugins and the command line can turn this switch off (`anim_switch`).

## Next steps

- Add behavior to the pet: [Plugins](plugins.md)
- Finer physics control: the runtime state fields in [Plugin API](plugin-api.md)
- Localized text: [Localization](localization.md)
