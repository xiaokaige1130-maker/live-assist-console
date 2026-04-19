from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ProductScript:
    product_id: str
    name: str
    category: str
    default_scene: str
    lines: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "ProductScript":
        return cls(
            product_id=data["id"],
            name=data["name"],
            category=data.get("category", "未分类"),
            default_scene=data.get("default_scene", "商品讲解"),
            lines=list(data.get("lines", [])),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.product_id,
            "name": self.name,
            "category": self.category,
            "default_scene": self.default_scene,
            "lines": self.lines,
        }
