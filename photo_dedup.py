#!/usr/bin/env python3
"""
AI 智能清理重复照片
使用感知哈希算法检测和清理重复/相似图片
"""

import os
import sys
import argparse
import hashlib
from pathlib import Path
from collections import defaultdict
from typing import List, Tuple, Dict, Set
import json

from PIL import Image
import imagehash
from tqdm import tqdm


class PhotoDeduplicator:
    """照片去重器"""
    
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.heic', '.bmp', '.tiff'}
    
    def __init__(self, threshold: int = 10, hash_size: int = 16):
        """
        初始化
        
        Args:
            threshold: 汉明距离阈值，小于此值视为相似
            hash_size: 哈希大小，越大越精确但计算更慢
        """
        self.threshold = threshold
        self.hash_size = hash_size
        self.photo_hashes: Dict[str, str] = {}
        self.duplicates: Dict[str, List[str]] = defaultdict(list)
        
    def scan_directory(self, directory: str) -> List[str]:
        """扫描目录中的所有图片文件"""
        photo_paths = []
        directory = Path(directory).expanduser().resolve()
        
        print(f"🔍 扫描目录: {directory}")
        
        for ext in self.SUPPORTED_FORMATS:
            for photo_path in directory.rglob(f'*{ext}'):
                photo_paths.append(str(photo_path))
            for photo_path in directory.rglob(f'*{ext.upper()}'):
                photo_paths.append(str(photo_path))
                
        print(f"📸 找到 {len(photo_paths)} 张图片")
        return photo_paths
    
    def compute_hash(self, image_path: str) -> str:
        """计算图片的感知哈希"""
        try:
            with Image.open(image_path) as img:
                # 转换为 RGB (处理各种模式)
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                # 计算感知哈希
                phash = imagehash.phash(img, hash_size=self.hash_size)
                return str(phash)
        except Exception as e:
            print(f"⚠️  处理图片失败 {image_path}: {e}")
            return None
    
    def hamming_distance(self, hash1: str, hash2: str) -> int:
        """计算两个哈希值的汉明距离"""
        # 将十六进制字符串转换为二进制
        bin1 = bin(int(hash1, 16))[2:].zfill(self.hash_size ** 2)
        bin2 = bin(int(hash2, 16))[2:].zfill(self.hash_size ** 2)
        return sum(c1 != c2 for c1, c2 in zip(bin1, bin2))
    
    def find_duplicates(self, photo_paths: List[str]) -> Dict[str, List[str]]:
        """查找重复/相似图片"""
        print(f"\n🧠 正在计算图片特征 (哈希大小: {self.hash_size}x{hash_size})...")
        
        # 计算所有图片的哈希
        for photo_path in tqdm(photo_paths, desc="计算哈希"):
            photo_hash = self.compute_hash(photo_path)
            if photo_hash:
                self.photo_hashes[photo_path] = photo_hash
        
        print(f"\n🔎 正在查找相似图片 (阈值: {self.threshold})...")
        
        # 查找相似图片
        processed = set()
        photo_list = list(self.photo_hashes.items())
        
        for i, (path1, hash1) in enumerate(tqdm(photo_list, desc="查找重复")):
            if path1 in processed:
                continue
                
            group = [path1]
            processed.add(path1)
            
            for path2, hash2 in photo_list[i+1:]:
                if path2 in processed:
                    continue
                    
                distance = self.hamming_distance(hash1, hash2)
                if distance <= self.threshold:
                    group.append(path2)
                    processed.add(path2)
            
            if len(group) > 1:
                self.duplicates[path1] = group
                
        return self.duplicates
    
    def get_file_size(self, path: str) -> int:
        """获取文件大小"""
        return os.path.getsize(path)
    
    def get_image_dimensions(self, path: str) -> Tuple[int, int]:
        """获取图片尺寸"""
        try:
            with Image.open(path) as img:
                return img.size
        except:
            return (0, 0)
    
    def select_best_quality(self, group: List[str]) -> str:
        """从一组相似图片中选择质量最好的"""
        best_path = None
        best_score = -1
        
        for path in group:
            try:
                size = self.get_file_size(path)
                width, height = self.get_image_dimensions(path)
                # 评分: 文件大小 * 像素数
                score = size * width * height
                if score > best_score:
                    best_score = score
                    best_path = path
            except:
                continue
                
        return best_path or group[0]
    
    def generate_report(self, output_path: str = "dedup_report.json"):
        """生成去重报告"""
        report = {
            "total_scanned": len(self.photo_hashes),
            "duplicate_groups": len(self.duplicates),
            "total_duplicates": sum(len(group) - 1 for group in self.duplicates.values()),
            "groups": []
        }
        
        for original, group in self.duplicates.items():
            best = self.select_best_quality(group)
            group_info = {
                "best_quality": best,
                "photos": []
            }
            for path in group:
                try:
                    size = self.get_file_size(path)
                    width, height = self.get_image_dimensions(path)
                    group_info["photos"].append({
                        "path": path,
                        "size": size,
                        "dimensions": f"{width}x{height}",
                        "is_best": path == best
                    })
                except:
                    group_info["photos"].append({
                        "path": path,
                        "size": 0,
                        "dimensions": "unknown",
                        "is_best": path == best
                    })
            report["groups"].append(group_info)
            
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        print(f"\n📄 报告已保存: {output_path}")
        return report
    
    def preview_duplicates(self):
        """预览重复图片"""
        if not self.duplicates:
            print("\n✅ 未发现重复图片！")
            return
            
        print(f"\n📋 发现 {len(self.duplicates)} 组重复图片:")
        print("=" * 80)
        
        for i, (original, group) in enumerate(self.duplicates.items(), 1):
            best = self.select_best_quality(group)
            print(f"\n🔸 第 {i} 组 ({len(group)} 张相似图片):")
            for path in group:
                size_mb = self.get_file_size(path) / (1024 * 1024)
                width, height = self.get_image_dimensions(path)
                marker = "✅ 保留" if path == best else "❌ 可删除"
                print(f"   {marker} {path}")
                print(f"      大小: {size_mb:.2f} MB, 尺寸: {width}x{height}")
                
        total_duplicates = sum(len(group) - 1 for group in self.duplicates.values())
        print(f"\n📊 总计: {total_duplicates} 张重复图片可清理")
        
    def clean_duplicates(self, dry_run: bool = True):
        """清理重复图片"""
        if not self.duplicates:
            print("\n✅ 没有重复图片需要清理")
            return
            
        deleted_count = 0
        saved_space = 0
        
        for original, group in self.duplicates.items():
            best = self.select_best_quality(group)
            
            for path in group:
                if path != best:
                    if dry_run:
                        print(f"[模拟删除] {path}")
                    else:
                        try:
                            size = self.get_file_size(path)
                            os.remove(path)
                            print(f"🗑️  已删除: {path}")
                            deleted_count += 1
                            saved_space += size
                        except Exception as e:
                            print(f"❌ 删除失败 {path}: {e}")
                            
        print(f"\n{'='*80}")
        if dry_run:
            print(f"📊 [模拟模式] 可删除 {deleted_count} 张图片")
            print(f"💾 可释放空间: {saved_space/(1024*1024):.2f} MB")
        else:
            print(f"✅ 已删除 {deleted_count} 张图片")
            print(f"💾 已释放空间: {saved_space/(1024*1024):.2f} MB")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="AI 智能清理重复照片",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python photo_dedup.py ~/Pictures              # 扫描并预览重复
  python photo_dedup.py ~/Pictures --clean      # 清理重复（需确认）
  python photo_dedup.py ~/Pictures --auto-clean # 自动清理重复
  python photo_dedup.py ~/Pictures --threshold 5 --hash-size 8
        """
    )
    
    parser.add_argument("directory", help="要扫描的图片目录")
    parser.add_argument("-t", "--threshold", type=int, default=10,
                       help="相似度阈值（汉明距离），默认10，越小越严格")
    parser.add_argument("-s", "--hash-size", type=int, default=16,
                       help="哈希大小，默认16，越大越精确但更慢")
    parser.add_argument("--clean", action="store_true",
                       help="交互式清理重复图片")
    parser.add_argument("--auto-clean", action="store_true",
                       help="自动清理重复图片（保留最佳质量）")
    parser.add_argument("-o", "--output", default="dedup_report.json",
                       help="报告输出路径")
    parser.add_argument("--dry-run", action="store_true", default=True,
                       help="模拟运行，不实际删除文件（默认开启）")
    
    args = parser.parse_args()
    
    # 检查目录是否存在
    if not os.path.isdir(args.directory):
        print(f"❌ 目录不存在: {args.directory}")
        sys.exit(1)
        
    # 初始化去重器
    deduplicator = PhotoDeduplicator(
        threshold=args.threshold,
        hash_size=args.hash_size
    )
    
    # 扫描目录
    photo_paths = deduplicator.scan_directory(args.directory)
    
    if not photo_paths:
        print("❌ 未找到任何图片文件")
        sys.exit(0)
        
    # 查找重复
    duplicates = deduplicator.find_duplicates(photo_paths)
    
    # 预览重复
    deduplicator.preview_duplicates()
    
    # 生成报告
    deduplicator.generate_report(args.output)
    
    # 清理重复
    if args.auto_clean:
        print("\n⚠️  即将自动清理重复图片（保留最佳质量版本）...")
        confirm = input("确认执行? [y/N]: ").strip().lower()
        if confirm == 'y':
            deduplicator.clean_duplicates(dry_run=False)
    elif args.clean:
        deduplicator.clean_duplicates(dry_run=True)
        print("\n💡 使用 --auto-clean 参数可自动清理重复")
        
    print("\n✨ 完成！")


if __name__ == "__main__":
    main()
