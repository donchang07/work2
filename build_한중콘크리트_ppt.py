from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.ns import qn
from lxml import etree
import sys

NAVY = RGBColor(0x1F, 0x2A, 0x44)
ACC = RGBColor(0x25, 0x63, 0xEB)
DEEP = RGBColor(0x38, 0x4D, 0x81)
LIGHT = RGBColor(0xEE, 0xF2, 0xF6)
WARN = RGBColor(0xB4, 0x53, 0x09)
GRAY = RGBColor(0x8A, 0x93, 0xA6)
LINEGRAY = RGBColor(0xC9, 0xD1, 0xDC)
BAR = RGBColor(0x1E, 0x3A, 0x8A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0, 0, 0)
F = "Pretendard"
CODE = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW = 13.333


def set_font(run, name, size, bold=False, color=NAVY):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", name)


def tb(slide, x, y, w, h, paras, size=14, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
       font=F, anchor=MSO_ANCHOR.TOP, spacing=None, margin=0.05):
    """paras: str | list of (str|list of runs). run = (text, {opts})"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    if isinstance(paras, str):
        paras = paras.split("\n")
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing:
            para.space_after = Pt(spacing)
        runs = p if isinstance(p, list) else [(p, {})]
        for text, o in runs:
            r = para.add_run()
            r.text = text
            set_font(r, o.get("font", font), o.get("size", size), o.get("bold", bold), o.get("color", color))
    return box


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(lw)
    st_ = s._element.find(qn("p:style"))
    if st_ is not None:
        s._element.remove(st_)
    return s


def box_text(s, paras, size=14, bold=False, color=NAVY, align=PP_ALIGN.CENTER):
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for side in ("left", "right"):
        setattr(tf, f"margin_{side}", Inches(0.08))
    for side in ("top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(0.04))
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        runs = p if isinstance(p, list) else [(p, {})]
        for text, o in runs:
            r = para.add_run(); r.text = text
            set_font(r, F, o.get("size", size), o.get("bold", bold), o.get("color", color))


def arrow(slide, x1, y1, x2, y2, color=DEEP, w=1.5, dash=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    if dash:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if head:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle")
    return c


def send_to_back(slide, shape):
    tree = slide.shapes._spTree
    tree.remove(shape._element)
    tree.insert(2, shape._element)


def master(slide):
    """템플릿 마스터 장식 재현(원본 template.pptx 미동봉)."""
    rect(slide, 0, 0, 0.18, 7.5, fill=BAR)
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.4), Inches(0.95), Inches(12.95), Inches(0.95))
    ln.line.color.rgb = BLACK; ln.line.width = Pt(0.75)
    ln2 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.4), Inches(0.3), Inches(0.4), Inches(7.2))
    ln2.line.color.rgb = BLACK; ln2.line.width = Pt(0.75)
    g = rect(slide, 0.18, 7.32, SW - 0.18, 0.18)
    g.fill.gradient(); g.fill.gradient_angle = 0
    st = g.fill.gradient_stops
    st[0].color.rgb = BAR; st[0].position = 0
    st[1].color.rgb = WHITE; st[1].position = 1.0
    t = rect(slide, SW - 0.55, 0, 0.55, 0.55, fill=BAR, shape=MSO_SHAPE.RIGHT_TRIANGLE)
    t.rotation = 180
    # slide number field
    box = slide.shapes.add_textbox(Inches(12.35), Inches(7.0), Inches(0.6), Inches(0.28))
    p = box.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    fld = etree.SubElement(p._p, qn("a:fld"))
    fld.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}"); fld.set("type", "slidenum")
    rPr = etree.SubElement(fld, qn("a:rPr")); rPr.set("lang", "ko-KR"); rPr.set("sz", "1000")
    sf = etree.SubElement(rPr, qn("a:solidFill")); c = etree.SubElement(sf, qn("a:srgbClr")); c.set("val", "8A93A6")
    for tag in ("a:latin", "a:ea"):
        e = etree.SubElement(rPr, qn(tag)); e.set("typeface", F)
    tt = etree.SubElement(fld, qn("a:t")); tt.text = "‹#›"


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def content(title, claim, desc, note="", source=None):
    s = prs.slides.add_slide(BLANK)
    master(s)
    tb(s, 1.2, 0.22, 10.9, 0.5, title, size=24, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    csize = 19 if len(claim) <= 46 else 17
    tb(s, 0.9, 1.30, 11.6, 0.48, claim, size=csize, bold=True, color=ACC, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 0.9, 1.80, 11.6, 0.40, desc, size=13, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    l = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches((SW - 5) / 2), Inches(2.38), Inches((SW + 5) / 2), Inches(2.38))
    l.line.color.rgb = LINEGRAY; l.line.width = Pt(2)
    if source:
        sb = tb(s, 0.65, 7.02, 9.0, 0.22, "출처: " + source, size=10, color=GRAY, margin=0)
        sb.name = "SRC"
    if note:
        notes(s, note)
    CONTENT.append((s, len(s.shapes._spTree), bool(source)))
    return s


def table(slide, x, y, w, rows, colw, rowh=0.40, size=14, header=True, first_bold=False, hdr_fill=DEEP):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr))
    t = gt.table
    tblPr = t._tbl.tblPr
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid
    for j, cw in enumerate(colw):
        t.columns[j].width = Inches(cw)
    for i in range(nr):
        t.rows[i].height = Inches(rowh)
        for j in range(nc):
            cell = t.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            is_h = header and i == 0
            cell.fill.solid()
            cell.fill.fore_color.rgb = hdr_fill if is_h else (LIGHT if (first_bold and j == 0) else WHITE)
            val = rows[i][j]
            runs = val if isinstance(val, list) else [(val, {})]
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if is_h else PP_ALIGN.LEFT
            for text, o in runs:
                r = p.add_run(); r.text = text
                set_font(r, o.get("font", F), o.get("size", size),
                         o.get("bold", is_h or (first_bold and j == 0)),
                         o.get("color", WHITE if is_h else NAVY))
            # borders
            tcPr = cell._tc.get_or_add_tcPr()
            for b in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                ln = etree.SubElement(tcPr, qn(b)); ln.set("w", "9525")
                sf = etree.SubElement(ln, qn("a:solidFill")); c = etree.SubElement(sf, qn("a:srgbClr")); c.set("val", "C9D1DC")
            # move borders before fill per schema: lnX must precede solidFill
            fills = [e for e in tcPr if e.tag in (qn("a:solidFill"),)]
            for f_ in fills:
                tcPr.remove(f_); tcPr.append(f_)
    return gt


def code(slide, x, y, w, h, text, size=14):
    lines = text.strip("\n").split("\n")
    paras = []
    for ln in lines:
        if ln.strip().startswith("//"):
            paras.append([(ln, {"color": GRAY, "font": CODE})])
        else:
            paras.append([(ln, {"font": CODE})])
    b = tb(slide, x, y, w, h, paras, size=size, font=CODE)
    bar = rect(slide, x - 0.12, y + 0.02, 0.05, h - 0.04, fill=ACC)
    return b


CONTENT = []
PARTS = ["현장소장의 암묵지 분해", "온톨로지 설계와 그래프", "그래프 DB(Neo4j) 적재", "그래프 활용", "타설 후 천막을 치는 이유"]


def divider(n):
    s = prs.slides.add_slide(BLANK)
    master(s)
    tb(s, 1.2, 2.75, 6.0, 0.45, f"Part {n}", size=20, bold=True, color=ACC)
    tb(s, 1.2, 3.25, 6.3, 1.2, PARTS[n - 1], size=36, bold=True)
    l = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(8.2), Inches(2.4), Inches(8.2), Inches(5.1))
    l.line.color.rgb = LINEGRAY; l.line.width = Pt(1.5)
    paras = []
    for i, p in enumerate(PARTS, 1):
        cur = i == n
        paras.append([(f"Part {i}   {p}", {"bold": cur, "color": ACC if cur else GRAY})])
    tb(s, 8.5, 2.55, 4.3, 2.5, paras, size=13, spacing=10)
    return s


# ---------------- 1. Cover ----------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 0.18, 7.5, fill=BAR)
g = rect(s, 0.18, 7.32, SW - 0.18, 0.18); g.fill.gradient(); g.fill.gradient_angle = 0
st = g.fill.gradient_stops; st[0].color.rgb = BAR; st[1].color.rgb = WHITE
tb(s, 1.2, 2.2, 11.0, 0.5, "현장 지식 그래프 실습", size=20, bold=True, color=ACC)
tb(s, 1.2, 2.75, 11.0, 1.0, "현장소장의 암묵지를 지식 그래프로", size=40, bold=True)
tb(s, 1.2, 3.75, 11.0, 0.5, "한중 콘크리트 양생 노하우 → 온톨로지 → Neo4j → GraphRAG", size=20, color=DEEP)
l = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(1.25), Inches(4.6), Inches(6.0), Inches(4.6))
l.line.color.rgb = BLACK; l.line.width = Pt(0.75)
tb(s, 1.2, 4.8, 11.0, 0.9, ["Dong In Chang / 장동인", "KAIST 김재철AI대학원 책임교수 / AIBB LAB 대표"], size=16, spacing=4)

# ---------------- 2. Profile ----------------
s = prs.slides.add_slide(BLANK)
master(s)
tb(s, 1.2, 0.22, 10.9, 0.5, "발표자 소개", size=24, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 1.2, 2.9, 10.9, 1.6, [[("Dong In Chang / 장동인", {"size": 28, "bold": True})],
                            [("KAIST 김재철AI대학원 책임교수", {"size": 18})],
                            [("AIBB LAB 대표", {"size": 18})]], align=PP_ALIGN.CENTER, spacing=8)

# ---------------- 3. TOC ----------------
s = prs.slides.add_slide(BLANK)
master(s)
tb(s, 1.2, 0.22, 10.9, 0.5, "목차", size=24, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
y0 = 1.75
for i, p in enumerate(PARTS, 1):
    y = y0 + (i - 1) * 0.95
    c = rect(s, 3.6, y, 0.7, 0.7, fill=DEEP, shape=MSO_SHAPE.OVAL)
    box_text(c, [f"{i}"], size=18, bold=True, color=WHITE)
    tb(s, 4.55, y, 6.0, 0.7, [[(f"Part {i}  ", {"color": ACC, "bold": True}), (p, {"bold": True})]], size=20, anchor=MSO_ANCHOR.MIDDLE)

# ---------------- 4. Terms ----------------
s = content("용어 정리", "실습에 쓰는 아홉 가지 용어입니다",
            "건설 용어 네 가지와 지식 그래프 용어 다섯 가지를 먼저 정의합니다",
            "건설 쪽 용어(한중 콘크리트, 수화, 초기 동해)와 데이터 쪽 용어(온톨로지, 그래프 DB, Cypher, GraphRAG)를 먼저 맞춥니다.",
            source="KCS 14 20 40 한중 콘크리트(국토교통부), Neo4j 문서")
rows = [["용어", "뜻"],
        ["암묵지", "경험으로 몸에 밴 지식. 문서로 정리되지 않은 현장의 판단 기준"],
        ["한중 콘크리트", "일평균기온 4℃ 이하 등 동결 우려가 있는 기간에 타설·관리하는 콘크리트"],
        ["수화 · 수화열", "시멘트와 물의 화학반응(굳는 과정)과 그때 나오는 열"],
        ["초기 동해", "굳기 전 콘크리트 속 물이 얼어 내부 조직이 손상되는 현상"],
        ["온톨로지", "개념의 종류(클래스)와 개념 사이 관계를 정의한 지식 구조"],
        ["노드 · 관계", "그래프의 점(개념 인스턴스)과 선(연결). 관계에도 속성을 둘 수 있음"],
        ["그래프 DB (Neo4j)", "노드와 관계를 그대로 저장·탐색하는 데이터베이스"],
        ["Cypher", "Neo4j의 질의 언어. (a)-[:관계]->(b) 형태로 경로를 표현"],
        ["GraphRAG", "그래프에서 찾은 경로·근거를 LLM에 넘겨 답변을 만드는 방식"]]
table(s, 1.17, 2.62, 11.0, rows, [2.6, 8.4], rowh=0.40, first_bold=True)

# ---------------- Part 1 ----------------
divider(1)

s = content("현장소장의 암묵지", "여섯 문장에 조건·작업·수단·위험·결과가 함께 들어 있습니다",
            "매뉴얼에는 '무엇을'만 남지만, 소장의 말에는 '왜'가 같이 있습니다",
            "인터뷰 원문 그대로입니다. 바람이 통해서 먼저 언다, 놓치면 재시공 — 이 '왜'가 온톨로지에서 관계로 남아야 합니다.",
            source="현장소장 인터뷰")
quotes = ["일평균 기온이 4도 아래로 내려가면 한중 콘크리트로 관리합니다.",
          "타설 전에 열풍기를 돌려 거푸집과 철근을 데워 둡니다.",
          "타설 뒤에는 천막을 치고 보온 양생을 합니다.",
          "지하층 슬래브 가장자리는 바람이 통해서 먼저 얼기 때문에 천막을 이중으로 칩니다.",
          "타설은 기온이 오르는 오전 10시 이후에 시작합니다.",
          "이걸 놓치면 초기 동해가 생겨 강도가 안 나오고 재시공을 하게 됩니다."]
tags = ["조건", "선행 작업", "후속 작업", "위치별 강화", "시간 제약", "위험·결과"]
for i, (q, t) in enumerate(zip(quotes, tags)):
    y = 2.75 + i * 0.62
    c = rect(s, 1.6, y, 1.6, 0.46, fill=WARN if i == 5 else DEEP, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(c, [t], size=14, bold=True, color=WHITE)
    tb(s, 3.4, y, 8.4, 0.46, f"“{q}”", size=16, anchor=MSO_ANCHOR.MIDDLE)

s = content("지식 단위로 분해", "문장마다 지식 유형과 핵심 요소를 뽑아냅니다",
            "규칙·선행 작업·후속 작업·예외 규칙·시간 제약·인과 사슬의 여섯 유형입니다",
            "같은 문장도 유형을 붙이면 나중에 클래스와 관계로 옮기기 쉬워집니다.")
rows = [["원문 요약", "지식 유형", "핵심 요소"],
        ["4도 아래면 한중 콘크리트로 관리", "규칙 (조건 → 판정)", "일평균기온 < 4℃ → 한중 콘크리트 관리"],
        ["타설 전 열풍기로 거푸집·철근 가열", "선행 작업", "작업: 사전 가열 / 장비: 열풍기 / 대상: 거푸집·철근"],
        ["타설 뒤 천막 치고 보온 양생", "후속 작업", "작업: 보온 양생 / 자재: 천막"],
        ["슬래브 가장자리는 천막 이중", "예외 규칙 (위치별 강화)", "위치: 지하층 슬래브 가장자리 / 이유: 바람 → 먼저 동결"],
        ["타설은 오전 10시 이후", "시간 제약", "시작 시각 ≥ 10:00 / 이유: 기온 상승"],
        ["놓치면 초기 동해 → 강도 미달 → 재시공", "위험의 인과 사슬", "위험 → 결과 → 비용"]]
table(s, 0.92, 2.85, 11.5, rows, [3.6, 2.7, 5.2], rowh=0.52)

# ---------------- Part 2 ----------------
divider(2)

s = content("클래스: 개념의 종류", "아홉 개 클래스로 현장 지식을 담습니다",
            "조건과 작업, 장비·위치, 제약, 위험과 결과, 그리고 지식의 출처까지 구분합니다",
            "Source 클래스를 두는 이유: 누가 언제 말한 지식인지 남겨야 나중에 기준(KCS)과 대조할 수 있습니다.")
rows = [["클래스", "뜻", "이 사례의 인스턴스"],
        ["Condition", "판단을 일으키는 환경 조건", "일평균기온 4℃ 미만"],
        ["ManagementMode", "관리 방식", "한중 콘크리트 관리"],
        ["Activity", "작업", "사전 가열, 콘크리트 타설, 보온 양생, 천막 이중 설치"],
        ["Equipment / Material", "장비 · 자재", "열풍기, 천막"],
        ["Element / Location", "대상 부재 · 위치", "거푸집, 철근, 지하층 슬래브 가장자리"],
        ["Constraint", "수치 · 시간 제약", "타설 시작 10:00 이후"],
        ["Risk", "막아야 할 위험", "초기 동해"],
        ["Consequence", "위험이 낳는 결과", "강도 미발현, 재시공"],
        ["Source", "지식 출처", "현장소장 인터뷰(일자)"]]
table(s, 1.17, 2.62, 11.0, rows, [2.9, 3.0, 5.1], rowh=0.40, first_bold=True)

s = content("관계: 개념 사이의 연결", "관계마다 reason 속성을 붙여 '왜'를 남깁니다",
            "reason이 없으면 그래프는 체크리스트에 그치고, 있으면 '왜?'에 직접 답할 수 있습니다",
            "REASON은 별도 관계가 아니라 관계의 속성입니다. SOURCED_FROM으로 모든 규칙을 출처에 연결합니다.")
rows = [["관계", "의미", "예시"],
        ["TRIGGERS", "조건이 관리 방식을 발동", "기온 < 4℃ → 한중 관리"],
        ["REQUIRES", "관리 방식·위치가 작업을 요구", "한중 관리 → 사전 가열"],
        ["PRECEDES", "작업 순서", "사전 가열 → 타설 → 보온 양생"],
        ["USES / TARGETS", "작업이 쓰는 장비·자재 / 작업 대상", "보온 양생 → 천막 / 사전 가열 → 철근"],
        ["HAS_CONSTRAINT", "작업에 걸린 제약", "타설 → 10시 이후"],
        ["PREVENTS", "작업이 위험을 막음", "보온 양생 → 초기 동해"],
        ["INCREASES_RISK", "위치·조건이 위험을 키움", "슬래브 가장자리 → 초기 동해"],
        ["CAUSES", "인과", "초기 동해 → 강도 미발현 → 재시공"],
        [[("reason", {"font": CODE, "bold": True})], "관계의 이유(속성)", "“바람이 통해 먼저 언다”"]]
table(s, 1.17, 2.62, 11.0, rows, [2.7, 3.9, 4.4], rowh=0.40, first_bold=True)

# ---- graph diagram ----
s = content("지식 그래프", "네 가지 작업과 제약이 모두 '초기 동해' 하나로 모입니다",
            "소장의 여섯 문장은 초기 동해를 막기 위한 수단들로 연결됩니다",
            "왼쪽에서 오른쪽으로 읽습니다. 조건 → 관리 방식 → 작업 → 위험 → 결과. 가장자리 위치는 위험을 키우기 때문에 천막 이중 설치를 따로 요구합니다.")
B = {}
B["C1"] = (0.75, 3.0, 1.6, 0.75)
B["L1"] = (0.75, 5.29, 1.6, 0.75)
B["M"] = (3.05, 3.0, 1.55, 0.75)
B["A1"] = (5.1, 2.80, 2.4, 0.62)
B["A2"] = (5.1, 3.55, 2.4, 0.62)
B["A3"] = (5.1, 4.30, 2.4, 0.62)
B["A4"] = (5.1, 5.35, 2.4, 0.62)
B["R"] = (8.05, 3.9, 1.5, 0.75)
B["X1"] = (9.95, 3.9, 1.2, 0.75)
B["X2"] = (11.55, 3.9, 1.2, 0.75)
def L(k): x, y, w, h = B[k]; return (x, y + h / 2)
def Rt(k): x, y, w, h = B[k]; return (x + w, y + h / 2)
edges = [("C1", "M"), ("M", "A1"), ("M", "A2"), ("M", "A3"), ("L1", "A4"),
         ("A1", "R"), ("A2", "R"), ("A3", "R"), ("A4", "R"), ("R", "X1"), ("X1", "X2")]
for a, b in edges:
    x1, y1 = Rt(a); x2, y2 = L(b)
    if b == "R":
        y2 = {"A1": 4.10, "A2": 4.20, "A3": 4.35, "A4": 4.50}[a]
    arrow(s, x1, y1, x2, y2, color=WARN if a in ("R", "X1") else DEEP)
# edge labels
lab = lambda x, y, w, t: tb(s, x, y, w, 0.24, t, size=10, color=GRAY, align=PP_ALIGN.CENTER, margin=0)
lab(2.35, 3.08, 0.7, "TRIGGERS")
lab(3.05, 3.8, 1.55, "REQUIRES")
lab(2.6, 5.36, 2.3, "REQUIRES · 바람 노출 → 먼저 언다")
lab(7.55, 2.72, 0.9, "PREVENTS")
lab(9.4, 3.62, 0.7, "CAUSES")
lab(11.0, 3.62, 0.7, "CAUSES")
# boxes
def node(k, kind, title, sub=None, fill=LIGHT, line=DEEP, color=NAVY):
    x, y, w, h = B[k]
    r_ = rect(s, x, y, w, h, fill=fill, line=line, lw=1.25, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    paras = [[(kind, {"size": 10, "color": GRAY})], [(title, {"size": 14, "bold": True, "color": color})]]
    if sub:
        paras = [[(title, {"size": 14, "bold": True, "color": color})], [(sub, {"size": 11, "color": DEEP})]]
    box_text(r_, paras)
node("C1", "조건", "일평균기온 4℃ 미만")
node("L1", "위치", "지하층 슬래브 가장자리")
node("M", "관리방식", "한중 콘크리트 관리")
node("A1", "", "사전 가열", "열풍기 → 거푸집 · 철근")
node("A2", "", "콘크리트 타설", "제약: 시작 10:00 이후")
node("A3", "", "보온 양생", "자재: 천막")
node("A4", "", "천막 이중 설치", "자재: 천막")
node("R", "위험", "초기 동해", fill=WHITE, line=WARN, color=WARN)
node("X1", "결과", "강도 미발현", fill=WHITE, line=WARN)
node("X2", "결과", "재시공", fill=WHITE, line=WARN)
tb(s, 0.65, 6.25, 12.18, 0.32, "그림 1. 조건 → 관리 방식 → 작업 → 위험 → 결과로 이어지는 한중 콘크리트 지식 그래프", size=14, align=PP_ALIGN.CENTER)

# ---------------- Part 3 ----------------
divider(3)

s = content("Neo4j 적재 ① 노드 생성", "클래스는 레이블, 인스턴스는 노드, 수치는 속성으로 넣습니다",
            "조건과 제약은 param·op·value 속성으로 두어 나중에 예보값과 비교합니다",
            "op와 value를 속성으로 쪼개 두면 '내일 기온 1℃'처럼 실제 값을 넣어 규칙을 자동 판정할 수 있습니다. 전체 스크립트는 배포 자료에 있습니다.")
code(s, 1.4, 2.62, 10.8, 4.1, """// 조건 · 관리방식
CREATE (:Condition {id:'C-001', name:'일평균기온 4℃ 미만',
        param:'daily_avg_temp', op:'<', value:4})
