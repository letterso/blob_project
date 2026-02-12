# Blog Project - MD 文件处理工具

本项目提供两个实用的 Markdown 文件处理工具，用于管理和组织博客内容。

## 项目结构

```
blog_project/
├── md_processor.py       # MD文件图片管理工具
├── md_to_hugo.py         # MD转换为Hugo Page Bundle工具
├── pyproject.toml        # 项目配置文件
└── files                 # MD文件目录
```

## 工具介绍

### 1. md_processor.py - MD文件图片处理工具

**功能**: 集中管理 MD 文件中的图片，提取图片引用并整理到统一的 `.assets` 目录。

**特性**:
- 支持 Markdown 格式图片：`![alt](path)`
- 支持 HTML 格式图片：`<img src="..." />`
- 智能路径解析和文件查找
- 支持自定义目标目录模板
- 图片去重和冲突处理

**使用方法**:

```bash
# 查看帮助信息
uv run md_processor.py --help

# 基本用法 - 处理指定目录下的所有MD文件
uv run md_processor.py --md-dir ./files

# 指定图片输出位置（默认：.assets/{md_name}）
uv run md_processor.py --md-dir ./files --assets-dir ./resources
```

**参数说明**:
- `--md-dir`: 必需，包含MD文件的目录路径
- `--assets-dir`: 可选，图片资源目录（默认为 `.assets/md_dir`）

**输出示例**:
```
files/
├── 相机.md
└── .assets/
    └── 相机/
        ├── kinect.jpg
        ├── kinect1.jpg
        └── 线面光源.png
```

---

### 2. md_to_hugo.py - MD转换为Hugo Page Bundle工具

**功能**: 将普通 Markdown 文件转换为 Hugo 建议的 Page Bundle 叶子包结构，方便与Hugo静态网站生成器集成。

**特性**:
- 支持处理单个文件或整个目录
- 自动创建 `{filename}/` 叶子包目录
- 文章内容保存为 `index.md`
- 可选的图片集中管理到 `images/` 目录
- 自动更新内容中的图片路径
- 保留原始MD文件
- 支持自定义输出目录

**使用方法**:

```bash
# 查看帮助信息
uv run md_to_hugo.py --help

# 处理整个目录下的所有MD文件
uv run md_to_hugo.py --md-dir ./files

# 处理单个MD文件
uv run md_to_hugo.py --md-file ./files/article.md

# 创建Page Bundle并整理图片
uv run md_to_hugo.py --md-file ./files/article.md --move-images

# 输出到指定目录
uv run md_to_hugo.py --md-dir ./files --output-dir ./output

# 完整用法：输出到指定目录并整理图片
uv run md_to_hugo.py --md-file ./files/article.md --output-dir ./output --move-images
```

**参数说明**:
- `--md-dir`: 包含MD文件的目录路径（与 `--md-file` 互斥）
- `--md-file`: 单个MD文件路径（与 `--md-dir` 互斥）
- `--output-dir`: 可选，输出目录（默认为文件所在目录）
- `--move-images`: 可选标志，启用图片移动功能

**输出示例**:
```
相机/                    # Page Bundle 叶子包
├── index.md            # 转换后的文章内容
└── images/             # 文章专有图片目录（启用 --move-images 时生成）
    ├── kinect.jpg
    ├── kinect1.jpg
    └── 线面光源.png
```

**Hugo配置示例**:

在 Hugo 项目中使用生成的 Page Bundle:
```
content/
└── posts/
    └── 相机/           # Page Bundle
        ├── index.md
        └── images/
            ├── kinect.jpg
            └── ...
```

在 `index.md` 中引用本地图片:
```markdown
![Kinect相机](images/kinect.jpg)
```

---

## 快速开始

### 环境要求

- Python 3.12+
- uv 包管理工具

### 安装依赖

```bash
# 本项目暂无外部依赖
uv sync
```

### 示例工作流

#### 场景1: 整理现有图片

```bash
# 使用 md_processor.py 集中管理现有MD文件的图片
uv run md_processor.py --md-dir ./files
```

#### 场景2: 转换为Hugo格式

```bash
# 转换整个目录到Hugo格式
uv run md_to_hugo.py --md-dir ./files --output-dir ./hugo_content --move-images

# 或转换单个文件
uv run md_to_hugo.py --md-file ./files/article.md --output-dir ./hugo_content --move-images

# 然后将输出目录中的文件复制到 Hugo 项目的 content/posts/ 目录
```

---

## 常见问题

**Q: 两个工具的区别是什么？**

A:
- `md_processor.py`: 用于**整理现有MD文件**，集中管理图片到 `.assets` 目录
- `md_to_hugo.py`: 用于**准备Hugo内容**，创建符合Hugo规范的 Page Bundle 结构

**Q: 如何处理单个文件？**

A: 使用 `--md-file` 参数指定单个MD文件路径即可，而不是 `--md-dir` 参数。

**Q: 如何处理图片冲突？**

A: 两个工具都会在文件名冲突时自动添加数字后缀（如 `image-1.png`, `image-2.png`）

**Q: 原始MD文件会被删除吗？**

A: 不会。两个工具都会保留原始MD文件，仅复制内容或创建新结构。

**Q: 支持哪些图片格式？**

A: 常见格式都支持：`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg`

**Q: 默认的输出位置是哪里？**

A: 
- 如果使用 `--md-dir` 或 `--md-file`，默认输出到文件所在目录
- 若指定 `--output-dir`，则输出到指定的目录

---

## 开发说明

项目使用 `uv` 进行包管理和运行。代码遵循简洁清晰的原则。

### 项目配置 (pyproject.toml)

```toml
[project]
name = "blog-project"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
md-processor = "md_processor:main"
```

### 运行测试

```bash
# 使用 uv run 执行脚本
uv run md_to_hugo.py --md-dir ./files --move-images
```

---

## License

MIT
