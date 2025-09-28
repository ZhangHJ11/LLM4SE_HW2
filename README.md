# LLM4SE_HW2 水印批量处理系统说明文档

## 一、系统简介

本系统是一个基于 Python 的批量图片水印处理工具，支持以下主要功能：
- 批量导入图片（支持拖拽、文件夹导入）
- 文本水印和图片水印（支持透明度、大小、位置等参数调整）
- 水印九宫格预设与手动拖拽定位
- 实时预览与批量导出
- 水印模板的保存、加载与管理

界面友好，适合 Windows 用户直接操作。

## 二、运行环境

- 操作系统：Windows 10/11
- Python 版本：3.8 及以上
- 主要依赖库：
  - PyQt5
  - Pillow
  - 其他依赖见 requirements.txt（如有）

## 三、运行方式

### 1. 源码运行

1. 安装 Python 及依赖：
   ```cmd
   pip install -r requirements.txt
   ```
2. 运行主程序：
   ```cmd
   python main.py
   ```

### 2. 打包为可执行文件（.exe）

已提供 main.spec 文件，推荐使用 PyInstaller 打包：

1. 安装 PyInstaller：
   ```cmd
   pip install pyinstaller
   ```
2. 打包命令：
   ```cmd
   pyinstaller main.spec
   ```
3. 打包后在 dist/main/ 目录下找到 LLM4SE_HW2_v1.0_release.exe，双击即可运行。

> 注意：
> - 打包时已自动包含 watermark_templates.json 配置文件。
> - 图片资源（photo 文件夹）和模板（tmpl 文件夹）如需批量处理或模板管理，请确保与 exe 文件同目录。

## 四、主要文件说明

- main.py                —— 主程序入口，包含界面与核心逻辑
- watermark.py           —— 水印处理相关代码
- watermark_templates.py —— 水印模板管理
- preview_widget.py      —— 预览与交互控件
- watermark_templates.json —— 水印模板数据
- photo/                 —— 存放待处理图片
- tmpl/                  —— 存放导出的图片
- main.spec              —— PyInstaller 打包配置

## 五、常见问题

1. **图片旋转异常**：
   - 程序已自动处理大部分 EXIF 方向问题，如遇特殊图片可手动调整。
2. **依赖缺失**：
   - 请确保已正确安装 requirements.txt 中所有依赖。
3. **打包后无法运行**：
   - 检查 dist/main/ 目录下资源文件是否齐全。

## 六、联系方式

如有问题或建议，请联系开发者。
