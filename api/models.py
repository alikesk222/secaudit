from pydantic import BaseModel, HttpUrl
from typing import Optional, Any
from enum import Enum


class ScanStatus(str, Enum):
    pending  = "pending"
    running  = "running"
    done     = "done"
    error    = "error"


class ScanRequest(BaseModel):
    url: str


class CheckResult(BaseModel):
    name:        str
    status:      str          # "pass" | "warn" | "fail" | "info"
    score:       int          # 0-100
    summary:     str
    details:     list[str] = []


class ScanResult(BaseModel):
    id:          str
    url:         str
    status:      ScanStatus
    score:       Optional[int] = None
    grade:       Optional[str] = None
    checks:      list[CheckResult] = []
    error:       Optional[str] = None
    created_at:  str
    finished_at: Optional[str] = None
