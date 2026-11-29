# -*- coding: utf-8 -*-
"""Rebuild RaymondYang_Resume as a one-page English resume (docx -> PDF).

Source of truth for layout: the original RaymondYang_Resume.pdf metrics
(Calibri, A4, 1.55 cm margins, navy #1F3F6E section rules).

Project order (2026-11-27 request):
    1) EaseHub (agent framework)   2) Tianlian WMS   3) Vision fine-tuning
"""

import copy
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# --------------------------------------------------------------------------
# tunables (visual fine-tuning)
# --------------------------------------------------------------------------
P = dict(
    body=8.5,
    body_lh=1.0,
    name=25.0,
    contact=10.0,
    section=12.0,
    entry=10.0,
    date=9.0,
    sec_before=5.6,
    sec_after=2.8,
    edu_after=1.4,
    edu_text=8.5,
    edu_right=7.8,
    skill_after=0.2,
    proj_before=3.0,
    entry_first=2.5,
    title_after=0.6,
    honors_after=1.2,
    top_margin=1.55,
)

NAVY = RGBColor(0x1F, 0x33, 0x54)
RULE = "1F3F6E"
INK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x40, 0x40, 0x40)
HEAD = RGBColor(0x0F, 0x0F, 0x0F)
FONT = "Calibri"

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(P["top_margin"])
sec.bottom_margin = Cm(1.45)
sec.left_margin = Cm(1.55)
sec.right_margin = Cm(1.55)
CONTENT_W = Pt(507.3)          # 21.0 - 2*1.55 cm  -> 507.3 pt
CENTER_TAB = Pt(250.8)         # centre tab (matches original optical centre)

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(P["body"])
normal.font.color.rgb = INK
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = 1.0
rpr = normal.element.get_or_add_rPr()
rfonts = rpr.find(qn("w:rFonts"))
if rfonts is None:
    rfonts = OxmlElement("w:rFonts")
    rpr.append(rfonts)
for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
    rfonts.set(qn(attr), FONT)


def font(run, size=None, bold=False, color=None, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size if size else P["body"])
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    return run


def para(before=0, after=0, line=None, align=None, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if keep:
        pf.keep_with_next = True
    return p


def bottom_rule(p, sz=10, space=2, color=RULE):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))       # eighths of a point -> 1.25 pt
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def floating_picture(run, path, width_pt, height_pt, x_pt, y_pt, anchor_id=1):
    """Anchor a picture to an absolute page position, behind the text."""
    run.add_picture(path, width=Pt(width_pt), height=Pt(height_pt))
    drawing = run._r.find(qn("w:drawing"))
    inline = drawing.find(qn("wp:inline"))
    graphic = copy.deepcopy(inline.find(qn("a:graphic")))
    extent = inline.find(qn("wp:extent"))
    cx, cy = extent.get("cx"), extent.get("cy")

    EMU = 12700.0  # per point
    anchor = OxmlElement("wp:anchor")
    for k, v in (("distT", "0"), ("distB", "0"), ("distL", "0"), ("distR", "0"),
                 ("simplePos", "0"), ("relativeHeight", "2"), ("behindDoc", "1"),
                 ("locked", "0"), ("layoutInCell", "0"), ("allowOverlap", "1")):
        anchor.set(k, v)
    sp = OxmlElement("wp:simplePos")
    sp.set("x", "0")
    sp.set("y", "0")
    anchor.append(sp)
    ph = OxmlElement("wp:positionH")
    ph.set("relativeFrom", "page")
    off = OxmlElement("wp:posOffset")
    off.text = str(int(round(x_pt * EMU)))
    ph.append(off)
    anchor.append(ph)
    pv = OxmlElement("wp:positionV")
    pv.set("relativeFrom", "page")
    off = OxmlElement("wp:posOffset")
    off.text = str(int(round(y_pt * EMU)))
    pv.append(off)
    anchor.append(pv)
    ex = OxmlElement("wp:extent")
    ex.set("cx", cx)
    ex.set("cy", cy)
    anchor.append(ex)
    ee = OxmlElement("wp:effectExtent")
    for k in ("l", "t", "r", "b"):
        ee.set(k, "0")
    anchor.append(ee)
    anchor.append(OxmlElement("wp:wrapNone"))
    docPr = OxmlElement("wp:docPr")
    docPr.set("id", str(anchor_id))
    docPr.set("name", "Photo")
    anchor.append(docPr)
    anchor.append(graphic)
    drawing.remove(inline)
    drawing.append(anchor)


def section(title, before=None):
    p = para(before=P["sec_before"] if before is None else before,
             after=P["sec_after"], line=1.0, keep=True)
    font(p.add_run(title.upper()), P["section"], bold=True, color=HEAD)
    bottom_rule(p)
    return p


