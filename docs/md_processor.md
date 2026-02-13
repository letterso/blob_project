# md_processor.py 详细说明

`md_processor.py` 用于整理 Markdown 文件中的图片资源：识别引用、复制图片到目标目录、并回写新的引用路径。

> 代码实现已按 Python 3.10+ 风格维护（联合类型 `|`、内建泛型 `list[...]` / `dict[...]`）。

## 功能

- 支持 Markdown 图片：`![alt](path)`
- 支持 HTML 图片：`<img src="..." alt="..." ...>`
- 支持目标目录模板：`{md_dir}`、`{md_name}`、`{assets_dir}`
- 默认复制图片（不删除原文件），可选删除原图
- 输出统计包含：成功、跳过、失败

## 命令格式

```bash
uv run md_processor.py --md-dir <目录> [--target-dir <模板>] [--delete]
```

## 参数说明

- `--md-dir`（必填）：Markdown 文件所在目录（仅处理当前目录下 `*.md`，不递归）
- `--target-dir`（可选）：目标目录模板
  - 默认值：`{md_dir}/.assets/{md_name}`
  - 说明：`{assets_dir}` 固定表示 `<md_dir>/.assets`
- `--delete`（可选）：处理后删除原始图片
  - 仅删除“本次已成功复制到目标目录”的源文件
  - 无法解析、格式不支持、处理失败的图片不会删除

## 目录模板示例

- `{md_dir}/.{md_name}`：图片放在 Markdown 同级目录的隐藏文件夹
- `{assets_dir}/.{md_name}`：图片放在 `<md_dir>/.assets/.{md_name}`
- `{md_dir}/images/{md_name}`：图片放在同级 `images/<md_name>`

## 使用示例

```bash
# 查看帮助
uv run md_processor.py --help

# 基本处理
uv run md_processor.py --md-dir ./files

# 指定目录模板
uv run md_processor.py --md-dir ./files --target-dir "{md_dir}/resources/{md_name}"

# 处理后删除原图
uv run md_processor.py --md-dir ./files --delete
```

## 输出结构示例

```text
files/
├── 相机.md
└── .assets/
    └── 相机/
        ├── kinect.jpg
        ├── kinect1.jpg
        └── 线面光源.png
```

## 注意事项

- 若 `alt` 为空或清洗后为空，目标文件名会回退为原文件名
- 图片路径会被统一为 Markdown 友好的正斜杠路径
- 原始 Markdown 文件会被更新图片引用
- HTML 图片会基于 `<img ...>` 标签更新 `src` 字段
