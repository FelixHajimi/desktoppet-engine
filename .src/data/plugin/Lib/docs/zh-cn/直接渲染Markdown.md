# 直接渲染 Markdown

`Lib.markdown` 里的 `Markdown` 是 `QTextBrowser` 的子类。渲染交给 `QTextDocument.setMarkdown()` 完成，**中间没有 HTML 这一层**：Markdown 文本进，排版好的页面出。

## 用法

```python
api.import_to_self("lib", "markdown", globals())

view = Markdown()
view.set_markdown("# Title\n\n- one item\n- another")
```

从文件读也一样直接：

```python
view.load_markdown("README.md")
```

`set_markdown` 传完文本会把滚动条拨回顶部；`load_markdown` 返回布尔值表示读成没成，失败时页面原样不动，不会变成半页白。

## 链接

`Markdown` 默认不跳转：`setOpenLinks(False)`、`setOpenExternalLinks(False)`。点链接时只发 `anchorClicked` 信号，由调用方决定怎么处理。

文档窗口就是这么用的：链接指向 `*.md` 时切换页面，其它链接只记一条日志，不会把系统浏览器叫起来。

```python
view.anchorClicked.connect(my_handler)
```

## 样式

Markdown 的标题、列表、引用块、代码块都由 `QTextDocument` 自带的 Markdown 解析器排版，不需要自己写 CSS。`Markdown` 建出来时已经是无边框、文档边距 16、按词换行优先的样式；需要留白时改 `document().setDocumentMargin()`，需要换行策略时改 `setWordWrapMode()`。

## 热身

第一次建控件最慢：字体、排版和样式引擎都是冷的。`warm_up()` 先把一个没人看的小页面完整渲染一遍（含一次 `grab()`，把首帧绘制也过掉），再把控件丢掉：

```python
warm_up()
```

调用放在插件初始化的地方，例如入口文件里、菜单摆出来之前。实测这一次要 0.6 到 1 秒，之后每建一个控件再渲染一页只要 20 到 40 毫秒。

## 中文别放进代码块

坑在这里：Markdown 里用四空格缩进的块、围栏代码块、反引号包住的片段，都按代码排版，用的是等宽字体。等宽字体一般没有中文字形，每个中文字都要单独走一次字体回退，一页一千字的中文代码块实测要 2 到 4 秒，同样内容写成正文只要 20 到 40 毫秒，差两个数量级。

所以写文档时按这个来：

- 中文一律写正文或列表项，唯一的例外是紧跟在名字后面的说明
- 反引号里只放标识符、路径、命令行，不放中文
- 代码样例里不放中文注释和中文取值，需要说明的写在代码块外面
- 树状层级用嵌套列表，不要用四空格缩进冒充代码块

判断办法很简单：反引号里或者围栏里出现汉字，就是踩坑了。

[返回概述](概述.md)
