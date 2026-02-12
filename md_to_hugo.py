#!/usr/bin/env python3
"""把普通 Markdown 文件转换为 Hugo 建议的 Page bundle 叶子包。

用法:
  python md_to_hugo.py --md-dir <dir> [--output-dir <dir>] [--move-images]
  python md_to_hugo.py --md-file <file> [--output-dir <dir>] [--move-images]

行为:
  - 对指定文件或目录下的每个 `*.md`（不递归）创建同名目录（stem），将内容写入该目录下的 `index.md`。
  - 默认输出位置为文件所在目录（若指定 --output-dir 则使用指定目录）。
  - 若使用 `--move-images`，会查找 Markdown/HTML 图片引用并把对应图片复制到 `images/` 目录，同时更新引用为 `images/<name>`。
  - 保留原 md 文件。
"""

from pathlib import Path
import argparse
import re
import shutil
import os
from typing import Optional


IMAGE_PATTERN_MD = r'!\[([^\]]*)\]\(([^)]+)\)'
IMAGE_PATTERN_HTML = r'<img[^>]*src=["\']([^"\'>]+)["\'][^>]*>'


def resolve_path(image_path: str, md_path: Path) -> Optional[Path]:
	image_path = image_path.strip()
	if os.path.isabs(image_path):
		p = Path(image_path)
	else:
		p = (md_path.parent / image_path).resolve()
	return p if p.exists() and p.is_file() else None


def safe_copy(src: Path, dst_dir: Path) -> Path:
	dst_dir.mkdir(parents=True, exist_ok=True)
	dst = dst_dir / src.name
	if dst.exists():
		# 如果同名文件存在，避免覆盖，添加数字后缀
		stem = src.stem
		suf = src.suffix
		i = 1
		while True:
			candidate = dst_dir / f"{stem}-{i}{suf}"
			if not candidate.exists():
				dst = candidate
				break
			i += 1
	shutil.copy2(src, dst)
	return dst


def process_md(md_path: Path, output_dir: Optional[Path] = None, move_images: bool = False) -> None:
	stem = md_path.stem
	target_parent = output_dir if output_dir else md_path.parent
	bundle_dir = target_parent / stem

	if (bundle_dir / 'index.md').exists():
		print(f"跳过 {md_path.name}: {bundle_dir / 'index.md'} 已存在")
		return

	# 读取 head.md 并替换 title
	head_path = Path(__file__).parent / 'head.md'
	if head_path.exists():
		head_content = head_path.read_text(encoding='utf-8')
		# 替换 title 为 md 文件名
		head_content = re.sub(r'title:\s*"[^"]*"', f'title:       "{stem}"', head_content)
		content = head_content + md_path.read_text(encoding='utf-8')
	else:
		content = md_path.read_text(encoding='utf-8')

	if move_images:
		images_dir = bundle_dir / 'images'

		# 处理 Markdown 图片 ![alt](path)
		def repl_md(m):
			alt, src = m.group(1), m.group(2)
			resolved = resolve_path(src, md_path)
			if not resolved:
				return m.group(0)
			copied = safe_copy(resolved, images_dir)
			newpath = f"images/{copied.name}"
			return f"![{alt}]({newpath})"

		content = re.sub(IMAGE_PATTERN_MD, repl_md, content)

		# 处理 HTML 图片 <img src="...">
		def repl_html(m):
			src = m.group(1)
			resolved = resolve_path(src, md_path)
			if not resolved:
				return m.group(0)
			copied = safe_copy(resolved, images_dir)
			newtag = re.sub(r'src=["\'][^"\']+["\']', f'src="images/{copied.name}"', m.group(0))
			return newtag

		content = re.sub(IMAGE_PATTERN_HTML, repl_html, content)

	# 创建包目录并写入 index.md
	bundle_dir.mkdir(parents=True, exist_ok=True)
	index_path = bundle_dir / 'index.md'
	index_path.write_text(content, encoding='utf-8')

	try:
		rel = os.path.relpath(str(bundle_dir), str(Path.cwd()))
	except Exception:
		rel = str(bundle_dir)
	print(f"已创建叶子包: {rel}")


def main():
	parser = argparse.ArgumentParser(description='Convert md files to Hugo leaf bundles')
	
	# 创建互斥的参数组
	group = parser.add_mutually_exclusive_group(required=True)
	group.add_argument('--md-dir', help='Directory containing .md files')
	group.add_argument('--md-file', help='Single .md file to process')
	
	parser.add_argument('--output-dir', default=None, help='Output directory for leaf bundles (default: same as md location)')
	parser.add_argument('--move-images', action='store_true', help='Copy referenced images into bundle images/ and update paths')
	args = parser.parse_args()

	md_files = []

	# 处理 --md-dir 模式
	if args.md_dir:
		md_dir = Path(args.md_dir)
		if not md_dir.exists() or not md_dir.is_dir():
			print(f"指定目录不存在或不是目录: {md_dir}")
			return 2

		md_files = sorted(md_dir.glob('*.md'))
		if not md_files:
			print("未找到任何 .md 文件")
			return 0
	
	# 处理 --md-file 模式
	elif args.md_file:
		md_file = Path(args.md_file)
		if not md_file.exists() or not md_file.is_file():
			print(f"指定文件不存在或不是文件: {md_file}")
			return 2
		if md_file.suffix != '.md':
			print(f"指定文件不是Markdown文件: {md_file}")
			return 2
		md_files = [md_file]

	if not md_files:
		return 0

	output_dir = Path(args.output_dir).resolve() if args.output_dir else None
	if output_dir and not output_dir.exists():
		output_dir.mkdir(parents=True, exist_ok=True)

	for md in md_files:
		process_md(md, output_dir=output_dir, move_images=args.move_images)

	return 0


if __name__ == '__main__':
	raise SystemExit(main())
