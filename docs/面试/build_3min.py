# -*- coding: utf-8 -*-
"""生成《EaseHub 三分钟面试讲解》DOCX（含结构图）。"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(r"D:\AI\Agent\EaseBot\docs\面试")
DOCX = OUT_DIR / "EaseHub-3分钟面试讲解稿.docx"
DIAGRAM = OUT_DIR / "_structure.png"

FONT = "微软雅黑"
INK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x5A, 0x67, 0x6E)
TEAL = RGBColor(0x1F, 0x6F, 0x78)
TEAL_HEX = "1F6F78"
FILL = "F4F7F7"
BORDER_HEX = "D5DDE1"

# ---------------------------------------------------------------- 结构图

def build_diagram() -> Path:
    W, H = 1984, 512
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def font(path, size):
        return ImageFont.truetype(path, size)

    f_tag = font(r"C:\Windows\Fonts\msyhbd.ttc", 26)
    f_name = font(r"C:\Windows\Fonts\msyhbd.ttc", 40)
    f_sub = font(r"C:\Windows\Fonts\msyh.ttc", 24)

    def band(items, y, box_w, box_h, gap, outline, tag, tag_y, name_size=40, sub_size=24):
        d.text((50, tag_y), tag, font=f_tag, fill="#1F6F78")
        total = len(items) * box_w + (len(items) - 1) * gap
        x = (W - total) // 2
        for idx, (name, sub) in enumerate(items):
            box = [x, y, x + box_w, y + box_h]
            d.rounded_rectangle(box, radius=16, outline=outline, width=3, fill="#FFFFFF")
            cy = y + box_h // 2
            f_n = font(r"C:\Windows\Fonts\msyhbd.ttc", name_size)
            f_s = font(r"C:\Windows\Fonts\msyh.ttc", sub_size)
            cx = x + box_w / 2
            d.text((cx, cy - 26), name, font=f_n, fill="#1A1A1A", anchor="mm")
            d.text((cx, cy + 32), sub, font=f_s, fill="#5A676E", anchor="mm")
            d.text((x + 18, y + 14), f"{idx + 1:02d}", font=font(r"C:\Windows\Fonts\msyhbd.ttc", 22),
                   fill="#B7C4C8" if outline != "#1F6F78" else "#8FB3B7")
            x += box_w + gap

    band(
        [("Agent Loop", "中枢 · 25 圈上限"),
         ("工具与技能", "12 个工具 + SKILL.md"),
         ("大模型接入", "22 家 · 2 套协议"),
         ("记忆与会话", "三层记忆 · 8 张表"),
         ("Cron 与心跳", "生物钟 · 每小时醒")],
        y=50, box_w=340, box_h=172, gap=24, outline="#1F6F78",
        tag="本体 · 五个核心模块（这三分钟讲的就是它们）", tag_y=4,
    )
    band(
        [("RAG 与 Wiki", "切块 · 检索 · 重排"),
         ("API 与渠道", "15 个路由 · 8 个渠道"),
         ("前端 Vue3", "流式 · 工具卡 · 设置")],
        y=318, box_w=496, box_h=146, gap=30, outline="#C2CDD2",
        tag="外壳 · 三个支撑模块（一句带过）", tag_y=264,
        name_size=36, sub_size=23,
    )
    img.save(DIAGRAM, dpi=(300, 300))
    return DIAGRAM


# ---------------------------------------------------------------- 排版工具

def set_run(run, size=10.5, bold=False, color=INK, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font)


def rich(p, text, size=10.5, color=INK, bold_color=None, spacing=1.30, space_after=0):
    """支持 **加粗** 的行内标记。"""
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    for i, piece in enumerate(text.split("**")):
        if not piece:
            continue
        run = p.add_run(piece)
        if i % 2 == 1:
            set_run(run, size=size, bold=True, color=bold_color or color)
        else:
            set_run(run, size=size, bold=False, color=color)
    return p


def body(doc, text, size=10.5, color=INK, space_after=6, indent=0.0, spacing=1.30):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(indent)
    rich(p, text, size=size, color=color, spacing=spacing, space_after=space_after)
    return p


def h1(doc, num, text, before=16):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(9)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"{num} · {text}")
    set_run(run, size=14.5, bold=True, color=TEAL)
    ppr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    hubtom = OxmlElement("w:hubtom")
    hubtom.set(qn("w:val"), "single")
    hubtom.set(qn("w:sz"), "6")
    hubtom.set(qn("w:space"), "4")
    hubtom.set(qn("w:color"), "C9D6DA")
    bdr.append(hubtom)
    ppr.append(bdr)
    return p


def shade(el, fill):
    ppr = el.get_or_add_pPr() if hasattr(el, "get_or_add_pPr") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def fix_layout(table, width_cm):
    tblpr = table._tbl.tblPr
    tblw = OxmlElement("w:tblW")
    tblw.set(qn("w:w"), str(int(width_cm / 2.54 * 1440)))
    tblw.set(qn("w:type"), "dxa")
    tblpr.append(tblw)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)


def cell_margins(table, top=80, hubtom=80, left=140, right=140):
    tblpr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for name, val in (("top", top), ("left", left), ("hubtom", hubtom), ("right", right)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tblpr.append(mar)


def table_borders(table, color=BORDER_HEX, sz=6):
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for name in ("top", "left", "hubtom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(sz))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    tblpr.append(borders)


def cell_fill(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def cell_text(cell, text, size=9.0, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.22
    for i, piece in enumerate(text.split("**")):
        if not piece:
            continue
        run = p.add_run(piece)
        set_run(run, size=size, bold=bold or i % 2 == 1, color=color)


def make_table(doc, headers, rows, widths, header_fill=TEAL_HEX, zebra=True, keep_together=False):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table_borders(table)
    cell_margins(table)
    fix_layout(table, sum(widths))

    hdr = table.rows[0]
    trpr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trpr.append(th)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        cell_fill(c, header_fill)
        cell_text(c, h, size=9.0, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            c.width = Cm(widths[i])
            if zebra and r_idx % 2 == 1:
                cell_fill(c, "F7F9F9")
            cell_text(c, val, size=9.0)
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    if keep_together:
        for r_idx, row in enumerate(table.rows):
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            if r_idx < len(table.rows) - 1:
                for c in row.cells:
                    for para in c.paragraphs:
                        para.paragraph_format.keep_with_next = True
    return table


def onecell_block(doc, head, spoken, note=None, fill=FILL):
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    cell.width = Cm(16.6)
    cell_fill(cell, fill)

    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for name in ("top", "left", "hubtom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{name}")
        if name == "left":
            node.set(qn("w:val"), "single")
            node.set(qn("w:sz"), "24")
            node.set(qn("w:color"), TEAL_HEX)
        else:
            node.set(qn("w:val"), "nil")
        node.set(qn("w:space"), "0")
        borders.append(node)
    tblpr.append(borders)
    cell_margins(table, top=130, hubtom=130, left=220, right=180)
    fix_layout(table, 16.6)

    trpr = table.rows[0]._tr.get_or_add_trPr()
    trpr.append(OxmlElement("w:cantSplit"))

    cell.text = ""
    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    p0.paragraph_format.line_spacing = 1.2
    r = p0.add_run(head)
    set_run(r, size=8.5, bold=True, color=TEAL)

    p1 = cell.add_paragraph()
    rich(p1, spoken, size=11.5, color=INK, spacing=1.40, space_after=0)

    if note:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(6)
        rich(p2, note, size=8.5, color=GRAY, spacing=1.30, space_after=0)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    set_run(spacer.add_run(""), size=5)
    return table


def add_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("EaseHub · 三分钟面试讲解　·　第 ")
    set_run(r, size=8, color=GRAY)
    add_field(p, "PAGE")
    r = p.add_run(" 页 / 共 ")
    set_run(r, size=8, color=GRAY)
    add_field(p, "NUMPAGES")
    r = p.add_run(" 页")
    set_run(r, size=8, color=GRAY)


def add_field(p, name):
    run = p.add_run()
    set_run(run, size=8, color=GRAY)
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = name
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "end")
    for node in (f1, instr, f2, text, f3):
        run._r.append(node)


# ---------------------------------------------------------------- 文档

def build():
    diagram = build_diagram()

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.hubtom_margin = Cm(1.9)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)
    add_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    # ---- 标题区
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    set_run(p.add_run("面试讲解 · 3 分钟 · 口播稿"), size=8.5, bold=True, color=TEAL)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.1
    set_run(p.add_run("EaseHub"), size=26, bold=True, color=INK)
    set_run(p.add_run("  八个模块，五个讲透"), size=17, bold=False, color=GRAY)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    set_run(p.add_run("后端 159 个 Python 文件 · 22 家模型 · 12 个工具 · 8 张表 · 8 个渠道"),
            size=8.5, color=GRAY)

    pic = doc.add_paragraph()
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.space_before = Pt(4)
    pic.paragraph_format.space_after = Pt(2)
    pic.add_run().add_picture(str(diagram), width=Cm(16.6))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    set_run(cap.add_run("这五个决定它是不是“活的”；另三个决定它能不能被用起来。"), size=8.5, color=GRAY)

    # ---- 1
    h1(doc, "一", "这份稿子怎么用", before=6)
    body(doc, "三分钟最大的浪费是平均用力：八个模块各二十秒，听完一个都记不住。所以这份稿做了一次减法——"
              "八个模块用一个表带过，其余时间全给五个核心模块。"
              "背的时候**只背下面九句加粗的话**，其余现场组织。九句记住了，这条线就断不了：")

    lines = [
        "一个跑在本机的**私人 Agent**。",
        "前五个是**身体**，后三个是**外壳**。",
        "循环难的不是循环，是**它怎么停**。",
        "工具回答“能做什么”，技能回答“**怎么做**”。",
        "二十二家两套协议，**换模型不改循环一行**。",
        "记忆三层，**不上向量库是故意的**。",
        "心跳没另起线程，**复用 cron**。",
        "不是聊天框，是**有预算、有边界、有生物钟的运行时**。",
        "**您想从哪个往下挖？**",
    ]
    for i, line in enumerate(lines, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.32
        set_run(p.add_run(f"{i}. "), size=9.5, bold=True, color=TEAL)
        rich(p, line, size=10, color=INK, spacing=1.32)
        p.paragraph_format.space_after = Pt(1)

    body(doc, "两条纪律。**他插话就停**——三分钟被打断是好事，说明钩子起作用了，顺着他的问题走，比守着时间表重要。"
              "**稿子按三分二十秒写**，现场会自然讲成三分钟：停顿、眼神、他点头的那半秒，都会吃掉时间。宁可备多二十秒。",
         space_after=2)

    # ---- 2
    h1(doc, "二", "时间轴：每一段落说哪一句")
    make_table(
        doc,
        ["时间", "段落", "这一段你真正要做的事", "秒"],
        [
            ["0:00–0:18", "定位", "一句话说清“这是什么”，报两个数字（159 个文件 / 八个模块）", "18"],
            ["0:18–0:50", "全景", "边讲边用手比一个 5 + 3 的结构，“前五个是身体”", "32"],
            ["0:50–1:10", "① Agent Loop", "抛出那句“难的不是循环，是怎么停”", "20"],
            ["1:10–1:33", "② 工具与技能", "把工具和技能**分成两件事**讲，别混成一个", "23"],
            ["1:33–1:53", "③ 大模型接入", "落一句“换模型不该改循环一行”", "20"],
            ["1:53–2:15", "④ 记忆与会话", "主动交出取舍：为什么不上向量库", "22"],
            ["2:15–2:35", "⑤ Cron 与心跳", "落一句“心跳没有另起线程”", "20"],
            ["2:35–3:00", "收尾", "给一个评价，然后把话筒递回去", "25"],
        ],
        widths=[2.9, 3.6, 9.4, 1.2],
    )

    # ---- 3
    h1(doc, "三", "口播全文（三分二十秒版）")
    body(doc, "方框里是**照着说**的话；灰色小字是给你的旁注，不上台。", space_after=8)

    onecell_block(
        doc, "00:00 — 00:18 ｜ 定位",
        "这个项目叫 **EaseHub**，一个跑在本机的私人 Agent：能对话，能动手改文件，能接微信飞书，还能到点自己干活。"
        "后端 **159 个 Python 文件**，**八个模块**，前端 Vue3。",
        "旁注：不要念技术栈清单。这句只干一件事——让他知道这不是个 demo。",
    )

    onecell_block(
        doc, "00:18 — 00:50 ｜ 全景（手比 5 + 3）",
        "八个模块分两组。前五个是它的**身体**：Agent Loop 是中枢，工具与技能是手脚，大模型接入是语言，"
        "记忆与会话负责记，Cron 和心跳是生物钟。后三个是**外壳**：RAG 与 Wiki 是知识，"
        "API 加八个渠道负责进出，前端负责被看见。今天重点讲前五个——**它们决定这个 Agent 是不是“活的”**。",
        "旁注：“是不是活的”这句停半秒。它是全场的钩子，后面每一段都在给这句话举证。",
    )

    onecell_block(
        doc, "00:50 — 01:10 ｜ ① Agent Loop",
        "第一个，Agent Loop。说穿了是一个 while 循环，**难的不是循环，是它怎么停**。"
        "每一圈我只问模型一件事：还要工具吗。要，就执行、把结果塞回去、再问；不要，就收尾。"
        "上限 **25 圈**，这 25 同时也是工具预算，用完**明确告诉用户**，不静默截断。",
        "旁注：如果他皱眉，补一句“25 次用完会给用户一行提示，不是悄悄断掉”——这句话是在说产品意识。",
    )

    onecell_block(
        doc, "01:10 — 01:33 ｜ ② 工具与技能",
        "第二，工具与技能，是手脚。工具走**注册表**——模型能碰什么，由我注册决定；文件读写有**工作区边界**，"
        "命令有黑名单和 **60 秒超时**。技能不是工具：**SKILL.md** 平时只把名字和一句话给模型，真命中才读全文。"
        "十二个工具回答“能做什么”，技能回答“怎么做”。",
        "旁注：这里一定被追问“和 prompt 什么区别”。备用一句：prompt 是我写的固定指令，技能是他按需去拿的说明书。",
    )

    onecell_block(
        doc, "01:33 — 01:53 ｜ ③ 大模型接入",
        "第三，大模型接入，是语言。**二十二家**厂商、**两套**协议，我压成一个**流式生成器**，"
        "只吐三种块：内容、工具调用、推理。**换模型不该改循环一行**——差异全关在 tool_parser 那一层。",
        "旁注：别说“我支持 22 家”就停。加一句“真正难的不是请求格式，是工具调用怎么回来”，可信度立刻不一样。",
    )

    onecell_block(
        doc, "01:53 — 02:15 ｜ ④ 记忆与会话",
        "第四，记忆与会话，三层：库里的**原始消息**、超窗口之后的**前缀摘要**，以及 **MEMORY.md**。"
        "摘要带一个“覆盖到哪条消息”的指针，下次**只增量合并**，不重算；再溢出就写一行“日期|来源|内容”，"
        "能搜、能按行号读。**不上向量库是故意的**：这个量级，可读可改比召回率重要。",
        "旁注：这是全场最值钱的一段。主动说出“我放弃了什么”，比多讲两个功能有用。",
    )

    onecell_block(
        doc, "02:15 — 02:35 ｜ ⑤ Cron 与心跳",
        "第五，Cron 与心跳，让它**自己会动**。任务落库、next_run 也落库，重启按库里的时间续上。"
        "心跳**没有另起线程**，就是内置的一条每小时 cron：空闲超**四小时**、在**早八到晚十**、"
        "避开晚九后的静默段、今天还没问候满**两次**——四条都满足才开口。",
        "旁注：四个数字报完就停。他不问“为什么是四小时”，就绝不解释——解释多了像在辩护。",
    )

    onecell_block(
        doc, "02:35 — 03:00 ｜ 收尾",
        "所以它不是套了个 API 的聊天框，是一个**有预算、有边界、有记忆、有生物钟的运行时**。"
        "我最想聊两个取舍：为什么记忆不上向量库，为什么心跳要复用 cron。**您想从哪个往下挖？**",
        "旁注：“您想从哪个往下挖”是把选择权交出去。他选哪个，你就知道他在意什么，后面十分钟都顺着讲。",
    )

    body(doc, "", space_after=6)
    body(doc, "**如果他说“你只有一分钟”**——用这一段，30 秒讲完：", space_after=4)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    rich(p, "“EaseHub 是一个本机私人 Agent，后端 159 个 Python 文件、八个模块。核心五个：25 圈上限的 Agent Loop、"
            "受注册表管控的 12 个工具加 SKILL.md 技能、把 22 家模型压成两套协议的接入层、三层记忆、"
            "以及复用 cron 的心跳。一句话——它不是聊天框，是有预算、有边界、有生物钟的运行时。”",
         size=10, color=INK, spacing=1.42, space_after=0)

    # ---- 4
    h1(doc, "四", "八个模块：被追问“还有哪几个”时用这张表", before=0)
    make_table(
        doc,
        ["模块", "它解决什么", "一个能说出口的细节"],
        [
            ["① Agent Loop", "一轮对话怎么推进、怎么停", "25 圈 = 工具预算；401/429 换 key 重试，不占圈数"],
            ["② 工具与技能", "模型能碰什么、怎么碰", "12 个工具；工作区边界 + 命令黑名单 + 60 秒超时"],
            ["③ 大模型接入", "一家家模型怎么统一", "22 家 → 2 套协议 → 1 个流式接口"],
            ["④ 记忆与会话", "记什么、放哪、怎么找回", "8 张表；原始消息 / 前缀摘要 / MEMORY.md 三层"],
            ["⑤ Cron 与心跳", "什么时候自己动", "croniter + next_run 落库；问候要过四道闸"],
            ["⑥ RAG 与 Wiki", "文档怎么变成能查的知识", "切块 + 向量与 BM25 双路 + 重排；Wiki 是共享知识"],
            ["⑦ API 与渠道", "外面怎么进来", "15 个路由 + WebSocket；8 个渠道适配"],
            ["⑧ 前端 Vue3", "人怎么看它", "只认三种流事件：增量文本、工具卡、结束"],
        ],
        widths=[3.5, 5.4, 8.1],
        keep_together=True,
    )
    body(doc, "讲的时候只伸一根手指点前五行：“这五个我细说，后三个您问哪个我展开。”"
              "**主动划边界比全都讲一遍更像做过项目。**", space_after=3)

    # ---- 5
    h1(doc, "五", "追问应答卡（每题三句，答完就停）")
    qa = [
        ("为什么记忆不用向量库？",
         "三个原因一个代价：量小（一天几条）、要可读可改、要能人肉审计“它为什么记错”。代价是语义召回弱，"
         "换个说法就搜不到，所以我用关键词 + 行号 + 全文注入兜底。规模到万行、或者要跨用户共享时，我再上混合检索。"),
        ("死循环怎么防？",
         "四道：25 圈硬上限；重复工具调用按 id 去重；用户取消每圈检查一次；单工具 60 秒超时。"
         "代价是硬上限会误杀合法长任务，所以 spawn / workflow 这类自己管超时的工具，外层等待豁免。"),
        ("上下文怎么压，会不会丢关键信息？",
         "窗口内原文不动，只压窗口外的前缀；尾部始终留原文；否定词和硬约束放 system prompt，不进摘要。"
         "另外默认其实是关的（max_history_messages=0）——本地对话短，压不压是配置，不是写死的。"),
        ("工具选错了怎么定位？",
         "分三层看：选错工具（改 description）、参数错（改 schema）、返回错（改工具实现）。"
         "每次调用都落 tool_conversation 表，能按会话回放。优先级永远是先改描述，不改模型。"),
        ("22 家怎么抹平差异？",
         "按协议分两族，不按厂商：OpenAI 兼容一族走 chat_completions，Anthropic 一族走 messages。"
         "真正不一样的是工具调用的增量格式，所以单拆一层 tool_parser。不支持 function call 的模型，退化成输出 JSON 再解析。"),
        ("子代理和主循环什么关系？",
         "spawn 开一个独立上下文的子代理，跑完只回结论，中间过程不进主上下文——这是最直接的省 token 手段。"
         "代价是你看不见中间过程，只能靠结论和审计日志。"),
        ("技能会不会污染上下文？",
         "会，所以做渐进披露：平时只露 name + description（上限 1024 字符），命中才读正文。"
         "边界是：工具是可执行的原子能力，技能是“这类活该怎么干”的自然语言流程。"),
        ("心跳怎么保证不打扰、不重复？",
         "四道闸：空闲 4 小时、活跃时段 8–22、静默时段 21–8、每天最多 2 次。"
         "再加状态文件记当天次数、内置 job 用固定 id 去重，重启不会变出第二条。"),
        ("重启后漏掉的定时任务补不补？",
         "不补跑，只按 next_run 重算下一次。理由是补跑在“每天发日报”这类任务上会重复打扰，宁缺不重。"
         "要补的场景，用 delete_on_success 加重试次数单独配。"),
        ("安全做了什么？",
         "三处：命令黑名单 + 工作区路径限制；危险操作默认关（allow_dangerous=False）；全量审计日志，"
         "谁在哪个会话调了什么、耗时多少都留痕。代价是白名单会伤灵活性，所以默认只做黑名单。"),
        ("你怎么知道它做对了？",
         "三层：可复跑的冒烟判据、契约测试（工具执行、技能 frontmatter、prompt 缓存稳定性）、"
         "外加一个独立 judge——另开一个会话审我的代码，不继承我的结论。"),
        ("最大的坑是什么？",
         "批量落盘 29 个文件，行数和 import 全过，但一条运行态都没验——“行数一致”不等于“跑得起来”。"
         "后来补了启动链路冒烟，才敢说通过。这件事让我把“判据”和“通过”分开了。"),
    ]
    for i, (q, a) in enumerate(qa, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.keep_with_next = True
        set_run(p.add_run(f"Q{i}  "), size=9, bold=True, color=TEAL)
        set_run(p.add_run(q), size=10.5, bold=True, color=INK)
        pa = doc.add_paragraph()
        pa.paragraph_format.left_indent = Cm(0.62)
        rich(pa, a, size=9.8, color=RGBColor(0x33, 0x3D, 0x43), spacing=1.32, space_after=2)

    # ---- 6
    h1(doc, "六", "事实核对表：这些数字都能落到代码上", before=0)
    body(doc, "面试被追问“这个数哪来的”，要能立刻指回去。下面每个数都对过源码，说错一个都会掉档。", space_after=8)
    make_table(
        doc,
        ["你将要说", "实际值", "出处"],
        [
            ["159 个 Python 文件", "backend/ 下 159 个 .py", "目录统计"],
            ["12 个工具", "启动日志：12 个工具注册", "runs/u60-69/status.md"],
            ["25 圈上限", "max_iterations = 25", "config/schema.py:48 · agent/loop.py:54"],
            ["60 秒工具超时", "tool_timeout_seconds = 60", "config/schema.py:160"],
            ["子代理 20 分钟", "subagent_timeout = 1200", "config/schema.py:149"],
            ["22 家模型 / 2 套协议", "registry 22 条；OpenAI + Anthropic 两族", "providers/registry.py"],
            ["8 张表", "session / message / setting / cron_job / task / personality / tool_conversation / agent_team", "backend/models/"],
            ["8 个渠道", "微信 / 企微 / 飞书 / 钉钉 / QQ / TG / 微博 / 小智", "modules/channels/"],
            ["15 个路由", "app.py 里 include_router 15 次", "backend/app.py:480–494"],
            ["空闲 4 小时 / 每天 2 次", "idle_threshold_hours=4 · max_greets_per_day=2", "config/schema.py:107–110"],
            ["历史窗口默认不限", "max_history_messages = 0（短摘要默认关）", "config/schema.py:121–130"],
        ],
        widths=[4.6, 7.4, 5.0],
    )

    # ---- 7
    h1(doc, "七", "三个别踩的坑")
    pits = [
        ("别背代码。",
         "“这里第几行调了什么”是面试里最没信息量的话。要说“我为什么这么写、当时放弃了什么”。"
         "真被追问实现，先给结构，再补一句代码级证据（比如“取消令牌在每圈开头查一次”）。"),
        ("别把没做完的说成做完了。",
         "前端页面还在补、真模型要配 key——被问到就直说，然后接一句“接口契约和事件协议已经定了”。"
         "面试官对“知道自己的边界”的评价，高于“什么都做了”。"),
        ("别平均用力。",
         "八个模块各二十秒是平庸；五个讲透、三个一句带过，才显得有主次。"
         "讲完如果他记住了“有预算、有边界”这四个字，这三分钟就赢了。"),
    ]
    for i, (lead, text) in enumerate(pits, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        set_run(p.add_run(f"{i}.  "), size=11, bold=True, color=TEAL)
        set_run(p.add_run(lead), size=11, bold=True, color=INK)
        body(doc, text, size=10, color=RGBColor(0x33, 0x3D, 0x43), indent=0.6, space_after=2)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(p.add_run("—— 讲完这句就停，把下一句留给他问 ——"), size=8.5, color=GRAY)

    doc.save(DOCX)
    return DOCX


if __name__ == "__main__":
    path = build()
    print("OK", path)




