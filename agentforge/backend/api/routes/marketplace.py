from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(prefix="/marketplace", tags=["marketplace"])
_TEMPLATES: list[dict] = []


class TemplateCreate(BaseModel):
    name: str
    category: str
    description: str
    required_tools: list[str] = []


@router.get("")
def list_templates() -> list[dict]:
    return _TEMPLATES


@router.post("")
def publish_template(body: TemplateCreate) -> dict:
    template = body.model_dump()
    template.update({"rating": 5.0, "used_by": 0})
    _TEMPLATES.append(template)
    return template
