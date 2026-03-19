from pydantic import BaseModel, Field
from typing import List

# --- Request Models (What the frontend sends) ---
class ProcessRequest(BaseModel):
    filename: str

class GenerateRequest(BaseModel):
    query: str

class ChatRequest(BaseModel):
    query: str

# --- Output Models (How we force the LLM to format JSON) ---
class TestStep(BaseModel):
    step_number: int = Field(description="The sequential step number")
    action: str = Field(description="The action the user takes")
    expected_result: str = Field(description="What should happen after the action")

class TestCase(BaseModel):
    test_id: str = Field(description="A unique ID like TC-001")
    scenario: str = Field(description="The business scenario being tested")
    steps: List[TestStep] = Field(description="Step-by-step instructions")
    expected_output: str = Field(description="The final expected state or output")
    priority: str = Field(description="High, Medium, or Low")

class TestCaseList(BaseModel):
    test_cases: List[TestCase]