CREATE (:ManagementMode {id:'M-001', name:'한중 콘크리트 관리'})
// 작업
CREATE (:Activity {id:'A-001', name:'사전 가열',   phase:'타설 전'})
CREATE (:Activity {id:'A-002', name:'콘크리트 타설', phase:'타설'})
CREATE (:Activity {id:'A-003', name:'보온 양생',   phase:'타설 후'})
CREATE (:Activity {id:'A-004', name:'천막 이중 설치', phase:'타설 후'})
// 장비 · 위치 · 제약 · 위험 · 결과
CREATE (:Material {id:'E-002', name:'천막'})
CREATE (:Location {id:'L-001', name:'지하층 슬래브 가장자리'})
CREATE (:Constraint {id:'K-001', param:'start_time', op:'>=', value:'10:00'})
CREATE (:Risk {id:'R-001', name:'초기 동해', severity:'High'})
CREATE (:Consequence {id:'X-002', name:'재시공', cost_impact:'High'})""", size=13)

s = content("Neo4j 적재 ② 관계 생성", "관계를 만들 때 reason 속성에 소장의 말을 그대로 넣습니다",
            "MATCH로 노드를 찾은 뒤 CREATE로 방향 있는 관계를 연결합니다",
            "reason 문자열이 GraphRAG 단계에서 답변의 근거 문장으로 그대로 쓰입니다.")
code(s, 1.4, 2.62, 10.8, 4.1, """MATCH (c:Condition {id:'C-001'}), (m:ManagementMode {id:'M-001'}),
      (a3:Activity {id:'A-003'}), (a4:Activity {id:'A-004'}),
      (l1:Location {id:'L-001'}), (r:Risk {id:'R-001'}),
      (x1:Consequence {id:'X-001'}), (x2:Consequence {id:'X-002'})
