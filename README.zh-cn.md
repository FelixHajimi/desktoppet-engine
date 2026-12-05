# DesktopPet-Engine（桌宠引擎）

[![GitHub Repo stars](https://img.shields.io/github/stars/FelixHajimi/desktoppet-engine?style=social)](https://github.com/FelixHajimi/desktoppet-engine)
[![GitHub forks](https://img.shields.io/github/forks/FelixHajimi/desktoppet-engine?style=social)](https://github.com/FelixHajimi/desktoppet-engine)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

一个基于 Qt（通过 `qtpy`）的轻量桌宠引擎。无边框、透明背景、始终置顶的小窗口，会受重力下落、碰屏幕边缘反弹、被鼠标甩出后带着速度继续飞，并播放 GIF 动画。桌宠是纯数据，其余能力全部来自 zip 打包的 Python 插件。

---

## 功能

**给用户**

- **桌面宠物**：受重力下落、碰到屏幕边缘反弹、落地后因摩擦减速
- **拖拽甩出**：松开左键后，按你甩动的速度继续飞
- **状态动画**：静止与运动两种动画随当前速度自动切换
- **右键菜单**：退出、关于，以及每个已加载插件各自的一组菜单
- **始终置顶**：不会被其他窗口压住
- **多语言**：内置中文与英文，改一个配置项即可切换

**给开发者**

- **桌宠即数据包**：一份 `config.json` 加几张 GIF，不用写代码
- **物理参数可调**：加速度、四边弹性、四边摩擦
- **zip 插件系统**：插件是 Python 包，直接从 zip 读进内存运行，不落盘解压
- **声明式菜单**：插件用一个列表结构就能发布自己的全部菜单
- **运行日志**：`data/log/` 下每次运行一份完整记录，另有按小时分片的告警与错误日志

---

## 环境要求

- Python 3.8 及以上
- `qtpy`，以及它支持的任一 Qt 绑定（`PySide6`、`PyQt5`、`PySide2`、`PyQt6`）

```bash
pip install PySide6 qtpy
```

Windows 7 上请选择仍支持它的绑定，例如 `pip install PyQt5 qtpy`。

---

## 快速开始

```bash
cd .src
python run.py
```

首次启动时引擎会自动补齐缺失的 `data/` 目录骨架，随后按 `data/setting.json` 的 `load_pet` 加载对应桌宠。

```
.src/
├─ run.py             入口，负责注册包
├─ app.py             目录骨架、Qt 应用与事件循环
├─ init.py            读取 setting.json 与桌宠配置
├─ window.py          窗口、动画与主循环
├─ physics.py         每帧的物理计算
├─ plugin_manager.py  插件的加载与卸载
├─ common/            配置模型、菜单项、路径与全局状态
└─ data/
   ├─ setting.json     启动配置
   ├─ language.json    引擎界面文案
   ├─ log/             运行日志
   ├─ pets/[桌宠]/     config.json + resource/image
   ├─ plugin/          全局插件，.zip 形式
   └─ resource/image/  兜底素材：icon/ 与 movie/
```

---

## 文档

详细说明在 [`docs/zh-cn/`](docs/zh-cn/README.md)：开始使用、制作桌宠、插件开发、插件 API、内置插件、多语言与常见问题。

---

## 打包插件

插件只从 `data/plugin/` 下的 `.zip` 读取。源码目录留着继续编辑，压缩包放在它旁边、与目录同名，且内容必须在压缩包根目录——也就是说 `config.json` 与 `enter.py` 要直接位于 `Test.zip` 内。

以 `_` 开头的目录是模板，不用于发布。仓库自带打包脚本 `package.py`：在 `.src` 目录下运行 `python package.py`，它会清掉旧 zip 并把每个非 `_` 开头的目录重新打成同名 zip。

---

## 许可证

Apache License 2.0，全文见 [LICENSE](LICENSE)。
