# -*- coding: utf-8 -*-
from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor


ROOT = Path(__file__).resolve().parent
WORK = ROOT / "outputs" / "manual-20260529-pattern-report" / "presentations" / "breast-cancer-pattern-recognition"
TPL = WORK / "template_png"
OUT = ROOT / "outputs" / "\u6a21\u5f0f\u8bc6\u522b_\u4e73\u817a\u764c\u8bca\u65ad_\u7b2c\u5341\u56db\u5c0f\u7ec4.pptx"
SOURCE_TEMPLATE = Path("d:/program_wu/\u676d\u7535\u7814\u7a76\u751f/\u6bcf\u5468\u5de5\u4f5c\u6c47\u62a5/\u7814\u4e00\u4e0b/\u6c47\u62a5\u6a21\u677f.pptx")

W, H = Inches(13.333333), Inches(7.5)
BLUE = RGBColor(35, 68, 150)
MID_BLUE = RGBColor(57, 102, 235)
LIGHT_BLUE = RGBColor(232, 239, 255)
TEXT = RGBColor(35, 35, 35)
GRAY = RGBColor(105, 105, 105)
WHITE = RGBColor(255, 255, 255)
GREEN = RGBColor(48, 155, 94)
RED = RGBColor(214, 64, 64)
ORANGE = RGBColor(238, 139, 45)


def set_run(run, size=18, bold=False, color=TEXT):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_text(slide, text, x, y, w, h, size=18, bold=False, color=TEXT,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.05):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for idx, line in enumerate(text.split("\n")):
        if idx:
            p = tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        set_run(run, size=size, bold=bold, color=color)
    return box


def add_bg(slide, n):
    slide.shapes.add_picture(str(TPL / f"template_slide_{n:02d}.png"), 0, 0, width=W, height=H)


def ensure_template_png():
    needed = [TPL / f"template_slide_{i:02d}.png" for i in (1, 2, 8, 9, 10, 22)]
    if all(p.exists() for p in needed):
        return
    if not SOURCE_TEMPLATE.exists():
        raise FileNotFoundError(
            "Template previews are missing. Put the source template at "
            f"{SOURCE_TEMPLATE} or export template_slide_*.png into {TPL}."
        )
    import win32com.client

    TPL.mkdir(parents=True, exist_ok=True)
    app = win32com.client.Dispatch("PowerPoint.Application")
    app.Visible = True
    pres = app.Presentations.Open(str(SOURCE_TEMPLATE), WithWindow=False)
    try:
        for i, slide in enumerate(pres.Slides, 1):
            slide.Export(str(TPL / f"template_slide_{i:02d}.png"), "PNG", 1280, 720)
    finally:
        pres.Close()
        app.Quit()


def cover(slide, x, y, w, h, color=WHITE):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def pill(slide, text, x, y, w, h, color=MID_BLUE, size=18):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    tf = shp.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    set_run(r, size=size, bold=True, color=WHITE)
    return shp


def metric_card(slide, value, label, x, y, w, h, color=BLUE):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = RGBColor(247, 249, 255)
    shp.line.color.rgb = RGBColor(210, 220, 245)
    shp.line.width = Pt(1)
    add_text(slide, value, x + 0.05, y + 0.16, w - 0.1, 0.36, size=24, bold=True, color=color, align=PP_ALIGN.CENTER)
    add_text(slide, label, x + 0.08, y + 0.56, w - 0.16, h - 0.62, size=12.5, color=GRAY, align=PP_ALIGN.CENTER)


def bullet_list(slide, items, x, y, w, h, size=17, color=TEXT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.04)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ""
        p.level = 0
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = "\u2022 " + item
        set_run(r, size=size, color=color)
    return box


def small_bar(slide, label, value, x, y, w, color):
    add_text(slide, label, x, y, 1.7, 0.24, size=11.5, color=TEXT)
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 1.75), Inches(y + 0.04), Inches(w), Inches(0.12))
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(225, 225, 225)
    bg.line.fill.background()
    fg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 1.75), Inches(y + 0.04), Inches(w * value), Inches(0.12))
    fg.fill.solid()
    fg.fill.fore_color.rgb = color
    fg.line.fill.background()
    add_text(slide, f"{value:.3f}", x + 1.8 + w, y - 0.02, 0.55, 0.24, size=10.5, color=GRAY)