CREATE (c)-[:TRIGGERS]->(m)
CREATE (m)-[:REQUIRES]->(a3)
CREATE (l1)-[:INCREASES_RISK {reason:'바람이 통해 먼저 언다'}]->(r)
CREATE (l1)-[:REQUIRES {reason:'가장자리는 열 손실이 커서 보강'}]->(a4)
CREATE (a3)-[:PREVENTS {reason:'바람·찬 공기를 막고 수화열을 가둠'}]->(r)
CREATE (a4)-[:PREVENTS {reason:'바람 노출부의 열 손실 차단'}]->(r)
CREATE (r)-[:CAUSES {reason:'굳기 전 물이 얼면 조직 손상'}]->(x1)
CREATE (x1)-[:CAUSES]->(x2)""", size=13)

s = content("Neo4j 적재 ③ 실무 적재 방법", "현업은 엑셀 다섯 칸만 채우고, 적재는 LOAD CSV로 합니다",
            "규모와 단계에 따라 입력 방식과 중복 방지 방법을 달리합니다",
            "여러 소장의 지식을 모을 때는 엑셀 양식이 가장 현실적입니다. Source 노드에 KCS 조항을 넣으면 현장 경험과 기준을 같은 그래프에서 대조할 수 있습니다.")
rows = [["주체", "관계", "대상", "이유(reason)", "출처"],
        ["보온 양생", "PREVENTS", "초기 동해", "바람·찬 공기를 막고 수화열을 가둠", "소장 인터뷰"],
        ["지하층 슬래브 가장자리", "INCREASES_RISK", "초기 동해", "바람이 통해 먼저 언다", "소장 인터뷰"]]
table(s, 1.17, 2.7, 11.0, rows, [2.4, 1.9, 1.5, 3.5, 1.7], rowh=0.42)
tb(s, 1.17, 4.05, 11.0, 0.3, "표 1. 지식 수집용 엑셀 양식(한 행 = 관계 하나)", size=14, align=PP_ALIGN.CENTER)
cards = [("소규모 · 실습", "Cypher를 Neo4j Browser에 직접 붙여 넣기"),
         ("다수 현장 수집", "엑셀 5칸 → CSV 저장 → LOAD CSV 일괄 적재"),
         ("운영 단계", "CREATE 대신 MERGE, id에 유일 제약"),
         ("기준 연결", "Source 노드에 KCS 조항을 넣어 현장 지식과 대조")]
cw = 2.6; gap = 0.2; x0 = (SW - (4 * cw + 3 * gap)) / 2
for i, (h, b) in enumerate(cards):
    r_ = rect(s, x0 + i * (cw + gap), 4.65, cw, 1.6, fill=LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(h, {"bold": True, "size": 16, "color": DEEP})], [(b, {"size": 14})]])

# ---------------- Part 4 ----------------
divider(4)

s = content("활용 ① '왜?'에 답하기", "천막 → 작업 → 위험 → 결과로 이어지는 경로가 곧 답입니다",
            "PREVENTS와 CAUSES를 따라가며 각 관계의 reason을 함께 꺼냅니다",
            "질문 '천막을 왜 치는가'를 Cypher 경로 질의로 바꾼 예입니다. 결과에는 경로와 함께 reason 문장이 나옵니다.")
code(s, 0.95, 2.75, 6.2, 2.6, """// "천막을 왜 치는가?"
MATCH (m:Material {name:'천막'})
      <-[:USES]-(a:Activity)
