from pydantic import BaseModel, Field

class SuiteCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""

class CaseCreate(BaseModel):
    prompt: str = Field(min_length=3)
    expected_keywords: str = Field(min_length=1, description="Comma-separated keywords")

