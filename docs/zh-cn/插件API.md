[← 返回目录](目录.md)

# 插件 API

插件加载时，引擎会构造一个 `API` 实例并注入为模块全局变量 `api`。入口文件通过 `from .plugin import *` 拿到它，之后所有与引擎的交互都经由这个对象。

## api 的属性

| 属性 | 类型 | 说明 |
|---|---|---|
| `api.plugin_id` | str | 本插件的 id，与 `config.json` 一致 |
| `api.menu_structure` | list | 本插件要添加的菜单项，赋值即生效，每次右键都会重新读取 |
| `api.classes` | 对象 | 声明菜单用的类：`ElementItem`、`ContainerItemHead`、`ContainerItem`、`MenuStructure`、`UpdateFuncItem` |
| `api.v` | 运行时状态 | 位置、速度、物理开关等，字段见下 |
| `api.main_window` | 桌宠窗口 | 可以调用窗口自己的方法，如 `move()`、`load_movie()` |
| `api.translater` | `Translater` | 绑定本插件 `language.json` 的翻译器；插件没有这个文件时是空表翻译器，取值一律回落 |
| `api.plugin_manager` | 插件管理器 | 与 `api.main_window.plugin_manager` 同一个对象，可以加载、卸载、重载别的插件 |
| `api.update_func` | list | 自己的定时回调清单，元素是 `UpdateFuncItem`，由引擎每帧检查 |
| `api.pet_config` | `PetConfig` | 当前桌宠的配置，见下文 |
| `api.setting` | `Setting` | 启动配置，即 `setting.json` 的两个字段 |
| `api.dir_path` | `DirPath` | 引擎收集到的各条绝对路径；`pet` 是 `(桌宠目录, Pet)` 二元组，`pet[1].config` 指向 `config.json` |
| `api.data_dir` | str | 本插件专属的数据目录，`data/pets/[桌宠]/plugin_data/[id]`，构造 `api` 时按 `id` 建好 |
| `api.left_edge` / `right_edge` / `top_edge` / `bottom_edge` | int | 主屏可用区域的四条边界 |
| `api.import_from(id, key, dict)` | 方法 | 从别的插件 zip 根目录取 `<key>.py`，执行一次并把名字注入 `dict`；成功返回 `True`，见下 |
| `api.restart()` | 方法 | 软重启：重读设置与桌宠配置，换一个新窗口，见下 |

`api.classes.ContainerItem` 与 `api.classes.MenuStructure` 只是类型别名，用于写注解，不能实例化。

## 复用其他插件的库

`api.import_from` 用来拿 `Lib` 里的声明，不必再复制一份 `plugin.py`：

```python
__dict__ = {}
if not api.import_from("lib", "plugin", __dict__):
    raise RuntimeError("Lib is not available")
```

- 目标插件还没加载时会顺手 `load(id)` 一次，加载失败记 `log.plugin.import_failed` 并返回 `False`。
- zip 里没有 `<key>.py` 时记 `log.plugin.import_missing` 并返回 `False`。
- 同一对 `(id, key)` 只执行一次，之后从缓存注入；`dict` 里已有的同名项会被覆盖。
- 目标插件 `unload` 时这份缓存一并清掉，重载后重新执行。

## 软重启

`api.restart()` 不结束进程，只换一套运行时：

1. 停主循环、停动画、关掉旧窗口；
2. 重新读 `data/setting.json` 与 `setting.load_pet` 对应桌宠的 `config.json`，重建 `state.pet_config` 与 `state.dir_path.pet`；
3. 重读 `data/language.json`，生成新的 `state.translater`；
4. 构造一个新 `Window` 并 `show()`。

旧窗口的 `PluginManager` 与各插件的 `api` 随窗口一起丢弃，所以**插件自身的运行状态不会保留**，新窗口按新的 `load_plugin` 重新走一遍加载。`self.main_window` 会指向新窗口。PetTools 设置页的“保存/重启”就是先写文件、再调这个方法。

## 菜单结构

`api.menu_structure` 是一个列表，元素是 `ElementItem`，或者一个嵌套列表（表示子菜单）：

| 元素 | 含义 |
|---|---|
| `ElementItem("$", label, callback)` | 普通动作。点击时直接调用 `callback`，不传参数 |
| `ElementItem("#", label, obj)` | 模板项。构建菜单时调用 `obj.init()`，点击时调用 `obj.trigger()` |
| `ElementItem("-")` | 分隔线 |
| `[ContainerItemHead("/", title), ...]` | 子菜单，头部项设置这个子菜单的标题 |
| `[item, ...]`（首个不是头部项） | 无标题子菜单 |

`type` 字段只是字符串标记，引擎按它决定怎么绑定回调。

### 示例

