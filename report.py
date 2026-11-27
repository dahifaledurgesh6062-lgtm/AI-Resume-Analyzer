from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.utils import simpleSplit
from xml.sax.saxutils import escape


def make_pdf_report(analysis):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(595, 842), rightMargin=44, leftMargin=44, topMargin=44, bottomMargin=44)
    styles = getSampleStyleSheet()
    styles['Title'].alignment = TA_CENTER
    story = [Paragraph('Smart AI Resume Analysis', styles['Title']), Spacer(1, 12),
             Paragraph('Scores are AI estimates, not official ATS or hiring decisions.', styles['Italic']), Spacer(1, 14)]
    def add(title, value):
        story.append(Paragraph(escape(title), styles['Heading2']))
        items = value if isinstance(value, list) else [value]
        for item in items:
            if isinstance(item, dict):
                item = ' | '.join(f'{k}: {v}' for k, v in item.items())
            story.append(Paragraph(escape(str(item)), styles['BodyText']))
            story.append(Spacer(1, 5))
    for key, value in analysis.items():
        if key == 'roadmap' and isinstance(value, dict):
            for stage, tasks in value.items():
                add(stage.replace('_', ' ').title(), tasks)
        else:
            add(key.replace('_', ' ').title(), value)
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
