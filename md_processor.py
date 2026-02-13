#!/usr/bin/env python3
"""
MD文件图片处理工具

功能：
- 解析指定目录下的MD文件
- 识别MD中的图片引用
- 将图片移动到.assets/filename目录下
- 更新MD文件中的图片路径
"""

import re
import shutil
import html
from pathlib import Path
from typing import Pattern
import click


class MDImageProcessor:
    """处理 Markdown 文件中的图片引用并重写路径。"""
    
    # 正则表达式匹配MD格式的图片: ![alt](path)
    IMAGE_PATTERN_MD: Pattern[str] = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
    # 正则表达式匹配HTML格式的图片: <img src="..." alt="..." ...>
    IMAGE_PATTERN_HTML: Pattern[str] = re.compile(
        r'<img[^>]*src=["\']([^"\'>]+)["\'][^>]*alt=["\']([^"\'>]+)["\'][^>]*>'
    )
    
    # 支持的图片格式
    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'}
    
    def __init__(self, md_dir: str, target_dir_template: str | None = None):
        """
        初始化处理器
        
        Args:
            md_dir: markdown目录路径
            target_dir_template: 目标目录模板。支持以下占位符：
                {md_dir} - MD文件所在目录
                {md_name} - MD文件名（不含扩展名）
                {assets_dir} - assets目录路径
                默认为: {md_dir}/.assets/{md_name}
                示例: {assets_dir}/.{md_name} 将图片放在assets目录下
        """
        self.md_dir = Path(md_dir)
        self.assets_dir = self.md_dir / 'assets'
        
        # 设置默认目标目录模板
        # 默认：MD文件同级目录下的 .{filename}
        self.target_dir_template = target_dir_template or "{md_dir}/.assets/{md_name}"
        
        if not self.md_dir.exists():
            raise ValueError(f"目录不存在: {self.md_dir}")
        
        if not self.assets_dir.exists():
            self.assets_dir.mkdir(parents=True, exist_ok=True)
    
    def find_md_files(self) -> list[Path]:
        """查找所有MD文件"""
        return sorted(self.md_dir.glob('*.md'))
    
    def extract_images(self, md_path: Path) -> list[tuple[str, str, str]]:
        """
        提取MD文件中的所有图片引用（支持MD和HTML格式）
        
        Returns:
            列表: (alt_text, image_path, raw_match)
        """
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # MD格式 ![alt](path)
        md_matches = [
            (alt, path, f'![{alt}]({path})')
            for alt, path in self.IMAGE_PATTERN_MD.findall(content)
        ]
        # HTML格式 <img src="..." alt="..." ...>
        html_matches = [
            (alt, src, m.group(0))
            for m in self.IMAGE_PATTERN_HTML.finditer(content)
            for src, alt in [(m.group(1), m.group(2))]
        ]
        return md_matches + html_matches
    
    def resolve_image_path(self, image_path: str, md_path: Path) -> Path | None:
        """
        解析图片的绝对路径
        
        Args:
            image_path: MD中的图片相对路径
            md_path: MD文件路径
            
        Returns:
            解析后的绝对路径，若文件不存在返回None
        """
        image_path = image_path.strip()
        candidate = Path(image_path)
        
        # 如果是相对路径，基于MD文件所在目录
        if not candidate.is_absolute():
            resolved = (md_path.parent / candidate).resolve()
        else:
            resolved = candidate.resolve()
        
        return resolved if resolved.exists() else None
    
    def get_filename_without_ext(self, md_path: Path) -> str:
        """获取MD文件名（不含扩展名）"""
        return md_path.stem
    
    def resolve_target_dir(self, md_path: Path) -> Path:
        """
        根据模板解析目标目录路径
        
        Args:
            md_path: MD文件路径
            
        Returns:
            解析后的目标目录路径
        """
        md_name = self.get_filename_without_ext(md_path)
        md_dir = md_path.parent
        
        # 替换模板中的占位符
        target_path = self.target_dir_template.format(
            md_dir=md_dir,
            md_name=md_name,
            assets_dir=self.assets_dir
        )
        
        return Path(target_path)
    
    def create_target_dir(self, md_path: Path) -> Path:
        """创建目标目录"""
        target_dir = self.resolve_target_dir(md_path)
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir

    def _build_target_filename(self, source_path: Path, alt_text: str | None) -> str:
        """根据 alt 文本生成目标文件名，空白名称回退到原始文件名。"""
        ext = source_path.suffix
        if alt_text:
            safe_name = re.sub(r'[^\w\-_.]', '_', alt_text).strip('._')
            if safe_name:
                return f"{safe_name}{ext}"
        return source_path.name
    
    def move_image(self, source_path: Path, target_dir: Path, alt_text: str | None = None) -> Path:
        """
        移动图片到目标目录，并重命名为alt_text（如果提供）
        
        Args:
            source_path: 原图片路径
            target_dir: 目标目录
            alt_text: 图片名字（用于重命名）
        Returns:
            目标文件路径
        """
        target_filename = self._build_target_filename(source_path, alt_text)
        target_path = target_dir / target_filename
        
        if source_path != target_path:
            shutil.copy2(source_path, target_path)
            print(f"  ✓ 复制图片: {source_path.name} -> {target_path.relative_to(self.md_dir)}")
        
        return target_path
    
    def update_md_content(self, md_path: Path, replacements: dict[str, str]) -> str:
        """
        更新MD文件中的图片路径
        
        Args:
            md_path: MD文件路径
            replacements: 路径替换映射 {old_path: new_path}
            
        Returns:
            更新后的内容
        """
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 按长度逆序排列以避免重复替换短路径
        for old_path in sorted(replacements.keys(), key=len, reverse=True):
            new_path = replacements[old_path]
            content = content.replace(old_path, new_path)
        
        return content
    
    def process_file(self, md_path: Path, delete_original: bool = False) -> dict[str, object]:
        """
        处理单个MD文件
        
        Args:
            md_path: MD文件路径
            delete_original: 是否删除原图片文件
            
        Returns:
            处理结果统计
        """
        result = {
            'file': md_path.name,
            'total': 0,
            'moved': 0,
            'failed': 0,
            'skipped': 0,
            'errors': []
        }
        
        print(f"\n处理文件: {md_path.name}")
        
        # 提取图片
        images = self.extract_images(md_path)
        result['total'] = len(images)
        
        if not images:
            print("  没有找到图片引用")
            return result
        
        # 创建目标目录
        target_dir = self.create_target_dir(md_path)
        
        replacements: dict[str, str] = {}
        copied_sources: set[Path] = set()
        
        # 处理每个图片
        for alt_text, image_path, raw_match in images:
            resolved_path = self.resolve_image_path(image_path, md_path)
            
            if not resolved_path:
                result['failed'] += 1
                error_msg = f"找不到图片: {image_path}"
                result['errors'].append(error_msg)
                print(f"  ✗ {error_msg}")
                continue
            
            # 检查是否是支持的格式
            if resolved_path.suffix.lower() not in self.SUPPORTED_FORMATS:
                result['failed'] += 1
                error_msg = f"不支持的格式: {resolved_path.name}"
                result['errors'].append(error_msg)
                print(f"  ✗ {error_msg}")
                continue
            
            try:
                # 构造期望的目标文件名（基于 alt 文本）
                expected_filename = self._build_target_filename(resolved_path, alt_text)
                expected_target = target_dir / expected_filename

                # 如果文件已存在且路径与期望目标一致，则跳过处理
                if expected_target.exists() and resolved_path.resolve() == expected_target.resolve():
                    result['skipped'] += 1
                    print(f"  - 跳过: {resolved_path.name} 已在目标位置且名称正确")
                    # 仍然可能需要更新MD中的引用（比如相对路径不同）
                    new_relative_path = expected_target.relative_to(md_path.parent)
                    new_relative_path = str(new_relative_path).replace('\\', '/')

                    if raw_match.startswith('!['):
                        if image_path != new_relative_path:
                            replacements[image_path] = new_relative_path
                    else:
                        new_tag = re.sub(r'src=["\'][^"\'>]+["\']', f'src=\"{html.escape(new_relative_path)}\"', raw_match)
                        if raw_match != new_tag:
                            replacements[raw_match] = new_tag
                    continue

                # 移动图片并重命名为alt_text
                target_path = self.move_image(resolved_path, target_dir, alt_text=alt_text)
                result['moved'] += 1
                if resolved_path.resolve() != target_path.resolve():
                    copied_sources.add(resolved_path.resolve())

                # 计算新的相对路径
                new_relative_path = target_path.relative_to(md_path.parent)
                new_relative_path = str(new_relative_path).replace('\\', '/')

                # 替换原始图片路径或HTML标签
                if raw_match.startswith('!['):
                    # MD格式，替换路径部分
                    old = image_path
                    replacements[old] = new_relative_path
                else:
                    # HTML格式，替换整个<img ...>标签
                    new_tag = re.sub(r'src=["\'][^"\'>]+["\']', f'src=\"{html.escape(new_relative_path)}\"', raw_match)
                    replacements[raw_match] = new_tag

            except Exception as e:
                result['failed'] += 1
                error_msg = f"处理失败 {resolved_path.name}: {str(e)}"
                result['errors'].append(error_msg)
                print(f"  ✗ {error_msg}")
        
        # 更新MD文件
        if replacements:
            new_content = self.update_md_content(md_path, replacements)
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"  ✓ 更新MD文件路径引用 ({len(replacements)} 处)")
        
        # 可选：删除原图片
        if delete_original:
            for source_path in sorted(copied_sources):
                if source_path.exists():
                    try:
                        source_path.unlink()
                        print(f"  ✓ 删除原图片: {source_path.name}")
                    except Exception as e:
                        print(f"  ✗ 删除失败 {source_path.name}: {str(e)}")
        
        return result
    
    def process_all(self, delete_original: bool = False) -> list[dict[str, object]]:
        """
        处理所有MD文件
        
        Args:
            delete_original: 是否删除原图片文件
            
        Returns:
            所有文件的处理结果列表
        """
        md_files = self.find_md_files()
        
        if not md_files:
            print("未找到任何MD文件")
            return []
        
        print(f"找到 {len(md_files)} 个MD文件\n")
        
        results = []
        for md_path in md_files:
            result = self.process_file(md_path, delete_original)
            results.append(result)
        
        return results
    
    def print_summary(self, results: list[dict[str, object]]):
        """打印处理摘要"""
        if not results:
            return
        
        print("\n" + "="*50)
        print("处理摘要")
        print("="*50)
        
        total_all = sum(r['total'] for r in results)
        moved_all = sum(r['moved'] for r in results)
        failed_all = sum(r['failed'] for r in results)
        skipped_all = sum(r['skipped'] for r in results)
        
        for result in results:
            status = "✓" if result['failed'] == 0 else "✗"
            print(
                f"{status} {result['file']}: 总数={result['total']}, "
                f"成功={result['moved']}, 跳过={result['skipped']}, 失败={result['failed']}"
            )
            if result['errors']:
                for error in result['errors']:
                    print(f"    - {error}")
        
        print("-"*50)
        print(
            f"总计: {len(results)} 个文件, {total_all} 个图片, "
            f"{moved_all} 个成功, {skipped_all} 个跳过, {failed_all} 个失败"
        )
        print("="*50)


@click.command(
    help="""处理MD文件中的图片。

目标目录模板示例：
  {md_dir}/.{md_name}              MD文件同级目录下的.{filename}
  {assets_dir}/.{md_name}          将所有图片放在assets目录下
  {md_dir}/images/{md_name}        将图片放在MD同级的images/{filename}目录
"""
)
@click.option(
    '--md-dir',
    required=True,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help='md目录路径'
)
@click.option(
    '--target-dir',
    default=None,
    help='目标目录模板，支持占位符: {md_dir}, {md_name}, {assets_dir} (默认: .assets/{md_name})'
)
@click.option(
    '--delete',
    'delete_original',
    is_flag=True,
    help='删除原图片文件'
)
@click.pass_context
def main(ctx: click.Context, md_dir: Path, target_dir: str | None, delete_original: bool):
    """主函数"""
    try:
        processor = MDImageProcessor(str(md_dir), target_dir_template=target_dir)
        results = processor.process_all(delete_original=delete_original)
        processor.print_summary(results)
        
        # 返回退出码
        has_errors = any(r['failed'] > 0 for r in results)
        ctx.exit(1 if has_errors else 0)
        
    except Exception as e:
        raise click.ClickException(str(e)) from e


if __name__ == '__main__':
    main()
