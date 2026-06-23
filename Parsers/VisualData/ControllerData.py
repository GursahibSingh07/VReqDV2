from pathlib import Path
from dataclasses import dataclass, field
from typing import Any
import json
from sceneNode import SceneNode


class ControllerData:

    @staticmethod
    def main(scene_file: Path, scene_graph: SceneNode):

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        Controller = scene_graph.find("Controllers")

        for key, value in data.items():

            match key:

                case "interaction":
                    Controller.add_child(
                        SceneNode(
                            "InteractionSwitch",
                            value
                        )
                    )

                case "controllers":
                    Controller.add_child(
                        SceneNode(
                            "Controllers",
                            value
                        )
                    )

                case _:
                    pass

        return scene_graph