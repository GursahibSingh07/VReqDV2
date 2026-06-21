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

class SceneGraphBuilder:

    @staticmethod
    def json_builder(scene_file: Path):

        destination_dir = Path("SceneGraph")
        destination_dir.mkdir(exist_ok=True)

        destination = destination_dir / scene_file.name

        shutil.copyfile(scene_file, destination)

    @staticmethod
    def graph_builder(scene_file: Path) -> SceneNode:

        with scene_file.open("r", encoding="utf-8") as f:
            data = json.load(f)

        root = SceneNode("Root / Scene")

        root.add_child(SceneNode("Scene"))

        if "_playarea" in data:
            root.add_child(
                SceneNode(
                    "Environment",
                    data["_playarea"]
                )
            )

        if "_camera" in data:
            root.add_child(
                SceneNode(
                    "Camera",
                    data["_camera"]
                )
            )

        if "_audio" in data:
            root.add_child(
                SceneNode(
                    "Audio",
                    data["_audio"]
                )
            )

        if "_controllers" in data:
            root.add_child(
                SceneNode(
                    "Controllers",
                    data["_controllers"]
                )
            )

        return root


def print_tree(node: SceneNode, indent=0):

    print(" " * indent + node.name)

    for child in node.children:
        print_tree(child, indent + 4)


def main():

    path = Path("TemplateFiles/SampleSpec/BowllingAlley")

    for p in path.iterdir():

        if not p.is_file():
            continue

        match p.name:

            case "scene.json":

                SceneGraphBuilder.json_builder(p)
                root = SceneGraphBuilder.graph_builder(p)
                root = SceneData.main(p, root)
                root = CameraData.main(p,root)
                root = EnvData.main(p,root)

                print_tree(root,0)


if __name__ == "__main__":
    main()