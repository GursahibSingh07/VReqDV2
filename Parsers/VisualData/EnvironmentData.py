from pathlib import Path
from dataclasses import dataclass, field
from typing import Any
import json
from sceneNode import SceneNode


class EnvData:

    @staticmethod
    def main(scene_file: Path, scene_graph: SceneNode):

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        Env = scene_graph.find("Environment")

        for key, value in data.items():

            match key:

                case "playarea":
                    Env.add_child(
                        SceneNode(
                            "PlayerArea",
                            value
                        )
                    )

                case "clippingplane":
                    Env.add_child(
                        SceneNode(
                            "ClippingPlane",
                            value
                        )
                    )

                case "horizon":
                    Env.add_child(
                        SceneNode(
                            "Horizon",
                            value
                        )
                    )
                
                case "dof":
                    Env.add_child(
                        SceneNode(
                            "DepthOfField",
                            value
                        )
                    )

                case "skybox":
                    Env.add_child(
                        SceneNode(
                            "SkyBox",
                            value
                        )
                    )
                case "gravity":
                    Env.add_child(
                        SceneNode(
                            "Gravity",
                            value
                        )
                    )

                case _:
                    pass

        return scene_graph