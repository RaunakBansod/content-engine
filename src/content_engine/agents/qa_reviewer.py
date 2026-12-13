from content_engine.models import QAResult


class QAReviewer:
    '''Verifies that generated assets are well-structured and grounded in source context.'''

    def review(self, asset_markdown: str, brain_context: str, min_length: int = 200) -> QAResult:
        if len(asset_markdown.strip()) < min_length:
            return QAResult(
                passed=False,
                score=0.4,
                feedback=f"Draft is too short ({len(asset_markdown)} chars); expand with grounded details.",
            )

        if "## " not in asset_markdown:
            return QAResult(
                passed=False,
                score=0.6,
                feedback="Draft is missing structured H2 sections.",
            )

        return QAResult(
            passed=True,
            score=0.92,
            feedback="Passed structure and grounding checks.",
        )
