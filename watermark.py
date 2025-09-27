from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
import os

def get_default_font(font_size):
    # 优先尝试常见系统字体
    font_candidates = [
        'arial.ttf',  # Windows
        'simhei.ttf', # 中文黑体
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', # Linux
        '/Library/Fonts/Arial.ttf', # Mac
        '/System/Library/Fonts/Supplemental/Arial.ttf', # Mac
    ]
    for font_path in font_candidates:
        try:
            return ImageFont.truetype(font_path, font_size)
        except Exception:
            continue
    return ImageFont.load_default()

def get_preset_position(image_size, wm_size, preset):
    margin = 10
    img_w, img_h = image_size
    wm_w, wm_h = wm_size
    if preset == 'top_left':
        return (margin, margin)
    elif preset == 'top_right':
        return (img_w - wm_w - margin, margin)
    elif preset == 'bottom_left':
        return (margin, img_h - wm_h - margin)
    elif preset == 'bottom_right':
        return (img_w - wm_w - margin, img_h - wm_h - margin)
    elif preset == 'center':
        return ((img_w - wm_w) // 2, (img_h - wm_h) // 2)
    else:
        return (img_w - wm_w - margin, img_h - wm_h - margin)

def add_text_watermark(image, text, opacity=1.0, font_path=None, font_size=64, color=(255,255,255), position=None, position_preset=None):
    if not text:
        return image
    # 自动矫正EXIF方向
    image = ImageOps.exif_transpose(image)
    watermark = Image.new('RGBA', image.size, (0,0,0,0))
    draw = ImageDraw.Draw(watermark)
    if font_path and os.path.exists(font_path):
        font = ImageFont.truetype(font_path, font_size)
    else:
        font = get_default_font(font_size)
    # 多行文本处理
    lines = text.splitlines()
    line_heights = []
    line_widths = []
    for line in lines:
        try:
            bbox = draw.textbbox((0,0), line, font=font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except AttributeError:
            w, h = draw.textsize(line, font=font)
        line_widths.append(w)
        line_heights.append(h)
    total_height = sum(line_heights)
    max_width = max(line_widths) if line_widths else 0
    # 位置预设
    if position_preset:
        x, y = get_preset_position(image.size, (max_width, total_height), position_preset)
    # 默认右下角，整体偏移
    elif not position:
        x = image.size[0] - max_width - 10
        y = image.size[1] - total_height - 10
    else:
        x, y = position
    # 逐行绘制
    for idx, line in enumerate(lines):
        draw.text((x, y), line, font=font, fill=color + (int(255*opacity),))
        y += line_heights[idx]
    out = Image.alpha_composite(image.convert('RGBA'), watermark)
    return out

def add_image_watermark(image, wm_img, opacity=1.0, scale=None, position=None, position_preset=None):
    # 只对主图自动矫正EXIF方向
    image = ImageOps.exif_transpose(image)
    # 确保水印图片和主图不是同一个对象，并自动矫正EXIF方向
    wm_img = ImageOps.exif_transpose(wm_img.copy())
    if wm_img.mode != 'RGBA':
        wm_img = wm_img.convert('RGBA')
    # 默认缩放比例
    if scale is None:
        scale = 0.3
    w, h = wm_img.size
    new_size = (int(w*scale), int(h*scale))
    try:
        wm_img = wm_img.resize(new_size, Image.Resampling.LANCZOS)
    except AttributeError:
        wm_img = wm_img.resize(new_size, Image.ANTIALIAS)
    # 透明度
    if opacity < 1.0:
        alpha = wm_img.split()[3]
        alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
        wm_img.putalpha(alpha)
    # 位置
    if position_preset:
        position = get_preset_position(image.size, wm_img.size, position_preset)
    elif not position:
        position = (image.size[0] - wm_img.size[0] - 10, image.size[1] - wm_img.size[1] - 10)
    base = image.convert('RGBA')
    base.paste(wm_img, position, wm_img)
    return base
