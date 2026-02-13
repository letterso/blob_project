# Blog Project - Markdown 处理工具

本项目用于博客 Markdown 内容整理，包含两个命令行脚本：

- `md_processor.py`：整理 Markdown/HTML 图片引用，复制到统一目录并更新引用。
- `md_to_hugo.py`：把普通 Markdown 转为 Hugo Page Bundle（叶子包）结构。

详细说明已拆分到 `docs/` 子文档，README 仅保留基础配置与快速使用。

## 环境与配置

- Python `3.10+`（建议 `3.12+`）
- `uv` 包管理工具

安装依赖：

```bash
uv sync
```

项目依赖（见 `pyproject.toml`）包含：`click`、`ruff`、`pyright`。

## 最近变更（2026-02）

- 两个脚本已统一为 Python 3.10+ 类型标注风格（如 `Path | None`、`list[...]`）。
- 文档字符串与注释已按“意图优先”方式精简，减少冗余实现细节描述。
- `md_processor.py --delete` 删除策略已收敛为：仅删除本次成功复制的源图片，避免误删。

## 基本使用

查看帮助：

```bash
uv run md_processor.py --help
uv run md_to_hugo.py --help
```

常用命令：

```bash
# 处理目录内所有 Markdown 图片引用
uv run md_processor.py --md-dir ./files

# 自定义图片目标目录模板
uv run md_processor.py --md-dir ./files --target-dir "{md_dir}/resources/{md_name}"

# 转换目录内 Markdown 为 Hugo 叶子包
uv run md_to_hugo.py --md-dir ./files --move-images

# 转换单个文件并输出到指定目录
uv run md_to_hugo.py --md-file ./files/article.md --output-dir ./output --move-images
```

## 文档导航

- [md_processor 详细说明](docs/md_processor.md)
- [md_to_hugo 详细说明](docs/md_to_hugo.md)
- [常见问题（FAQ）](docs/faq.md)
- [变更记录（Changelog）](docs/changelog.md)

## License

MIT