MATCH path = (a)-[:PREVENTS]->(r:Risk)
             -[:CAUSES*1..3]->(x:Consequence)
RETURN a.name,
  [rel IN relationships(path) | rel.reason],
  [n IN nodes(path) | n.name]""", size=13)
rows = [["작업", "인과 경로"],
        ["보온 양생", "보온 양생 → 초기 동해 → 강도 미발현 → 재시공"],
        ["천막 이중 설치", "천막 이중 설치 → 초기 동해 → 강도 미발현 → 재시공"]]
table(s, 7.45, 2.95, 5.0, rows, [1.6, 3.4], rowh=0.62)
tb(s, 7.45, 4.95, 5.0, 0.3, "표 2. 질의 결과(예시)", size=14, align=PP_ALIGN.CENTER)
tb(s, 0.95, 5.6, 11.5, 0.6, [[("reason 예: ", {"bold": True}), ("“바람·찬 공기를 막고 수화열을 가둠” · “굳기 전 물이 얼면 조직 손상”", {})]], size=14, align=PP_ALIGN.CENTER)

s = content("활용 ② 오늘의 체크리스트 자동 생성", "기상 예보값을 넣으면 오늘 적용할 작업과 준비물이 나옵니다",
            "조건 노드의 value와 예보값을 비교해 발동된 관리 방식의 작업만 꺼냅니다",
            "예보 일평균기온 1℃를 넣은 예입니다. 조건 4℃ 미만에 걸리므로 한중 관리 작업이 출력됩니다.")
code(s, 0.95, 2.75, 6.0, 2.9, """WITH 1 AS forecast   // 내일 예보 1℃
MATCH (c:Condition {param:'daily_avg_temp'})
      -[:TRIGGERS]->(m)-[:REQUIRES]->(a)
