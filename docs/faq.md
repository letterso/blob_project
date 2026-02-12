# 常见问题（FAQ）

## 两个工具的区别是什么？

- `md_processor.py`：整理现有 Markdown 的图片资源，更新引用路径。
- `md_to_hugo.py`：生成 Hugo Page Bundle 目录结构，便于直接放入 Hugo 内容目录。

## 如何处理单个 Markdown 文件？

使用 `md_to_hugo.py --md-file`：

```bash
uv run md_to_hugo.py --md-file ./files/article.md
```

`md_processor.py` 当前是目录模式，使用 `--md-dir` 处理目录下所有 `*.md`。

## 原始 Markdown 文件会删除吗？

不会。两个工具默认都会保留原始 Markdown 文件。

## 会删除原始图片吗？

- `md_processor.py` 默认不删除，传 `--delete` 才删除。
- `md_to_hugo.py` 始终是复制图片，不删除原图。

## 支持哪些图片格式？

常见格式支持：`.png`、`.jpg`、`.jpeg`、`.gif`、`.webp`、`.svg`。

## 图片重名怎么处理？

发生重名时会自动处理冲突，避免覆盖已有文件（常见形式如追加数字后缀）。

## 默认输出位置在哪里？

- `md_processor.py` 默认输出到 `{md_dir}/.assets/{md_name}`。
- `md_to_hugo.py` 默认输出到源 Markdown 同级目录；若指定 `--output-dir`，则输出到目标目录。
