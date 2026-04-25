from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.models.report import Report
from app.services.storage import LocalStorage


def _table(title: str, rows: list[dict], columns: list[str]) -> list:
    styles = getSampleStyleSheet()
    elements: list = [Paragraph(title, styles["Heading2"])]
    if not rows:
        elements.append(Paragraph("No records for this section.", styles["BodyText"]))
        elements.append(Spacer(1, 10))
        return elements

    data = [columns] + [[str(row.get(column, "")) for column in columns] for row in rows[:20]]
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    elements.extend([table, Spacer(1, 12)])
    return elements


def generate_pdf_report(db: Session, *, user_id: str, upload_id: str, payload: dict) -> Report:
    report_id = str(uuid4())
    storage = LocalStorage()
    path = storage.report_path(user_id, report_id)

    doc = SimpleDocTemplate(str(path), pagesize=A4, title="PHARMAFLOW AI Report")
    styles = getSampleStyleSheet()
    elements: list = [
        Paragraph("PHARMAFLOW AI Pharmacy Analytics Report", styles["Title"]),
        Paragraph(f"Upload ID: {upload_id}", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph(f"Summary: {payload.get('summary', {})}", styles["BodyText"]),
        Spacer(1, 12),
    ]
    elements.extend(
        _table(
            "Reorder Recommendations",
            payload.get("reorder_recommendations", []),
            ["medicine_name", "current_stock", "avg_daily_sales", "days_left", "reorder_now", "suggested_reorder_quantity"],
        )
    )
    elements.extend(
        _table(
            "Expiry Risks",
            payload.get("expiry_risks", []),
            ["medicine_name", "expiry_date", "days_to_expiry", "current_stock", "unsold_units_at_risk", "risk_level"],
        )
    )
    elements.extend(
        _table(
            "Demand Forecast",
            payload.get("demand_forecast", []),
            ["medicine_name", "horizon_days", "predicted_quantity", "date"],
        )
    )
    doc.build(elements)

    report = Report(
        id=report_id,
        upload_id=upload_id,
        user_id=user_id,
        title="Pharmacy Analytics Report",
        storage_path=str(path),
        payload=payload,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
