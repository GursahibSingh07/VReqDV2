from pathlib import Path
from dataclasses import dataclass, field
from typing import Any
import json
from sceneNode import SceneNode


class CameraData:

    @staticmethod
    def main(scene_file: Path, scene_graph: SceneNode):

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        camera = scene_graph.find("Camera")

        for key, value in data.items():

            match key:

                case "_camera":
                    camera.add_child(
                        SceneNode(
                            "CameraProperties",
                            value
                        )
                    )

                case "_initialcamerapos":
                    camera.add_child(
                        SceneNode(
                            "InitialCameraPosition",
                            value
                        )
                    )

                case "_viewport":
                    camera.add_child(
                        SceneNode(
                            "ViewPort",
                            value
                        )
                    )

                case _:
                    pass

        return scene_graph