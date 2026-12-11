from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(
    title="Weekly Menu Planner API",
    description="Сервис планирования меню на неделю по дням и приёмам пищи",
    version="1.0.0",
)

DayOfWeek = Literal[
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]
MealType = Literal["breakfast", "lunch", "dinner"]


class MenuItemCreate(BaseModel):
    day: DayOfWeek
    meal: MealType
    dish_name: str = Field(..., min_length=1, max_length=120, examples=["Овсянка с ягодами"])
    calories: int = Field(default=300, ge=0, le=5000, examples=[350])


class MenuItem(MenuItemCreate):
    id: int


_menu_items: list[MenuItem] = []
_next_id: int = 1


def reset_storage() -> None:
    global _menu_items, _next_id
    _menu_items = []
    _next_id = 1


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/menu", response_model=list[MenuItem])
def get_menu(day: DayOfWeek | None = None) -> list[MenuItem]:
    if day is None:
        return list(_menu_items)
    return [item for item in _menu_items if item.day == day]


@app.post("/api/menu", response_model=MenuItem, status_code=201)
def add_menu_item(payload: MenuItemCreate) -> MenuItem:
    global _next_id
    clean_name = payload.dish_name.strip()
    if not clean_name:
        raise HTTPException(status_code=400, detail="Dish name cannot be empty")
    item = MenuItem(
        id=_next_id,
        day=payload.day,
        meal=payload.meal,
        dish_name=clean_name,
        calories=payload.calories,
    )
    _next_id += 1
    _menu_items.append(item)
    return item


@app.delete("/api/menu/{item_id}", status_code=204)
def delete_menu_item(item_id: int) -> None:
    for idx, item in enumerate(_menu_items):
        if item.id == item_id:
            _menu_items.pop(idx)
            return
    raise HTTPException(status_code=404, detail="Menu item not found")


static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse(static_dir / "index.html")
