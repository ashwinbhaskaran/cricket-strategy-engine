from pydantic import BaseModel

class MatchInput(BaseModel):
    overs: float
    runs: int
    wickets: int
    run_rate: float
    target: int