import os
import shutil
from PIL import Image
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

def validate_price(price: float) -> bool:
    return price >= 0

def validate_stock(stock: int) -> bool:
    return stock >= 0

def validate_discount(discount: float) -> bool:

    return 0 <= discount <= 100

def format_price(price: float) -> str:

    return f"{price:.2f}"

def copy_image(src_path: str, dest_dir: str) -> str:

    if not src_path:
        return ''

    src_path = os.path.normpath(src_path)
    dest_dir = os.path.normpath(dest_dir)
    

    if src_path.startswith(dest_dir):
        return src_path
    
    if not os.path.exists(src_path):
        return ''
    
    os.makedirs(dest_dir, exist_ok=True)
    
    filename = os.path.basename(src_path)
    dest_path = os.path.join(dest_dir, filename)
    
  
    counter = 1
    name, ext = os.path.splitext(filename)
    while os.path.exists(dest_path):
        new_name = f"{name}_{counter}{ext}"
        dest_path = os.path.join(dest_dir, new_name)
        counter += 1
    
    shutil.copy2(src_path, dest_path)
    return dest_path

def load_image(path: str, width: int = 100, height: int = 100) -> QPixmap:
 
    if not path:
        pixmap = QPixmap(width, height)
        pixmap.fill(Qt.GlobalColor.lightGray)
        return pixmap
    

    if not os.path.exists(path):
        images_path = os.path.join('images', os.path.basename(path))
        if os.path.exists(images_path):
            path = images_path
        else:
            pixmap = QPixmap(width, height)
            pixmap.fill(Qt.GlobalColor.lightGray)
            return pixmap
    
    try:
        pixmap = QPixmap(path)
        if pixmap.isNull():
            pixmap = QPixmap(width, height)
            pixmap.fill(Qt.GlobalColor.lightGray)
            return pixmap
            
        if pixmap.width() > width or pixmap.height() > height:
            return pixmap.scaled(width, height, 
                               Qt.AspectRatioMode.KeepAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
        return pixmap
    except Exception as e:
        print(f"Ошибка загрузки изображения {path}: {e}")
        pixmap = QPixmap(width, height)
        pixmap.fill(Qt.GlobalColor.lightGray)
        return pixmap

def generate_article() -> str:
    import random
    import string
    prefix = 'P'
    number = ''.join(random.choices(string.digits, k=3))
    return f"{prefix}{number}"