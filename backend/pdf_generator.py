"""
BiasLens PDF Generator
Creates Bias Receipt PDFs using reportlab
"""

from io import BytesIO
from datetime import datetime
from typing import Dict, Any, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY


class BiasReceiptGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    # ✅ FIXED: all styles renamed to avoid conflict
    def _setup_custom_styles(self):
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=20,
            alignment=TA_CENTER
        ))

        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=30
        ))

        self.styles.add(ParagraphStyle(
            name='CustomSectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#333333'),
            spaceBefore=15,
            spaceAfter=10,
        ))

        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY
        ))

        self.styles.add(ParagraphStyle(
            name='CustomSmallText',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.grey
        ))

    # ---------------- MAIN GENERATOR ----------------

    def generate(
        self,
        candidate: Dict[str, Any],
        decision: Dict[str, Any],
        bias_score: int,
        bias_flags: List[str],
        counterfactuals: List[Dict[str, Any]],
        explanation: str
    ) -> bytes:

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=1 * inch,
            leftMargin=1 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch
        )

        elements = []

        elements += self._create_header()
        elements += self._create_candidate_section(candidate)
        elements += self._create_decision_section(decision)
        elements += self._create_bias_section(bias_score, bias_flags)
        elements += self._create_explanation_section(explanation)
        elements += self._create_counterfactual_section(counterfactuals)
        elements += self._create_footer()

        doc.build(elements)
        return buffer.getvalue()

    # ---------------- SECTIONS ----------------

    def _create_header(self):
        return [
            Paragraph("🔍 BiasLens", self.styles['CustomTitle']),
            Paragraph("AI Fairness Audit Receipt", self.styles['CustomSubtitle']),
            HRFlowable(width="100%", thickness=2, color=colors.HexColor('#667eea')),
            Spacer(1, 15)
        ]

    def _create_candidate_section(self, candidate):
        data = [
            ["Name:", candidate.get("name", "N/A")],
            ["Gender:", candidate.get("gender", "N/A").title()],
            ["Age:", str(candidate.get("age", "N/A"))],
            ["Education:", self._format_tier(candidate.get("collegetier", "N/A"))],
            ["Experience:", f"{candidate.get('experience', 'N/A')} years"],
            ["Role:", candidate.get("role", "N/A").replace("_", " ").title()],
            ["Skills:", ", ".join(candidate.get("skills", []))]
        ]

        table = Table(data, colWidths=[2 * inch, 4 * inch])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))

        return [
            Paragraph("📋 Candidate Snapshot", self.styles['CustomSectionHeader']),
            table,
            Spacer(1, 15)
        ]

    def _create_decision_section(self, decision):
        outcome = decision.get("outcome", "unknown").upper()
        score = decision.get("score", 0)
        confidence = decision.get("confidence", 0)

        data = [
            ["Outcome:", outcome],
            ["Score:", f"{score:.1f}/100"],
            ["Confidence:", f"{confidence:.1f}%"]
        ]

        table = Table(data, colWidths=[2 * inch, 4 * inch])

        return [
            Paragraph("🤖 AI Decision", self.styles['CustomSectionHeader']),
            table,
            Spacer(1, 15)
        ]

    def _create_bias_section(self, bias_score, bias_flags):
        if bias_score >= 70:
            level, color = "HIGH", "#F44336"
        elif bias_score >= 40:
            level, color = "MEDIUM", "#FFC107"
        else:
            level, color = "LOW", "#4CAF50"

        elements = [
            Paragraph("⚠️ Bias Analysis", self.styles['CustomSectionHeader']),
            Paragraph(
                f"<b>{bias_score}/100 ({level} BIAS)</b>",
                self.styles['CustomBodyText']
            ),
            Spacer(1, 10)
        ]

        for flag in bias_flags:
            elements.append(Paragraph(f"• {flag}", self.styles['CustomBodyText']))

        return elements + [Spacer(1, 15)]

    def _create_explanation_section(self, explanation):
        return [
            Paragraph("💡 Explanation", self.styles['CustomSectionHeader']),
            Paragraph(explanation, self.styles['CustomBodyText']),
            Spacer(1, 15)
        ]

    def _create_counterfactual_section(self, counterfactuals):
        if not counterfactuals:
            return []

        data = [["Attribute", "Original", "Modified", "Outcome", "Changed"]]

        for cf in counterfactuals:
            data.append([
                cf.get("attribute", ""),
                str(cf.get("original", "")),
                str(cf.get("modified", "")),
                cf.get("newoutcome", ""),
                "Yes" if cf.get("outcomechanged") else "No"
            ])

        table = Table(data)

        return [
            Paragraph("🔄 Counterfactual Analysis", self.styles['CustomSectionHeader']),
            table,
            Spacer(1, 15)
        ]

    def _create_footer(self):
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        return [
            HRFlowable(width="100%", thickness=1, color=colors.grey),
            Paragraph(
                f"<font size=8 color=grey>Generated at {timestamp}</font>",
                self.styles['CustomSmallText']
            )
        ]

    def _format_tier(self, tier):
        return {
            "tier1": "Tier 1",
            "tier2": "Tier 2",
            "tier3": "Tier 3"
        }.get(tier, tier)