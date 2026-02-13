# Changelog

本文档用于记录项目的重要变更。

## 2026-02-13

### Changed

- `md_processor.py` 代码规范优化：
  - 类型标注升级为 Python 3.10+ 风格（`|` 联合类型、内建泛型）
  - 图片匹配正则改为预编译，提高可读性与复用性
  - 优化注释与文档字符串，聚焦行为与边界
  - 修复 `--delete` 删除策略，仅删除本次成功复制的源文件
  - 处理摘要新增“跳过”统计
- `md_to_hugo.py` 代码规范优化：
  - 类型标注升级为 Python 3.10+ 风格
  - 图片匹配正则改为预编译
  - 注释语义优化，减少冗余实现说明
  - `--md-file` 扩展名校验改为大小写不敏感
- 文档同步更新：
  - `README.md`
  - `docs/md_processor.md`
  - `docs/md_to_hugo.md`

## 2026-02-12

### Changed

- 将 `md_processor.py` 的 CLI 从 `argparse` 重构为 `click`：
  - `--md-dir` 设为必填
  - 保留 `--target-dir` 与 `--delete` 参数语义
  - 使用 Click 退出码机制保持命令行行为一致
- 将 `md_to_hugo.py` 的 CLI 从 `argparse` 重构为 `click`：
  - 保留 `--md-dir` / `--md-file` 互斥规则
  - 保留 `--output-dir`、`--move-images` 行为
  - 修复并统一命令退出码处理
- 文档结构调整：
  - `README.md` 精简为基础说明（概览、配置、快速使用）
  - 新增并拆分详细文档到：
    - `docs/md_processor.md`
    - `docs/md_to_hugo.md`
    - `docs/faq.md`

### Notes

- 依赖配置中已包含 `click`（见 `pyproject.toml`）。
- 两个脚本的 `--help` 已验证可正常输出。
