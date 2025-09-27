import os
import json

TEMPLATE_FILE = 'watermark_templates.json'

# 获取模板文件完整路径（与main.py同目录）
def get_template_path():
    return os.path.join(os.path.dirname(__file__), TEMPLATE_FILE)

def load_templates():
    path = get_template_path()
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except Exception:
            return {}

def save_templates(templates):
    path = get_template_path()
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(templates, f, ensure_ascii=False, indent=2)

def add_template(name, data):
    templates = load_templates()
    templates[name] = data
    save_templates(templates)

def delete_template(name):
    templates = load_templates()
    if name in templates:
        del templates[name]
        save_templates(templates)

def get_template(name):
    return load_templates().get(name)

def list_templates():
    return list(load_templates().keys())

