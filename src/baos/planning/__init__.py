"""Study, mock, and current-affairs planning domain."""

from baos.planning.adaptive import (
    AdaptiveRecommendation,
    apply_adaptive_week,
    build_adaptive_recommendation,
)
from baos.planning.current_affairs import (
    CurrentAffairsPlanSettings,
    generate_current_affairs_plan,
)
from baos.planning.certifications import (
    CertificationPlanSettings,
    generate_certification_plan,
)
from baos.planning.mock import MockPlanSettings, generate_mock_plan
from baos.planning.study import StudyPlanSettings, generate_study_plan

__all__ = [
    "AdaptiveRecommendation",
    "CertificationPlanSettings",
    "CurrentAffairsPlanSettings",
    "MockPlanSettings",
    "StudyPlanSettings",
    "apply_adaptive_week",
    "build_adaptive_recommendation",
    "generate_current_affairs_plan",
    "generate_certification_plan",
    "generate_mock_plan",
    "generate_study_plan",
]
