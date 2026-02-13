# md_to_hugo.py 详细说明

`md_to_hugo.py` 用于把普通 Markdown 文件转换为 Hugo Page Bundle（叶子包）结构。

> 当前脚本按 Python 3.10+ 语法维护，类型标注与实现风格已统一。

## 功能

- 支持目录模式与单文件模式
- 为每个 Markdown 创建同名目录，并生成 `index.md`
- 自动读取并插入 `head.md`（标题替换为文件名）
- 可选复制图片到 `images/` 并回写引用
- 保留原始 Markdown 文件
- 图片同名冲突自动追加数字后缀，避免覆盖

## 命令格式

```bash
uv run md_to_hugo.py --md-dir <目录> [--output-dir <目录>] [--move-images]
uv run md_to_hugo.py --md-file <文件> [--output-dir <目录>] [--move-images]
```

## 参数说明

- `--md-dir`：待处理目录（与 `--md-file` 互斥）
- `--md-file`：待处理单个 Markdown 文件（与 `--md-dir` 互斥）
- `--output-dir`：输出目录（默认与原文件同级）
- `--move-images`：复制引用图片到 bundle 的 `images/` 并更新引用

## 使用示例

```bash
# 查看帮助
uv run md_to_hugo.py --help

# 处理整个目录
uv run md_to_hugo.py --md-dir ./files

# 处理单个文件
uv run md_to_hugo.py --md-file ./files/article.md

# 处理单文件并整理图片
uv run md_to_hugo.py --md-file ./files/article.md --move-images

# 输出到指定目录
uv run md_to_hugo.py --md-dir ./files --output-dir ./output --move-images
```

## 输出结构示例

```text
相机/
├── index.md
└── images/
    ├── kinect.jpg
    ├── kinect1.jpg
    └── 线面光源.png
```

## Hugo 使用示例

```text
content/
└── posts/
    └── 相机/
        ├── index.md
        └── images/
            └── ...
```

在 `index.md` 中引用图片：

```markdown
![Kinect相机](images/kinect.jpg)
```

## 注意事项

- `--md-dir` 与 `--md-file` 必须且只能指定一个
- 若目标目录下已存在 `index.md`，对应文件会被跳过
- `--md-file` 模式会校验扩展名（大小写不敏感）