WHERE forecast < c.value
OPTIONAL MATCH (a)-[:USES]->(eq)
OPTIONAL MATCH (a)-[:HAS_CONSTRAINT]->(k)
RETURN a.phase, a.name,
       collect(eq.name), k.name""", size=13)
rows = [["단계", "작업", "준비물", "제약"],
        ["타설 전", "사전 가열", "열풍기", "—"],
        ["타설", "콘크리트 타설", "—", "10시 이후"],
        ["타설 후", "보온 양생", "천막", "—"]]
table(s, 7.25, 2.95, 5.2, rows, [1.05, 1.65, 1.15, 1.35], rowh=0.55)
tb(s, 7.25, 5.25, 5.2, 0.3, "표 3. 예보 1℃일 때 출력(예시)", size=14, align=PP_ALIGN.CENTER)

s = content("활용 ③ 누락 감지와 지식 확장", "작업 계획에서 빠진 예방 작업을 그래프가 찾아냅니다",
            "지식이 쌓이면 같은 위험을 막는 다른 수단과 소장 간 기준 차이도 드러납니다",
            "오늘 계획에 사전 가열과 타설만 있다면, 초기 동해를 막는 보온 양생과 천막 이중 설치가 빠졌다고 알려 줍니다.")
code(s, 0.95, 2.75, 6.2, 1.9, """// 오늘 계획에 없는 예방 작업 찾기
MATCH (r:Risk)<-[:PREVENTS]-(a:Activity)
WHERE NOT a.name IN ['사전 가열','콘크리트 타설']
RETURN r.name AS 위험,
       collect(a.name) AS 빠진_예방작업""", size=13)
tb(s, 0.95, 4.85, 6.2, 0.6, [[("결과: ", {"bold": True}), ("초기 동해 — 보온 양생, 천막 이중 설치", {"color": WARN, "bold": True})]], size=14)
for i, (h, b) in enumerate([("같은 위험, 다른 수단", "다른 현장의 내한촉진제·전열 양생 같은 수단이 같은 '초기 동해' 노드에 연결됩니다"),
                            ("기준 충돌 발견", "'9시부터' vs '10시부터'처럼 소장마다 다른 기준이 같은 노드에서 드러나 표준화 대상이 됩니다")]):
    r_ = rect(s, 7.55, 2.75 + i * 1.6, 4.9, 1.4, fill=LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(h, {"bold": True, "size": 16, "color": DEEP})], [(b, {"size": 14})]])

s = content("활용 ④ GraphRAG", "LLM은 그래프에 등록된 경로와 reason만 근거로 답합니다",
            "질문에서 개체를 찾고, 그래프를 탐색하고, 그 경로를 문장으로 풀어 출처와 함께 답합니다",
            "문서 RAG와 달리 답변의 근거가 관계 경로로 남기 때문에, 어떤 지식으로 답했는지 추적할 수 있습니다.")
steps = [("① 질문", "“가장자리는 왜 천막을\n두 겹 쳐요?”"), ("② 개체 추출", "천막,\n지하층 슬래브 가장자리"),
         ("③ 그래프 탐색", "Cypher로 경로와\nreason 조회"), ("④ 답변 + 출처", "경로를 문장으로 설명\n출처: 소장 인터뷰")]
cw = 2.6; gap = 0.45; x0 = (SW - (4 * cw + 3 * gap)) / 2
for i, (h, b) in enumerate(steps):
    x = x0 + i * (cw + gap)
    if i < 3:
        arrow(s, x + cw, 3.65, x + cw + gap, 3.65)
for i, (h, b) in enumerate(steps):
    x = x0 + i * (cw + gap)
    r_ = rect(s, x, 2.85, cw, 1.6, fill=LIGHT, line=ACC if i == 2 else None, lw=1.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(h, {"bold": True, "size": 16, "color": DEEP})]] + [[(ln, {"size": 14})] for ln in b.split("\n")])
tb(s, 1.2, 4.85, 10.9, 1.2, [[("탐색 경로  ", {"bold": True, "color": DEEP}), ("지하층 슬래브 가장자리 → (INCREASES_RISK) → 초기 동해", {})],
                             [("reason  ", {"bold": True, "color": DEEP}), ("“바람이 통해 먼저 언다” → 천막 이중 설치가 바람 노출부의 열 손실을 차단", {})]],
   size=14, align=PP_ALIGN.CENTER, spacing=8)

# ---------------- Part 5 ----------------
divider(5)

s = content("초기 동해가 생기는 과정", "굳기 전 콘크리트 속 물이 얼면 조직이 깨지고 회복되지 않습니다",
            "수화가 멈추고, 물이 얼어 부피가 늘고, 강도가 나오지 않아 재시공으로 이어집니다",
            "물은 얼면 부피가 약 9% 늘어납니다. 아직 약한 내부 조직이 이 팽창에 밀려 손상되고, 날이 풀려도 회복되지 않습니다.")
steps = [("① 수화 반응", "시멘트와 물의 반응으로 굳음\n저온일수록 느려지고\n0℃ 근처에서 거의 멈춤"),
         ("② 물의 동결", "굳기 전 속의 물이 얼면\n부피가 약 9% 늘어남"),
         ("③ 조직 손상", "약한 내부 조직이 밀려 깨짐\n날이 풀려도 회복 안 됨"),
         ("④ 강도 미발현", "설계 강도가 나오지 않음\n→ 재시공")]
cw = 2.65; gap = 0.42; x0 = (SW - (4 * cw + 3 * gap)) / 2
for i in range(3):
    x = x0 + i * (cw + gap)
    arrow(s, x + cw, 4.15, x + cw + gap, 4.15, color=WARN if i >= 1 else DEEP)
for i, (h, b) in enumerate(steps):
    x = x0 + i * (cw + gap)
    warn = i >= 2
    r_ = rect(s, x, 3.0, cw, 2.3, fill=WHITE if warn else LIGHT, line=WARN if warn else None, lw=1.25, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(h, {"bold": True, "size": 16, "color": WARN if warn else DEEP})]] + [[(ln, {"size": 14})] for ln in b.split("\n")])

s = content("타설 후 천막의 세 가지 역할", "천막은 바람을 막고, 열을 가두고, 눈·비와 급격한 온도 변화를 막습니다",
            "목적은 하나입니다: 굳기 전 콘크리트 속 물이 얼지 않게 하는 것",
            "같은 기온이라도 바람이 불면 표면 열이 훨씬 빨리 빠집니다(대류 열손실). 천막 안 공간에 수화열과 열풍기 열이 머뭅니다.")
cards = [("바람 차단", "바람이 표면의 열을 빠르게 빼앗는 대류 열손실을 줄임"),
         ("열 가두기", "콘크리트의 수화열과 열풍기·난로의 열이 빠져나가지 않는 공간을 만듦"),
         ("눈·비·온도 급변 차단", "표면 수분의 동결, 표면과 내부의 온도 차로 인한 균열을 줄임")]
cw = 3.6; gap = 0.35; x0 = (SW - (3 * cw + 2 * gap)) / 2
for i, (h, b) in enumerate(cards):
    r_ = rect(s, x0 + i * (cw + gap), 3.0, cw, 2.1, fill=LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(f"{i+1}", {"bold": True, "size": 20, "color": ACC})], [(h, {"bold": True, "size": 18, "color": DEEP})], [(b, {"size": 14})]])
tb(s, 0.65, 5.5, 12.18, 0.5, [[("→ 결과적으로 ", {}), ("초기 동해 방지", {"bold": True, "color": ACC}), (" : 그래프의 보온 양생 -[PREVENTS]→ 초기 동해 관계", {})]], size=16, align=PP_ALIGN.CENTER)

s = content("소장의 노하우와 원리", "소장의 세 가지 노하우는 각각 가장 먼저 어는 지점을 막습니다",
            "바람 노출부, 차가운 접촉면, 타설 직후 저온 시간대가 그 지점입니다",
            "소장 말씀 하나하나가 열 손실이 가장 큰 곳을 겨냥합니다.")
rows = [["소장의 노하우", "숨은 원리"],
        ["가장자리는 천막 이중", "바람이 통하는 곳은 열 손실이 커서 가장 먼저 어는 지점이 됨 → 약한 고리 보강"],
        ["타설 전 열풍기로 거푸집·철근 가열", "차가운 철근·거푸집에 닿은 콘크리트가 접촉면부터 어는 것을 막음"],
        ["오전 10시 이후 타설", "타설 직후 가장 취약한 시간을 하루 중 따뜻한 시간대에 배치"]]
table(s, 1.17, 3.0, 11.0, rows, [3.7, 7.3], rowh=0.75, first_bold=True)

s = content("국가건설기준과 대조", "소장의 '4도' 기준은 KCS 14 20 40의 적용 조건과 일치합니다",
            "기준은 여기에 타설 후 24시간 최저기온 조건과 양생 온도·강도 목표를 더합니다",
            "KCS 14 20 40(한중 콘크리트): 일평균기온 4℃ 이하 또는 타설 후 24시간 동안 일최저기온 0℃ 이하가 예상되면 적용. 소요 압축강도 도달까지 콘크리트 온도 5℃ 이상 유지, 이후 2일간 0℃ 이상 유지. 초기 동해 방지 강도 5MPa.\n출처: 국토교통부 국가건설기준 KCS 14 20 40 (molit.go.kr 고시 원문), 검색일 2026-12-16",
            source="국가건설기준 KCS 14 20 40 한중 콘크리트(국토교통부), 2026-12-16 조회")
rows = [["항목", "현장소장", "KCS 14 20 40"],
        ["적용 조건", "일평균 기온 4도 아래", "일평균기온 4℃ 이하 또는 타설 후 24시간 일최저기온 0℃ 이하 예상"],
        ["양생 온도", "천막 보온 양생, 가장자리 이중", "소요 압축강도 도달까지 콘크리트 온도 5℃ 이상 유지, 이후 2일간 0℃ 이상"],
        ["보호 목표", "초기 동해 방지", "초기 동해 방지 강도 5MPa 확보"],
        ["타설 전 준비", "열풍기로 거푸집·철근 가열", "—"]]
table(s, 1.17, 2.9, 11.0, rows, [2.0, 3.6, 5.4], rowh=0.66, first_bold=True)

# ---------------- Conclusion ----------------
s = content("정리", "현장 암묵지는 '조건 → 작업 → 위험 → 결과' 그래프로 남길 수 있습니다",
            "관계의 reason이 '왜?'에 대한 답이 되고, 그래프 질의가 체크리스트와 누락 감지가 됩니다",
            "오늘 실습의 흐름: 문장 분해 → 클래스·관계 정의 → 그래프 → Neo4j 적재 → 질의·GraphRAG 활용.")
flow = ["암묵지\n6문장", "지식 단위\n분해", "온톨로지\n클래스·관계", "Neo4j\n적재", "질의 ·\nGraphRAG"]
cw = 1.95; gap = 0.45; x0 = (SW - (5 * cw + 4 * gap)) / 2
for i in range(4):
    x = x0 + i * (cw + gap)
    arrow(s, x + cw, 3.5, x + cw + gap, 3.5)
for i, t in enumerate(flow):
    x = x0 + i * (cw + gap)
    r_ = rect(s, x, 2.95, cw, 1.1, fill=DEEP if i == 4 else LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    box_text(r_, [[(ln, {"bold": True, "size": 15, "color": WHITE if i == 4 else DEEP})] for ln in t.split("\n")])
tb(s, 1.9, 4.5, 9.5, 1.8, [
    [("천막을 왜 치는가 → ", {"bold": True}), ("보온 양생 -[PREVENTS]→ 초기 동해 -[CAUSES]→ 강도 미발현 -[CAUSES]→ 재시공", {})],
    [("다음 단계 → ", {"bold": True}), ("다른 공종(서중 콘크리트, 고소 작업 등)과 다른 현장 소장의 지식을 같은 양식으로 수집", {})]],
   size=14, spacing=12)

# ---------------- Thank you ----------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 0.18, 7.5, fill=BAR)
g = rect(s, 0.18, 7.32, SW - 0.18, 0.18); g.fill.gradient(); g.fill.gradient_angle = 0
st = g.fill.gradient_stops; st[0].color.rgb = BAR; st[1].color.rgb = WHITE
tb(s, 0.65, 2.8, 12.0, 1.0, "Thank You", size=48, bold=True, align=PP_ALIGN.CENTER)
tb(s, 0.65, 4.0, 12.0, 0.8, ["Dong In Chang / 장동인", "KAIST 김재철AI대학원 책임교수 / AIBB LAB 대표"], size=16, align=PP_ALIGN.CENTER, spacing=4)

# 콘텐츠 묶음을 가용 영역 중앙으로 이동
for sl, start, has_src in CONTENT:
    els = [sh for sh in sl.shapes if sh.name != "SRC"]
    idx = {id(e._element): i for i, e in enumerate(sl.shapes)}
    tree = list(sl.shapes._spTree)
    grp = [sh for sh in sl.shapes if tree.index(sh._element) >= start - 0 and sh.name != "SRC"]
    # start counts spTree children (incl. nvGrpSpPr, grpSpPr); shapes added after header
    grp = [sh for sh in sl.shapes if tree.index(sh._element) >= start and sh.name != "SRC"]
    if not grp:
        continue
    x0 = min(sh.left for sh in grp); y0 = min(sh.top for sh in grp)
    x1 = max(sh.left + sh.width for sh in grp); y1 = max(sh.top + sh.height for sh in grp)
    top, bot = Inches(2.62), Inches(6.78 if has_src else 7.0)
    left, right = Inches(0.65), Inches(12.83)
    dy = int((top + bot) / 2 - (y0 + y1) / 2)
    dx = int((left + right) / 2 - (x0 + x1) / 2)
    for sh in grp:
        if sh.shape_type == 9 or sh.__class__.__name__ == "Connector":
            sh.begin_x += dx; sh.end_x += dx; sh.begin_y += dy; sh.end_y += dy
        else:
            sh.left += dx; sh.top += dy
    print(sl.slide_id, round(dx/914400,2), round(dy/914400,2))

out = sys.argv[1]
prs.save(out)
print("saved", out, len(prs.slides))
