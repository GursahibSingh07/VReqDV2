from __future__ import annotations

import json
import shutil
from pathlib import Path
from dataclasses import dataclass, field
from typing import Any

from sceneNode import SceneNode

from VisualData.SceneData import SceneData
from VisualData.CameraData import CameraData
from VisualData.EnvironmentData import EnvData
from VisualData.ControllerData import ControllerData

class SceneGraphBuilder:

    @staticmethod
    def json_builder(scene_file: Path):

        destination_dir = Path("SceneGraph")
        destination_dir.mkdir(exist_ok=True)

        destination = destination_dir / scene_file.name

        #shutil.copyfile(scene_file, destination)

    @staticmethod
    def graph_builder(scene_file: Path) -> SceneNode:

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)

        root = SceneNode("Root / Scene")

        # Scene metadata
        root.add_child(
            SceneNode(
                "Scene",
                {
                    "scenename": data.get("scenename"),
                    "sid": data.get("sid"),
                    "slabel": data.get("slabel")
                }
            )
        )

        # Environment / Play Area
        if "playarea" in data:
            root.add_child(
                SceneNode(
                    "Environment",
                    data["playarea"]
                )
            )

        # Camera
        if "camera" in data:
            camera_data = data["camera"]

            if "initialcamerapos" in data:
                camera_data["initialcamerapos"] = data["initialcamerapos"]

            root.add_child(
                SceneNode(
                    "Camera",
                    camera_data
                )
            )

        # Audio
        if "audio" in data:
            root.add_child(
                SceneNode(
                    "Audio",
                    {
                        "enabled": data["audio"]
                    }
                )
            )

        # Controllers
        if "controllers" in data:
            root.add_child(
                SceneNode(
                    "Controllers",
                    data["controllers"]
                )
            )

        return root


def print_tree(node: SceneNode, indent=0):

    print(" " * indent + node.name)

    for child in node.children:
        print_tree(child, indent + 4)


def main():

    path = Path("SceneGraph")

    for p in path.iterdir():

        if not p.is_file():
            continue

        match p.name:

            case "scene.isg":

                SceneGraphBuilder.json_builder(p)
                root = SceneGraphBuilder.graph_builder(p)
                root = SceneData.main(p, root)
                root = CameraData.main(p,root)
                root = EnvData.main(p,root)
                root = ControllerData.main(p,root)

                print_tree(root,0)


if __name__ == "__main__":
    main()