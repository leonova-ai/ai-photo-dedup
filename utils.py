"""
工具函数模块
"""

import os
from pathlib import Path
from typing import List, Optional
import shutil


def get_directory_size(directory: str) -> int:
    """获取目录总大小（字节）"""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(directory):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            if not os.path.islink(filepath):
                total_size += os.path.getsize(filepath)
    return total_size


def format_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def move_to_trash(file_path: str, trash_dir: str = ".trash") -> bool:
    """
    安全移动文件到回收站目录
    
    Args:
        file_path: 要移动的文件路径
        trash_dir: 回收站目录
        
    Returns:
        是否成功移动
    """
    try:
        trash_path = Path(trash_dir)
        trash_path.mkdir(exist_ok=True)
        
        source = Path(file_path)
        dest = trash_path / source.name
        
        # 处理重名文件
        counter = 1
        while dest.exists():
            stem = source.stem
            suffix = source.suffix
            dest = trash_path / f"{stem}_{counter}{suffix}"
            counter += 1
            
        shutil.move(str(source), str(dest))
        return True
    except Exception as e:
        print(f"移动到回收站失败: {e}")
        return False


def backup_photos(photo_paths: List[str], backup_dir: str) -> bool:
    """
    备份照片到指定目录
    
    Args:
        photo_paths: 要备份的照片路径列表
        backup_dir: 备份目录
        
    Returns:
        是否全部备份成功
    """
    backup_path = Path(backup_dir)
    backup_path.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    for photo_path in photo_paths:
        try:
            source = Path(photo_path)
            dest = backup_path / source.name
            
            # 处理重名
            counter = 1
            while dest.exists():
                stem = source.stem
                suffix = source.suffix
                dest = backup_path / f"{stem}_{counter}{suffix}"
                counter += 1
                
            shutil.copy2(str(source), str(dest))
            success_count += 1
        except Exception as e:
            print(f"备份失败 {photo_path}: {e}")
            
    return success_count == len(photo_paths)


def is_safe_to_delete(file_path: str, protected_dirs: Optional[List[str]] = None) -> bool:
    """
    检查文件是否安全可删除
    
    Args:
        file_path: 文件路径
        protected_dirs: 受保护的目录列表
        
    Returns:
        是否安全可删除
    """
    if protected_dirs is None:
        protected_dirs = [
            "/System",
            "/usr",
            "/bin",
            "/sbin",
            "/lib",
            "/opt",
        ]
        
    path = Path(file_path).resolve()
    
    for protected in protected_dirs:
        if str(path).startswith(protected):
            return False
            
    return True


def get_photo_metadata(file_path: str) -> dict:
    """
    获取照片元数据
    
    Args:
        file_path: 照片路径
        
    Returns:
        元数据字典
    """
    from PIL import Image
    from PIL.ExifTags import TAGS
    
    metadata = {
        "path": file_path,
        "size": os.path.getsize(file_path),
        "modified_time": os.path.getmtime(file_path),
    }
    
    try:
        with Image.open(file_path) as img:
            metadata["format"] = img.format
            metadata["mode"] = img.mode
            metadata["width"] = img.width
            metadata["height"] = img.height
            
            # 提取 EXIF 信息
            if hasattr(img, '_getexif') and img._getexif():
                exif = img._getexif()
                for tag_id, value in exif.items():
                    tag = TAGS.get(tag_id, tag_id)
                    metadata[tag] = value
    except Exception as e:
        metadata["error"] = str(e)
        
    return metadata
