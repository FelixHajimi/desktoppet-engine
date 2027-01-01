# API 与模块级函数

## API: 注入给每个插件的门面

插件模块里不用 import，直接写 `api.` 就是它。

- `menu_structure` 插件自己的菜单, 写这里就会被并进程序菜单
- `v` 运行期状态
- `plugin_manager` 插件管理器
- `update_func` 定时回调列表
- `plugin_id` 当前插件 id
- `pet_config` 桌宠配置
- `setting` 引擎设置
- `dir_path` 数据目录
- `data_dir` 数据目录路径
- `left_edge` 左边界
- `right_edge` 右边界
- `top_edge` 上边界
- `bottom_edge` 下边界
- `T` 插件自己的翻译器
- `classes` 声明式菜单项
- `main_window` 主窗口
- `import_to` 初始化另一个插件的模块, 返回是否成功
- `import_to_self` 初始化一个模块并合并进当前命名空间, 返回是否成功
- `restart` 软重启

## 三个常用入口

`import_to_self` 是拿来当「import 用」的，返回布尔值，失败就能早点报错：

```python
if typing.TYPE_CHECKING:
    from .plugin import *

if not api.import_to_self("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")
```

上面那段 `TYPE_CHECKING` 是假 import：运行时不会执行，只给编辑器做补全和类型注解。`Core`、`QtWidgets` 这些名字其实是 `import_to_self` 注进命名空间的，静态分析看不见，不写假 import 就会满屏未定义。

假 import 的写法和真 import 一样，模块 key 里的正斜杠换成点：`pages/setting` 对应 `from .pages.setting import *`。一条 `import_to_self` 配一条假 import，顺序也照着排。

`import_to` 只把那个模块初始化好登记进 `sys.modules`, 不往当前命名空间里塞名字, 返回的是成不成, 不是模块对象:

```python
if not api.import_to("lib", "about"):
    raise RuntimeError("the about module is missing")
```

模块已经在 `sys.modules` 里时直接算成功, 不会重跑一遍。想用里面的名字就用 `import_to_self`, 它拿到的名字是逐个 `setdefault` 进去的, 不会覆盖当前模块已有的同名对象。

`restart` 是软重启, 插件会被卸载再加载, 运行期的内存状态都会丢。

## 模块级

- `api` 注入进来的 API 对象
- `_menu_items` 已经建好的菜单项
- `destroy_funcs` 清理函数列表
- `destroy` 销毁插件注册的菜单项, 再跑清理函数
- `execute_action` 包住一次插件操作, 前后分别触发菜单项的 before 和 after

`destroy_funcs` 是给「不是菜单项的东西」登记清理用的，比如一个全局定时器。塞一个无参函数进去，插件卸载时它会被调用。

`execute_action` 适合包住那些耗时、会改状态的操作：

```python
execute_action(api.plugin_id, reload_plugin)
```

执行时会先让每个菜单项跑 `before`，再执行 `reload_plugin`，最后跑 `after`。菜单项可以借这两个钩子把自己临时置灰或者改回状态。

[返回概述](概述.md)
