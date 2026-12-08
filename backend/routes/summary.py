import logging

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field, FiniteFloat

from typing import Optional, Literal

from services.summary_service import generate_summary


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/summary",
    tags=["Health Assessment Summary"]
)


class FeatureExplanation(BaseModel):

    feature: str = Field(max_length=100)

    value: FiniteFloat

    shap_value: FiniteFloat


class AssessmentResult(BaseModel):

    prediction: Literal[0, 1]

    model_score: Optional[FiniteFloat] = Field(
        default=None,
        ge=0,
        le=1
    )

    input_data: dict[str, FiniteFloat] = Field(
        default_factory=dict,
        max_length=50
    )

    feature_explanations: list[FeatureExplanation] = Field(
        default_factory=list,
        max_length=50
    )


class SummaryRequest(BaseModel):

    a: Optional[AssessmentResult] = None

    b: Optional[AssessmentResult] = None

    c: Optional[AssessmentResult] = None


@router.post("/generate")
def create_summary(request: SummaryRequest):

    try:

        results = request.model_dump(
            exclude_none=True
        )

        return generate_summary(results)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.error(
            "Health summary generation failed."
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Unable to generate the health summary. "
                "Please try again."
            )
        )