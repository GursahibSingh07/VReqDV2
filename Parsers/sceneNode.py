from dataclasses import dataclass, field
from typing import Any

@dataclass
class SceneNode:
    name: str
    data: Any = None
    children: list["SceneNode"] = field(default_factory=list)

    def add_child(self, child):
        self.children.append(child)

    def find(self, name):
        if self.name == name:
            return self

        for child in self.children:
            result = child.find(name)

            if result:
                return result

        return None