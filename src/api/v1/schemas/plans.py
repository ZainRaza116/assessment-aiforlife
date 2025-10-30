from pydantic import BaseModel
from typing import List, Dict, Any


class PlanOut(BaseModel):
	date: str
	actions: List[Dict[str, Any]]
	rationale: List[str]
	confidence: str
