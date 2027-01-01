from typing import Literal

from pydantic import BaseModel, Field, model_validator


class FeedbackCreate(BaseModel):
    prediction_id: str = Field(max_length=40)
    is_correct: bool
    corrected_food_id: int | None = Field(default=None, ge=1, le=2_147_483_647)
    comment: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def check_correction(self):
        if self.is_correct and self.corrected_food_id is not None:
            raise ValueError("corrected_food_id ต้องเป็น null เมื่อ is_correct เป็น true")
        return self


class FeedbackCreated(BaseModel):
    feedback_id: int
    status: Literal["received"] = "received"
