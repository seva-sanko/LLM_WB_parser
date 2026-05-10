import io
import os
import urllib.request
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image,
    Table, TableStyle, HRFlowable,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from analytics.aggregator import AggregatedStats
from parsers.wildberries import ProductInfo
from reporting.charts import sentiment_pie, problems_bar, praises_bar, sentiment_trend

_FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
_DEJAVU = {
    "DejaVuSans.ttf": "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans.ttf",
    "DejaVuSans-Bold.ttf": "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans-Bold.ttf",
}


def _register_fonts() -> tuple[str, str]:
    os.makedirs(_FONTS_DIR, exist_ok=True)
    for fname, url in _DEJAVU.items():
        fpath = os.path.join(_FONTS_DIR, fname)
        if not os.path.exists(fpath):
            print(f"  Загрузка шрифта {fname}...")
            urllib.request.urlretrieve(url, fpath)
    try:
        pdfmetrics.registerFont(TTFont("DejaVu", os.path.join(_FONTS_DIR, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", os.path.join(_FONTS_DIR, "DejaVuSans-Bold.ttf")))
        return "DejaVu", "DejaVu-Bold"
    except Exception:
        return "Helvetica", "Helvetica-Bold"


_SECTION_MARKERS = (
    "EXECUTIVE SUMMARY", "ГЛУБОКИЙ АНАЛИЗ", "АНАЛИЗ ПРЕИМУЩЕСТВ",
    "КОНКУРЕНТНАЯ СТРАТЕГИЯ", "КРАСНЫЕ ФЛАГИ",
)


def _is_header(line: str) -> bool:
    upper = line.upper()
    if any(m in upper for m in _SECTION_MARKERS):
        return True
    return len(line) < 80 and line[:1].isdigit() and ". " in line[:5]


def _render_insights(story, text: str, h2, body, bullet):
    buffer: list[str] = []

    def flush():
        if buffer:
            story.append(Paragraph(" ".join(buffer), body))
            buffer.clear()

    for line in text.splitlines():
        line = line.rstrip()
        if not line:
            flush()
            continue
        if _is_header(line):
            flush()
            story.append(Spacer(1, 3 * mm))
            story.append(Paragraph(line, h2))
        elif line.startswith(("- ", "• ", "* ")):
            flush()
            story.append(Paragraph(f"• {line[2:]}", bullet))
        else:
            buffer.append(line)

    flush()


def build_pdf(
    product_info: ProductInfo,
    stats: AggregatedStats,
    insights_text: str,
    output_path: str,
):
    fn, fb = _register_fonts()

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        rightMargin=20 * mm, leftMargin=20 * mm,
        topMargin=20 * mm, bottomMargin=20 * mm,
    )

    h1 = ParagraphStyle("h1", fontName=fb, fontSize=18, spaceAfter=4,
                        textColor=colors.HexColor("#1a1a2e"))
    h2 = ParagraphStyle("h2", fontName=fb, fontSize=13, spaceAfter=3,
                        textColor=colors.HexColor("#16213e"))
    body = ParagraphStyle("body", fontName=fn, fontSize=10, leading=15, spaceAfter=4)
    bullet = ParagraphStyle("bullet", fontName=fn, fontSize=10, leading=14,
                            leftIndent=10, spaceAfter=3)
    meta = ParagraphStyle("meta", fontName=fn, fontSize=9,
                          textColor=colors.HexColor("#666666"), spaceAfter=6)

    story = []

    story.append(Paragraph("Аналитический отчёт по отзывам", h1))
    story.append(Paragraph(product_info.name,
                           ParagraphStyle("pname", fontName=fb, fontSize=14, spaceAfter=2)))
    story.append(Paragraph(
        f"Категория: {product_info.category}  |  "
        f"Рейтинг: {product_info.avg_rating}  |  "
        f"Отзывов проанализировано: {stats.total_reviews}  |  "
        f"Дата: {datetime.now().strftime('%d.%m.%Y')}",
        meta,
    ))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#cccccc"), spaceAfter=6))

    pie = sentiment_pie(stats)
    trend = sentiment_trend(stats)
    if pie and trend:
        row = [
            Image(io.BytesIO(pie), width=70 * mm, height=56 * mm),
            Image(io.BytesIO(trend), width=95 * mm, height=45 * mm),
        ]
        t = Table([row], colWidths=[75 * mm, 100 * mm])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(t)
        story.append(Spacer(1, 4 * mm))

    _render_insights(story, insights_text, h2, body, bullet)

    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#cccccc"), spaceBefore=8, spaceAfter=4))
    story.append(Paragraph("Статистика упоминаний", h2))

    pb = problems_bar(stats)
    prb = praises_bar(stats)
    if pb and prb:
        row = [
            Image(io.BytesIO(pb), width=85 * mm, height=50 * mm),
            Image(io.BytesIO(prb), width=85 * mm, height=50 * mm),
        ]
        t = Table([row], colWidths=[90 * mm, 90 * mm])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(t)

    doc.build(story)