def add_footer(slide, page):
    add_text(slide, f"{page:02d}", 12.25, 6.88, 0.45, 0.24, size=10.5, color=BLUE, align=PP_ALIGN.RIGHT)


def add_method_box(slide, tag, title, desc, x, y, w, h, color):
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.48), Inches(0.48))
    circ.fill.solid()
    circ.fill.fore_color.rgb = color
    circ.line.fill.background()
    add_text(slide, tag, x, y + 0.07, 0.48, 0.22, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, title, x + 0.62, y - 0.02, w - 0.65, 0.32, size=17, bold=True, color=TEXT)
    add_text(slide, desc, x + 0.62, y + 0.36, w - 0.65, h - 0.36, size=12.5, color=GRAY, line_spacing=1.0)


def main():
    ensure_template_png()
    metrics = pd.read_csv(ROOT / "outputs" / "all_methods_metrics_summary.csv")
    best_acc = metrics.loc[metrics["Accuracy"].idxmax()]
    best_auc = metrics.loc[metrics["AUC"].idxmax()]
    best_mrec = metrics.loc[metrics["Malignant Recall"].idxmax()]

    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 1 Cover
    s = prs.slides.add_slide(blank)
    add_bg(s, 22)
    cover(s, 0.45, 3.65, 5.75, 3.05)
    add_text(s, "\u4e73\u817a\u764c\u8bca\u65ad\u7684\n\u6a21\u5f0f\u8bc6\u522b\u65b9\u6cd5\u5bf9\u6bd4", 0.75, 3.82, 5.0, 0.95, size=27, bold=True)
    add_text(s, "Five Methods Based on SVM", 0.78, 4.9, 4.8, 0.32, size=17, color=GRAY)
    add_text(s, "\u7b2c\u5341\u56db\u5c0f\u7ec4\n\u6210\u5458\uff1a\u5434\u4e9a\u8c6a\u3001\u5f90\u6821\u3001\u4e01\u5173\u8317\u3001\u5f20\u6cfd\u9526\u3001\u6234\u627f\u4e7e", 0.8, 5.48, 5.0, 0.62, size=14.5, color=BLUE)

    # 2 Contents
    s = prs.slides.add_slide(blank)
    add_bg(s, 2)
    cover(s, 1.45, 2.06, 2.7, 0.78, RGBColor(116, 122, 128))
    cover(s, 4.15, 1.22, 8.15, 4.75)
    add_text(s, "CONTENTS", 1.72, 2.32, 2.4, 0.38, size=21, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    contents = [("\u4efb\u52a1\u4e0e\u6570\u636e", "\u4e73\u817a\u764c\u4e8c\u5206\u7c7b\u8bca\u65ad"),
                ("\u9884\u5904\u7406\u8bbe\u8ba1", "\u5212\u5206\u3001\u586b\u8865\u3001\u52a0\u566a\u58f0"),
                ("\u4e94\u79cd\u65b9\u6cd5\u539f\u7406", "PCA / KMeans / GA / PSO / ACO + SVM"),
                ("\u7ed3\u679c\u5bf9\u6bd4\u4e0e\u7ed3\u8bba", "\u6307\u6807\u3001\u5dee\u5f02\u3001\u533b\u5b66\u542b\u4e49")]
    for i, (a, b) in enumerate(contents, 1):
        y = 1.58 + (i - 1) * 1.0
        add_text(s, f"{i:02d}.", 4.55, y, 0.65, 0.32, size=20, bold=True, color=BLUE)
        add_text(s, a, 5.25, y - 0.02, 3.2, 0.32, size=20, bold=True)
        add_text(s, b, 5.25, y + 0.36, 5.7, 0.28, size=12.8, color=GRAY)
        cover(s, 5.25, y + 0.78, 5.9, 0.01, RGBColor(210, 210, 210))
    add_footer(s, 2)

    # 3 Task and data
    s = prs.slides.add_slide(blank)
    add_bg(s, 8)
    cover(s, 0.6, 0.35, 11.0, 0.7)
    cover(s, 0.45, 1.6, 12.1, 4.9)
    add_text(s, "\u4efb\u52a1\uff1a\u57fa\u4e8e\u6570\u503c\u7279\u5f81\u8fdb\u884c\u4e73\u817a\u764c\u4e8c\u5206\u7c7b", 2.45, 0.42, 8.3, 0.48, size=25, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    metric_card(s, "569", "\u6837\u672c\u6570", 0.85, 1.75, 1.65, 1.18)
    metric_card(s, "30", "\u539f\u59cb\u7279\u5f81\n\u7ec6\u80de\u6838\u5f62\u6001\u6570\u503c", 2.8, 1.75, 1.9, 1.18)
    metric_card(s, "2", "\u7c7b\u522b\nmalignant / benign", 5.0, 1.75, 1.9, 1.18)
    metric_card(s, "60", "\u52a0\u566a\u540e\u7279\u5f81\n30\u539f\u59cb+30\u566a\u58f0", 7.2, 1.75, 2.05, 1.18)
    metric_card(s, "80/20", "\u5206\u5c42\u8bad\u7ec3/\u6d4b\u8bd5\u5212\u5206", 9.6, 1.75, 1.85, 1.18)
    pill(s, "\u4efb\u52a1\u5b9a\u4e49", 0.85, 3.38, 2.2, 0.46, BLUE, 16)
    bullet_list(s, ["\u8f93\u5165\uff1a\u4e73\u817a\u7ec6\u80de\u6838\u7684\u534a\u5f84\u3001\u7eb9\u7406\u3001\u9762\u79ef\u7b4930\u4e2a\u5b9e\u6570\u7279\u5f81",
                    "\u8f93\u51fa\uff1a\u5224\u65ad\u6837\u672c\u5c5e\u4e8e\u6076\u6027\uff08malignant\uff09\u6216\u826f\u6027\uff08benign\uff09",
                    "\u91cd\u70b9\uff1a\u6bd4\u8f83\u4e0d\u540c\u7279\u5f81\u5904\u7406/\u4f18\u5316\u7b56\u7565\u5bf9 SVM \u5206\u7c7b\u7684\u5f71\u54cd"], 0.98, 4.02, 10.3, 1.15, size=16.2)
    add_footer(s, 3)

    # 4 Preprocessing
    s = prs.slides.add_slide(blank)
    add_bg(s, 10)
    cover(s, 0.55, 0.35, 11.6, 0.72)
    cover(s, 0.5, 1.55, 12.0, 4.85)
    add_text(s, "\u6570\u636e\u9884\u5904\u7406\uff1a\u5148\u5206\u5272\uff0c\u518d\u52a0\u566a\uff0c\u907f\u514d\u6d4b\u8bd5\u96c6\u6cc4\u6f0f", 1.9, 0.42, 9.4, 0.46, size=25, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    steps = [("\u539f\u59cb\u6570\u636e", "569\u00d730"),
             ("\u5206\u5c42\u5212\u5206", "train 80% / test 20%"),
             ("\u4e2d\u4f4d\u6570\u586b\u8865", "\u53ea\u7528\u8bad\u7ec3\u96c6\u62df\u5408"),
             ("\u6d4b\u91cf\u566a\u58f0", "\u03c3 = 0.35\u00d7std"),
             ("\u968f\u673a\u566a\u58f0", "+30\u4e2a\u65e0\u5173\u7279\u5f81"),
             ("SVM\u8bad\u7ec3", "\u6807\u51c6\u5316+RBF-SVM")]
    x0 = 0.78
    for i, (a, b) in enumerate(steps):
        x = x0 + i * 2.0
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.2), Inches(0.62), Inches(0.62))
        circ.fill.solid()
        circ.fill.fore_color.rgb = BLUE if i % 2 == 0 else MID_BLUE
        circ.line.fill.background()
        add_text(s, str(i + 1), x, 2.31, 0.62, 0.2, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            s.shapes.add_connector(1, Inches(x + 0.74), Inches(2.51), Inches(x + 1.62), Inches(2.51)).line.color.rgb = RGBColor(185, 185, 185)
        add_text(s, a, x - 0.35, 3.02, 1.4, 0.33, size=14, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, b, x - 0.48, 3.38, 1.65, 0.48, size=10.8, color=GRAY, align=PP_ALIGN.CENTER)
    pill(s, "\u4e3a\u4ec0\u4e48\u52a0\u566a\uff1f", 0.92, 4.45, 2.55, 0.45, BLUE, 15.5)
    bullet_list(s, ["\u539f\u59cb\u6570\u636e\u96c6\u8f83\u5e72\u51c0\uff0c\u4e94\u79cd\u65b9\u6cd5\u51c6\u786e\u7387\u8fc7\u4e8e\u63a5\u8fd1",
                    "\u52a0\u5165\u6d4b\u91cf\u566a\u58f0\u548c\u65e0\u5173\u7279\u5f81\uff0c\u6a21\u62df\u5b9e\u9645\u8bca\u65ad\u4e2d\u7684\u5e72\u6270",
                    "\u53ef\u89c2\u5bdf\u964d\u7ef4\u3001\u805a\u7c7b\u4fe1\u606f\u3001\u667a\u80fd\u4f18\u5316\u5bf9\u6a21\u578b\u7a33\u5065\u6027\u7684\u5f71\u54cd"], 1.05, 5.05, 10.6, 0.95, size=14.8)
    add_footer(s, 4)

    # 5 Overall framework
    s = prs.slides.add_slide(blank)
    add_bg(s, 10)
    cover(s, 0.55, 0.35, 11.6, 0.72)
    cover(s, 0.5, 1.48, 12.0, 4.95)
    add_text(s, "\u603b\u4f53\u6846\u67b6\uff1a\u4e94\u79cd\u65b9\u6cd5\u90fd\u56f4\u7ed5 SVM \u6784\u5efa\u8bca\u65ad\u5668", 2.0, 0.42, 9.0, 0.46, size=25, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    pill(s, "\u6570\u636e\u9884\u5904\u7406", 0.85, 2.05, 2.0, 0.58, BLUE, 16)
    pill(s, "\u7279\u5f81\u5904\u7406 / \u4f18\u5316", 3.45, 2.05, 2.55, 0.58, MID_BLUE, 16)
    pill(s, "RBF-SVM \u5206\u7c7b", 6.65, 2.05, 2.15, 0.58, BLUE, 16)
    pill(s, "\u8bc4\u4ef7\u6307\u6807", 9.45, 2.05, 1.85, 0.58, MID_BLUE, 16)
    for x in [2.9, 6.1, 8.9]:
        s.shapes.add_connector(1, Inches(x), Inches(2.34), Inches(x + 0.42), Inches(2.34)).line.color.rgb = RGBColor(160, 160, 160)
    add_text(s, "A  PCA\u964d\u7ef4\nB  KMeans\u805a\u7c7b\u8ddd\u79bb\nC  GA\u7279\u5f81\u9009\u62e9\nD  PSO\u7279\u5f81+\u53c2\u6570\u4f18\u5316\nE  ACO\u7279\u5f81\u9009\u62e9", 3.58, 3.0, 2.9, 1.55, size=14.5)
    add_text(s, "Accuracy\nPrecision / Recall\nF1-score / AUC\nMalignant Recall", 9.55, 3.0, 1.9, 1.18, size=14.5)
    add_text(s, "\u5171\u540c\u70b9\uff1a\u4f7f\u7528\u76f8\u540c\u8bad\u7ec3/\u6d4b\u8bd5\u96c6\uff0c\u76f8\u540c\u968f\u673a\u79cd\u5b50\uff0c\u4fdd\u8bc1\u5bf9\u6bd4\u53ef\u91cd\u590d\u3002", 0.95, 5.25, 10.8, 0.45, size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_footer(s, 5)

    # 6 Method principles
    s = prs.slides.add_slide(blank)
    add_bg(s, 8)
    cover(s, 0.55, 0.35, 11.6, 0.72)
    cover(s, 0.45, 1.55, 12.1, 4.95)
    add_text(s, "\u4e94\u79cd\u65b9\u6cd5\u539f\u7406\uff1a\u4e0d\u540c\u7684\u7279\u5f81\u89c6\u89d2\uff0c\u540c\u4e00\u4e2a\u5206\u7c7b\u5668", 1.85, 0.42, 9.7, 0.46, size=25, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_method_box(s, "A", "PCA + SVM", "\u7528\u4e3b\u6210\u5206\u4fdd\u755995%\u65b9\u5dee\uff0c\u53bb\u9664\u5197\u4f59\u548c\u566a\u58f0\u65b9\u5411\u3002", 0.95, 1.75, 3.55, 0.86, BLUE)
    add_method_box(s, "B", "KMeans + SVM", "\u5148\u65e0\u76d1\u7763\u805a\u7c7b\uff0c\u518d\u628a\u5230\u805a\u7c7b\u4e2d\u5fc3\u7684\u8ddd\u79bb\u4f5c\u4e3a\u8865\u5145\u7279\u5f81\u3002", 0.95, 2.85, 3.55, 0.9, MID_BLUE)
    add_method_box(s, "C", "GA + SVM", "\u7528\u9009\u62e9\u3001\u4ea4\u53c9\u3001\u53d8\u5f02\u641c\u7d22\u7279\u5f81\u5b50\u96c6\uff0c\u9002\u5e94\u5ea6=\u51c6\u786e\u7387+\u5c11\u7279\u5f81\u5956\u52b1\u3002", 4.75, 1.75, 3.8, 1.0, GREEN)
    add_method_box(s, "D", "PSO + SVM", "\u7c92\u5b50\u7fa4\u540c\u65f6\u641c\u7d22\u7279\u5f81\u5b50\u96c6\u3001C\u548cgamma\uff0c\u627e\u5c40\u90e8\u6700\u4f18\u8d85\u53c2\u6570\u3002", 4.75, 3.0, 3.8, 1.0, ORANGE)
    add_method_box(s, "E", "ACO + SVM", "\u4fe1\u606f\u7d20\u8868\u793a\u7279\u5f81\u88ab\u9009\u4e2d\u7684\u503e\u5411\uff0c\u8fed\u4ee3\u589e\u5f3a\u9ad8\u8d28\u91cf\u7279\u5f81\u3002", 8.75, 2.35, 3.2, 1.0, RED)
    add_text(s, "\u8bb2\u89e3\u91cd\u70b9\uff1aPCA\u662f\u964d\u7ef4\uff0cKMeans\u63d0\u4f9b\u805a\u7c7b\u7ed3\u6784\uff0cGA/PSO/ACO\u5c5e\u4e8e\u667a\u80fd\u4f18\u5316\u641c\u7d22\u3002", 1.1, 5.58, 10.8, 0.42, size=15.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_footer(s, 6)

    # 7 Results
    s = prs.slides.add_slide(blank)
    add_bg(s, 8)
    cover(s, 0.55, 0.35, 11.6, 0.72)
    cover(s, 0.45, 1.25, 12.1, 5.35)
    add_text(s, "\u5b9e\u9a8c\u7ed3\u679c\uff1a\u52a0\u566a\u540e\u65b9\u6cd5\u5dee\u5f02\u53d8\u5f97\u660e\u663e", 2.1, 0.42, 9.0, 0.46, size=25, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    s.shapes.add_picture(str(ROOT / "outputs" / "all_methods_metrics_comparison.png"), Inches(0.8), Inches(1.42), width=Inches(7.2), height=Inches(4.05))
    add_text(s, "\u5173\u952e\u6570\u503c", 8.35, 1.45, 2.6, 0.32, size=19, bold=True, color=BLUE)
    add_text(s, f"\u51c6\u786e\u7387\u6700\u9ad8\uff1a{best_acc['Method']}  {best_acc['Accuracy']:.4f}", 8.35, 1.95, 3.75, 0.32, size=14.5)
    add_text(s, f"AUC\u6700\u9ad8\uff1a{best_auc['Method']}  {best_auc['AUC']:.4f}", 8.35, 2.38, 3.75, 0.32, size=14.5)
    add_text(s, f"\u6076\u6027\u53ec\u56de\u7387\u6700\u9ad8\uff1a{best_mrec['Method']}  {best_mrec['Malignant Recall']:.4f}", 8.35, 2.81, 3.75, 0.32, size=14.5)
    y = 3.45
    for _, row in metrics.iterrows():
        color = BLUE if row["Method"] == best_acc["Method"] else MID_BLUE
        small_bar(s, row["Method"], row["Accuracy"], 8.35, y, 1.8, color)
        y += 0.36
    add_text(s, "\u8bfb\u56fe\uff1aPCA+SVM\u6574\u4f53\u6700\u7a33\uff1bPSO+SVM\u66f4\u504f\u5411\u68c0\u51fa\u6076\u6027\uff0c\u4f46\u826f\u6027\u8bef\u5224\u589e\u52a0\u3002", 0.9, 5.72, 10.9, 0.46, size=15.2, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_footer(s, 7)

    # 8 Analysis and conclusion
    s = prs.slides.add_slide(blank)
    add_bg(s, 9)
    cover(s, 0.55, 0.35, 11.6, 0.72)
    cover(s, 0.45, 1.45, 12.1, 5.05)
    add_text(s, "\u7ed3\u8bba\u5206\u6790\uff1a\u51c6\u786e\u7387\u4e0d\u662f\u552f\u4e00\u6307\u6807\uff0c\u6076\u6027\u53ec\u56de\u7387\u5f88\u5173\u952e", 1.6, 0.42, 10.2, 0.46, size=24, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    panels = [
        ("\u6574\u4f53\u8868\u73b0", "PCA+SVM\u51c6\u786e\u7387\u6700\u9ad8\uff0c\u8bf4\u660e\u964d\u7ef4\u80fd\u538b\u7f29\u5197\u4f59\u4fe1\u606f\u3002", BLUE),
        ("\u533b\u5b66\u98ce\u9669", "PSO+SVM\u6076\u6027\u53ec\u56de\u7387\u6700\u9ad8\uff0c\u6f0f\u8bca\u66f4\u5c11\uff0c\u4f46\u603b\u51c6\u786e\u7387\u8f83\u4f4e\u3002", RED),
        ("\u4f18\u5316\u65b9\u6cd5", "GA/ACO\u80fd\u641c\u7d22\u7279\u5f81\u5b50\u96c6\uff0c\u8fed\u4ee3\u8f83\u5c11\u65f6\u6613\u9009\u5165\u566a\u58f0\u3002", GREEN),
    ]
    for i, (title, body, color) in enumerate(panels):
        x = 0.9 + i * 4.0
        shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.85), Inches(3.45), Inches(2.15))
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGBColor(248, 250, 255)
        shp.line.color.rgb = RGBColor(215, 225, 245)
        add_text(s, title, x + 0.15, 2.08, 3.1, 0.32, size=18, bold=True, color=color, align=PP_ALIGN.CENTER)
        add_text(s, body, x + 0.22, 2.62, 3.0, 1.02, size=12.8, color=TEXT, line_spacing=1.0)
    pill(s, "\u6c47\u62a5\u7ed3\u8bba", 1.05, 4.75, 2.1, 0.44, BLUE, 15.5)
    bullet_list(s, ["\u4e94\u79cd\u65b9\u6cd5\u90fd\u80fd\u5b8c\u6210\u4e73\u817a\u764c\u4e8c\u5206\u7c7b\uff0c\u4f46\u52a0\u566a\u540e\u7a33\u5065\u6027\u4e0d\u540c\u3002",
                    "\u5982\u679c\u8ffd\u6c42\u603b\u4f53\u51c6\u786e\u7387\uff0c\u63a8\u8350 PCA+SVM\uff1b\u5982\u679c\u4f18\u5148\u51cf\u5c11\u6076\u6027\u6f0f\u8bca\uff0c\u9700\u5173\u6ce8 PSO+SVM \u7684 Malignant Recall\u3002"], 1.1, 5.28, 10.7, 0.8, size=14.6)
    add_footer(s, 8)

    # 9 Thanks
    s = prs.slides.add_slide(blank)
    add_bg(s, 22)
    cover(s, 0.35, 3.9, 5.6, 2.75)
    add_text(s, "Thanks!", 0.78, 4.25, 3.1, 0.48, size=31, bold=True, color=TEXT)
    add_text(s, "\u7b2c\u5341\u56db\u5c0f\u7ec4\n\u5434\u4e9a\u8c6a\u3001\u5f90\u6821\u3001\u4e01\u5173\u8317\u3001\u5f20\u6cfd\u9526\u3001\u6234\u627f\u4e7e", 0.82, 5.16, 5.1, 0.62, size=15.5, color=BLUE)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
