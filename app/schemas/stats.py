from pydantic import BaseModel


class StatsResponse(BaseModel):
    total: int
    completed: int
    pending: int
    completed_today: int
