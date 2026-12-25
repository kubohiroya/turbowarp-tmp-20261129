"""Check the self-contained Editor fixture without executing project code."""
import json
from pathlib import Path


def load(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


manifest = load("sb3-source.json")
require(manifest["formatVersion"] == 1 and
        manifest["project"] == "project.source.json" and
        manifest["assetsDirectory"] == "assets" and
        manifest["embeddedExtensions"] == "embedded-extensions.json",
        "Invalid project layout")
project = load("project.source.json")
require(not load("embedded-extensions.json")["extensions"] and
        not project["extensions"], "Expected a standalone project")
stage, sprite = project["targets"]
require(stage["isStage"] and not sprite["isStage"], "Expected stage and sprite")

assets = set()
for target in (stage, sprite):
    require(target["costumes"] and not target["sounds"], "Unexpected media")
    for costume in target["costumes"]:
        name = costume["md5ext"]
        require(name == costume["assetId"] + ".svg" and
                costume["dataFormat"] == "svg", "Invalid SVG reference")
        assets.add(name)
require(assets == {p.name for p in Path("assets").iterdir()
                   if p.is_file() and not p.is_symlink() and p.stat().st_size},
        "Missing or unexpected asset")
require(sorted(manifest["archiveEntries"]) == sorted({"project.json"} | assets),
        "Archive entries differ from the project")

blocks = sprite["blocks"]
flag, = [key for key, block in blocks.items()
         if block["opcode"] == "event_whenflagclicked"]
move = blocks[blocks[flag]["next"]]
require(move["opcode"] == "motion_movesteps" and move["parent"] == flag,
        "Expected a move block connected to the green flag")
steps = float(move["inputs"]["STEPS"][1][1])
require(steps in (10, 20), "Expected the 10 or 20 step acceptance fixture")
print(f"Validated green flag, {steps:g} steps and {len(assets)} assets")
