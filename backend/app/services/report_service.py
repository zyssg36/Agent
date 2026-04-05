from pathlib import Path

from app.core.config import get_settings
from app.schemas.analysis import AnalysisResponse


def export_markdown(report: AnalysisResponse) -> Path:
    settings = get_settings()
    file_path = Path(settings.report_export_dir) / f"{report.request_id}.md"
    lines = [
        f"# Analysis Report {report.request_id}",
        "",
        f"- Status: {report.status}",
        f"- Recommendation: {report.recommendation}",
        f"- Generated At: {report.generated_at.isoformat()}",
        "",
        "## Summary",
        report.summary,
        "",
        "## Question Profile",
        f"- Intent: {report.question_profile.intent}",
        f"- Horizon: {report.question_profile.horizon}",
        f"- Market Scope: {report.question_profile.market_scope}",
        f"- Style: {report.question_profile.style}",
        "",
        "## Model Routes",
        *[
            f"- {item.role}: {item.provider}/{item.model} ({item.reasoning_depth}) - {item.rationale}"
            for item in report.model_routes
        ],
        "",
        "## Risks",
        *[f"- {risk}" for risk in report.risks],
        "",
        "## Symbol Analyses",
        *[
            "\n".join(
                [
                    f"### {item.symbol}",
                    f"- Recommendation: {item.recommendation}",
                    f"- Confidence: {item.confidence}",
                    f"- Data Quality: {item.data_quality}",
                    f"- Execution Plan: {item.execution_plan.action}, target {item.execution_plan.target_position}",
                ]
            )
            for item in report.symbol_analyses
        ],
        "",
        "## Agent Outputs",
        *[
            f"- {item.agent}: {item.conclusion} (confidence={item.confidence})"
            for item in report.agent_outputs
        ],
    ]
    file_path.write_text("\n".join(lines), encoding="utf-8")
    return file_path
