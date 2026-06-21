from pathlib import Path
from dataclasses import dataclass, field
from typing import Any
import json
from sceneNode import SceneNode


class SceneData:

    @staticmethod
    def main(scene_file: Path, scene_graph: SceneNode):

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        scene = scene_graph.find("Scene")

        for key, value in data.items():

            match key:

                case "_scenename":
                    scene.add_child(
                        SceneNode(
                            "SceneName",
                            value
                        )
                    )

                case "_sid":
                    scene.add_child(
                        SceneNode(
                            "SceneID",
                            value
                        )
                    )

                case "_slabel":
                    scene.add_child(
                        SceneNode(
                            "SceneLabel",
                            value
                        )
                    )

                case _:
                    pass

        return scene_graph