```python
class PhysicsItem(Core.PluginMenuItemTemplate):
    def init(self):
        # 每次右键菜单展开前执行，适合刷新状态相关的 label
        self.label = "Physics: on" if api.v.physical_sim else "Physics: off"

    def trigger(self):
        api.v.physical_sim = not api.v.physical_sim


api.menu_structure = [
    [
        api.classes.ContainerItemHead("/", "Tools"),
        api.classes.ElementItem("$", "Print position", lambda: print(api.v.position)),
        api.classes.ElementItem("-"),
        [
            api.classes.ContainerItemHead("/", "Physics"),
            api.classes.ElementItem("#", "Toggle", PhysicsItem()),
        ],
    ],
    api.classes.ElementItem("#", "Reset", ResetItem()),
]
```

注意 `#` 项的菜单文字来自构造 `ElementItem` 时传入的 `label`，`init()` 拿不到 `QAction`，因此在 `init()` 里改 `self.label` 不会影响菜单显示。需要随状态变化的文字时，改在构造 `api.menu_structure` 的时机（菜单每次右键重建，赋值前后不同就会反映出来），或者干脆自己做窗口和按钮。

## 运行时状态 api.v

| 字段 | 说明 |
|---|---|
| `press_pos` | 按下鼠标时窗口内的相对坐标，拖动时用于计算偏移 |
| `position` | `[x, y]` 窗口左上角坐标，浮点；物理模拟每帧累加速度后它带小数 |
| `motion` | `[x, y]` 每帧速度，浮点，物理模拟读写它并按三位小数取整 |
| `physical_sim` | 是否启用物理模拟；拖动期间为 `False`，松手后恢复 `True` |
| `anim_switch` | 是否启用静止/运动动画自动切换 |
| `last_pos` | 上一帧的全局光标位置，用于计算拖动速度 |

桌宠配置挂在 `api.pet_config` 上，字段与 `data/pets/[桌宠]/config.json` 一一对应：`id`、`name`、`description`、`author`、`icon`、`version`、`pet_size`、`load_plugin`、`acceleration`、`elasticity`、`friction`。直接改它会影响当前运行，例如把 `acceleration` 设成 `[0, 0]` 就能让桌宠停住；这些改动不会写回文件。

物理参数的类型是原始容器（`list`、`dict`），所以插件可以原地修改；替换成新对象同样生效。

## 桌宠窗口 api.main_window

常用成员：

| 成员 | 说明 |
|---|---|
| `move(x, y)` | 移动窗口，标准 Qt 方法 |
| `load_movie(id)` | 按素材查找规则切换动画，文件名相同则跳过重载 |
| `movie` | 当前 `QMovie`，可 `setPaused()`、`jumpToFrame()`、`setScaledSize()` |
| `pet` | 显示动画的 `QLabel`，尺寸与 `pet_size` 一致 |
| `plugin_manager` | 插件管理器，能力见 [插件开发](插件开发.md) 的加载流程 |
| `main_timer` | 20ms 主循环定时器，可以停掉以冻结模拟 |
| `resize(w, h)` | 改窗口尺寸；改尺寸后通常还要同步 `movie.setScaledSize()` 与 `pet.setGeometry()` |

## 翻译器

```python
translator = api.translater
text = translator.gt("myplugin.title", "Title")
```

`api.translater` 是属性，构造 `api` 时读取一次插件 zip 里的 `language.json`，之后不会自己刷新——改了文案要重载插件。插件没有 `language.json` 时拿到的是一个空表翻译器，不是 `None`：任何 key 都会走回落，返回你传的 `fallback`。

`Translater` 有三个取值方法：

| 方法 | 说明 |
|---|---|
| `ffi(item, fallback="")` | 从一个 `{语言: 文案}` 字典里按当前语言取值，缺当前语言就退 `en-us`，再缺返回 `fallback` |
| `ffm(key, fallback="")` | 从整张语言表里按 key 取，内部调 `ffi`；缺 key 时记一次日志并返回 `fallback` |
| `gt(key, fallback="", **kwargs)` | 在 `ffm` 之上再做一次 `str.format`，`kwargs` 会替换文案里的 `{name}` 占位 |

```python
text = api.translater.gt("myplugin.count", "Loaded {count} plugins", count=3)
```

同一个 key 缺失只会记一次日志，不会每帧刷屏。键名与回落规则见 [多语言](多语言.md)。

## 日志

`api` 里没有 logger 字段，插件直接用标准库：

```python
import logging

logger = logging.getLogger(f"plugin_{api.plugin_id}")
logger.info("menu built")
```

引擎已在启动时配置好根 logger，记录会落进同一份日志文件，细节见 [插件开发](插件开发.md) 的“日志”一节。

## 存根文件里的其他内容

`plugin.py` 里还定义了：

- `Core.PluginMenuItemTemplate`：模板项基类，`init()` 与 `trigger()` 都是空实现，继承它只是为了少写两个方法。
- `Core.Variable` / `Core.MainWindow` / `Core.Translater`：类型存根，仅用于注解，不要实例化。
- 模块级 `destroy()`：卸载插件时会被调用一次（`PluginManager.unload` 里检查 `hasattr(module, "destroy")`），适合放停定时器、关窗口、写回状态一类的清理逻辑。

## 下一步

- 现成例子：[内置插件](内置插件.md)
- 文案怎么写：[多语言](多语言.md)
- 加载与打包细节：[插件开发](插件开发.md)