def tab_line(left, mid, right, left_bold=False, mid_bold=True, right_size=None,
             after=0, color_right=None, size=None):
    size = size or P["body"]
    p = para(before=0, after=after, line=1.0)
    p.paragraph_format.tab_stops.add_tab_stop(CENTER_TAB, WD_TAB_ALIGNMENT.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(CONTENT_W, WD_TAB_ALIGNMENT.RIGHT)
    font(p.add_run(left), size, bold=left_bold)
    p.add_run("\t")
    font(p.add_run(mid), size, bold=mid_bold)
    p.add_run("\t")
    font(p.add_run(right), right_size or size, bold=mid_bold, color=color_right)
    return p


def entry(title, date, before=None):
    p = para(before=P["proj_before"] if before is None else before,
             after=P["title_after"], line=1.0, keep=True)
    p.paragraph_format.tab_stops.add_tab_stop(CONTENT_W, WD_TAB_ALIGNMENT.RIGHT)
    font(p.add_run(title), P["entry"], bold=True)
    font(p.add_run("\t" + date), P["date"], color=GRAY)
    return p


def project_text(label, text):
    p = para(before=1.0, after=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep=False)
    p.paragraph_format.line_spacing = P["body_lh"]
    font(p.add_run(label + " "), P["body"], bold=True)
    font(p.add_run(text), P["body"])
    return p


def bullet(text):
    p = para(before=0, after=P["skill_after"], line=1.0)
    pf = p.paragraph_format
    pf.left_indent = Pt(12)
    pf.first_line_indent = Pt(-12)
    pf.tab_stops.add_tab_stop(Pt(12), WD_TAB_ALIGNMENT.LEFT)
    font(p.add_run("\u2022\t"), P["body"])
    font(p.add_run(text), P["body"])
    return p


# ------------------------------------------------------------------ header
p = para(before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
p.paragraph_format.line_spacing = 0.88
font(p.add_run("Yang Gaozi"), P["name"], bold=True)
floating_picture(p.runs[0], r"D:\AI\Agent\resume\photo_from_pdf.png",
                 69.4, 97.1, 472.9, 26.1)

p = para(before=0, after=3.4, align=WD_ALIGN_PARAGRAPH.CENTER)
font(p.add_run("Phone: +86 150 0284 1596"), P["contact"])
p = para(before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
font(p.add_run("Email: yangrmond@gmail.com"), P["contact"])

# --------------------------------------------------------------- education
section("Education", before=26.5)
tab_line("2023/09 \u2013 2027/07", "Northeastern University",
         "Information Security (B.Eng., final year)", after=P["edu_after"],
         size=P["edu_text"], right_size=P["edu_right"])
tab_line("2027/09 (Incoming)",
         "University of Electronic Science and Technology of China",
         "Computer Technology (M.Eng., exam-exempt)", after=P["edu_after"],
         size=P["edu_text"], right_size=P["edu_right"])
tab_line("GPA: 3.99/5.00", "Rank: 13/94", "English: IELTS 7.5",
         left_bold=True, mid_bold=True, after=0, size=P["edu_text"])

# ------------------------------------------------------------------ skills
section("Technical Skills")
for t in [
    "Proficient in C++ object-oriented programming: inheritance, polymorphism, "
    "virtual functions.",
    "Proficient in Python, FastAPI and Vue 3; familiar with STL containers and "
    "C++11 move semantics.",
    "Familiar with the principles and engineering of agents (ReAct, Function Calling).",
    "Familiar with harness engineering: context governance and tool governance.",
    "Solid grasp of core data structures: arrays, linked lists, stacks, queues, "
    "binary trees.",
    "Solid grasp of core algorithms: sorting, two pointers, recursion, backtracking, "
    "dynamic programming.",
    "Familiar with AI-assisted programming with Cursor and Codex: vibe coding and "
    "token cost control.",
    "Familiar with LLM applications and Transformer internals: self-attention, "
    "positional encoding.",
    "Familiar with operating systems: memory management, process scheduling; "
    "TCP/IP four-layer model.",
]:
    bullet(t)

# ---------------------------------------------------------------- projects
section("Project Experience")

# 1) agent framework
entry("EaseHub: Agent Framework and Runtime Hub | First Contributor",
      "2026/06 \u2013 2026/10", before=P["entry_first"])
project_text(
    "Project Overview:",
    "EaseHub is a local, long-running agent harness and runtime hub built on a "
    "Python/FastAPI backend with a Vue 3 + TypeScript frontend. A ReAct-style agent "
    "loop acts as the core scheduler, chaining reasoning, tool calls, result "
    "write-back and termination decisions into a closed loop. The upper layer "
    "orchestrates eight capability domains \u2014 personas, agent teams, workflows, "
    "tool registry, long-term memory, model routing and IM channel gateway \u2014 while "
    "the lower layer unifies access to the local workspace and the secure execution "
    "boundary. One tool registry fronts both built-in tools and remote MCP servers, "
    "and a RAG pipeline built on chunking, hybrid BM25 + dense retrieval and "
    "reranking grounds answers in private documents and a shared Wiki, supporting "
    "multi-entry collaboration and long-horizon tasks.")
project_text(
    "Contributions:",
    "1) Implemented the ReAct reasoning loop, using a state machine to drive tool-call "
    "orchestration, result write-back and multi-round convergence. 2) Built the Tool "
    "Registry and execution layer with Skill extension support, plus an MCP client "
    "that connects external servers over stdio/SSE and namespaces discovered tools "
    "per session. 3) Abstracted the Provider layer, uniformly adapting "
    "OpenAI/Anthropic protocols and Function Calling, with model routing and "
    "per-session model override. 4) Implemented context engineering and long-term "
    "memory: summary compression and context injection under a token budget, with "
    "state isolated per session. 5) Built the FastAPI REST/WebSocket service and the "
    "Vue 3 chat UI, streaming tokens and tool-call cards into the browser. 6) Built "
    "scheduled tasks, proactive reminders and background residency on Cron Scheduler "
    "and Heartbeat.")

# 2) Tianlian WMS (software copyright)
entry("Software Copyright | Tianlian WMS", "2025/09 \u2013 2025/12")
project_text(
    "Project Overview:",
    "An online purchase\u2013sales\u2013inventory management system for small and "
    "medium-sized businesses. CMake unifies conditional builds across the Linux and "
    "MSVC toolchains, while delivery uses multi-stage Docker builds plus static "
    "linking on Linux to eliminate version drift. The system spans four domains "
    "\u2014 purchasing, sales, inventory and finance \u2014 and supports intelligent "
    "replenishment and integrated business\u2013finance accounting. A self-developed "
    "lightweight query engine, built on a hand-written B+ tree index and WAL crash "
    "recovery, provides database-kernel-level capability and guarantees transaction "
    "atomicity and recoverability in strongly consistent scenarios such as inventory "
    "deduction and ledger reconciliation.")
project_text(
    "Contributions:",
    "1) Developed the auxiliary-attribute backend modules in C++ on the Oat++ (oatpp) "
    "framework, delivering income/expense category listing and paginated queries. "
    "2) Used CMake to detect system environments dynamically, unifying dependency "
    "management and the build workflow on Windows and Linux. 3) Introduced Redis "
    "caching for permission and configuration data, with an event-notification "
    "mechanism keeping the cache consistent; API response time dropped from 2 s to "
    "under 100 ms and concurrency capacity rose roughly fivefold.")

# 3) vision foundation model fine-tuning
entry("China Robot and AI Competition \u2014 National Second Prize | "
      "Vision Foundation Model Fine-Tuning", "2026/02 \u2013 2026/05")
project_text(
    "Project Overview:",
    "Targeting insufficient cross-layer semantic interaction and the spatial "
    "misalignment between local prompts and image regions in visual prompt tuning, "
    "proposed a dual-level visual prompt fusion fine-tuning framework. It adopts DSA "
    "and RSA as two spatial alignment pathways and relies on an internal-correlation "
    "module to model intra-correlation between prompt tokens and image patches: "
    "shallow prompts adaptively focus on discriminative regions, while deep prompts "
    "preserve semantic consistency under rigid constraints and aggregate neighboring "
    "context. A global prompt inheritance mechanism carries semantics across layers, "
    "jointly modeling global priors and local detail.")
project_text(
    "Contributions:",
    "1) Led the design and implementation of the DSA and RSA local alignment modules: "
    "DSA uses deformable attention and offset regression for adaptive receptive-field "
    "resampling at shallow layers, while RSA uses rigid grid constraints and feature "
    "reordering to keep deep features geometrically stable and semantically "
    "consistent, together supporting adaptive region selection at shallow layers and "
    "stable feature extraction at deep layers. 2) Reproduced SOTA methods on three "
    "benchmarks (FGVC, HTA, VTAB-1k) and ran fair comparisons and result analyses, "
    "completing multiple ablation studies and significance analyses that validated "
    "each module's independent contribution and their synergy.")

# ------------------------------------------------------------------ honors
section("Honors and Awards")
for left, mid, right in [
    ("2024/12", "National Scholarship", "National Level"),
    ("2026/04", "National College Student Data Statistics and Analysis Competition",
     "National First Prize"),
    ("2026/06", "MathorCup Mathematical Application Challenge", "Provincial First Prize"),
    ("2025/10", "China Undergraduate Mathematical Contest in Modeling (CUMCM)",
     "Provincial Second Prize"),
]:
    tab_line(left, mid, right, mid_bold=False, after=P["honors_after"])

out = r"D:\AI\Agent\EaseBot\data\resume_preview\RaymondYang_Resume.docx"
doc.save(out)
print("saved", out)