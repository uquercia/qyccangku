# -*- coding: utf-8 -*-
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPRO_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = REPRO_DIR / "output"
DESKTOP_PATH = Path(r"C:\Users\MT\Desktop")
OUTPUT_DOCX = DESKTOP_PATH / "实验报告(7)-班级-学号-姓名.docx"
OUTPUT_DOC = DESKTOP_PATH / "实验报告(7)-班级-学号-姓名.doc"

# (script, image, caption)
FIG_ITEMS = [
    ("fig01_attr_positive_rates.py", "01_属性正例比例.png", "图 1：CelebA 40个属性正例比例（0/1编码）"),
    ("fig02_attr_correlation_heatmap.py", "02_属性相关性热力图.png", "图 2：CelebA 40属性相关性热力图"),
    ("fig03_geometric_distributions.py", "03_几何特征分布.png", "图 3：几何特征分布（截断至99分位）"),
    ("fig04_geometric_boxplots.py", "04_几何特征箱线图.png", "图 4：几何特征箱线图（截断至1-99分位）"),
    ("fig05_gender_attribute_compare.py", "05_性别属性对比.png", "图 5：男性 vs 女性：部分属性正例比例对比"),
    ("fig06_positive_attr_count_distribution.py", "06_正面属性计数分布.png", "图 6：每张人脸的正面属性数量分布"),
    ("fig07_identity_frequency_distribution.py", "07_身份频率分布.png", "图 7：身份频率分布"),
    ("fig08_area_vs_eye_scatter.py", "08_面积vs眼距散点.png", "图 8：人脸面积 vs 双眼间距（按性别着色）"),
]


def set_font(run, font_name="宋体", size_pt=10.5, bold=False, color_rgb=(0, 0, 0)):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.font.color.rgb = RGBColor(*color_rgb)


def add_code_block(doc, code_text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.right_indent = Pt(12)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(code_text)
    set_font(run, "Courier New", 9, False, (60, 60, 60))


def add_image(doc, img_path: Path, caption: str):
    if not img_path.exists():
        doc.add_paragraph(f"[缺失图像] {img_path.name}")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(5.2))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap = p_cap.add_run(caption)
    set_font(run_cap, "楷体", 9, True, (100, 100, 100))


def main():
    doc = docx.Document()

    # 简要抬头
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_p.add_run("实验报告(7)：图像复现（一个代码对应一张图）")
    set_font(run, "微软雅黑", 15, True)

    for idx, (script_name, img_name, caption) in enumerate(FIG_ITEMS, start=1):
        # 小标题
        h = doc.add_paragraph()
        run_h = h.add_run(f"{idx}. {caption}")
        set_font(run_h, "微软雅黑", 12, True)

        # 代码
        script_path = REPRO_DIR / script_name
        try:
            code_text = script_path.read_text(encoding="utf-8")
        except Exception:
            code_text = f"[无法读取代码文件] {script_name}"
        add_code_block(doc, code_text)

        # 图片
        add_image(doc, OUTPUT_DIR / img_name, caption)

    # 保存
    doc.save(OUTPUT_DOCX)
    print(f"已生成 Word 文档: {OUTPUT_DOCX}")
    # 复制为 .doc 扩展名
    try:
        import shutil
        shutil.copy(OUTPUT_DOCX, OUTPUT_DOC)
        print(f"已复制为: {OUTPUT_DOC}")
    except Exception as e:
        print(f"复制为 .doc 失败: {e}")


if __name__ == "__main__":
    main()
