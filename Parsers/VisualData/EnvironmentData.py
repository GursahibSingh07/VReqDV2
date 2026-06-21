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

                case "_playarea":
                    Env.add_child(
                        SceneNode(
                            "PlayerArea",
                            value
                        )
                    )

                case "_clippingplane":
                    Env.add_child(
                        SceneNode(
                            "ClippingPlane",
                            value
                        )
                    )

                case "_horizon":
                    Env.add_child(
                        SceneNode(
                            "Horizon",
                            value
                        )
                    )
                
                case "_dof":
                    Env.add_child(
                        SceneNode(
                            "DepthOfField",
                            value
                        )
                    )

                case "_skybox":
                    Env.add_child(
                        SceneNode(
                            "SkyBox",
                            value
                        )
                    )
                case "_gravity":
                    Env.add_child(
                        SceneNode(
                            "Gravity",
                            value
                        )
                    )

                case _:
                    pass

        return scene_graph