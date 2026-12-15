#!/usr/bin/env python3
"""Add or move a repository bookmark in SourceTree's browser.plist."""

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
import time

DEFAULT_PLIST = os.path.expanduser(
    "~/Library/Application Support/SourceTree/browser.plist"
)
ST_PROCESS = "/Applications/Sourcetree.app/Contents/MacOS/Sourcetree"
ASCII_APP_NAMES = ("Sourcetree", "SourceTree")


def is_running() -> bool:
    result = subprocess.run(
        ["pgrep", "-f", ST_PROCESS], capture_output=True, text=True
    )
    return result.returncode == 0


def quit_sourcetree() -> None:
    for name in ASCII_APP_NAMES:
        subprocess.run(
            ["osascript", "-e", f'tell application "{name}" to quit'],
            capture_output=True,
        )
    for _ in range(20):
        if not is_running():
            return
        time.sleep(0.5)
    raise SystemExit("SourceTree is still running; quit it and retry")


def launch_sourcetree() -> None:
    for name in ASCII_APP_NAMES:
        if subprocess.run(["open", "-a", name], capture_output=True).returncode == 0:
            return
    print("warning: could not launch SourceTree", file=sys.stderr)


def uid_target(objects, value):
    if isinstance(value, plistlib.UID):
        return objects[value.data]
    return value


def uid_text(objects, value):
    target = uid_target(objects, value)
    return target if isinstance(target, str) else None


def uid_int(objects, value):
    target = uid_target(objects, value)
    return target if isinstance(target, int) and not isinstance(target, bool) else None


def uid_bool(objects, value):
    target = uid_target(objects, value)
    return target if isinstance(target, bool) else None


def find_uid(objects, predicate):
    for index, obj in enumerate(objects):
        if predicate(obj):
            return index
    return None


def class_uid(objects, classname):
    for index, obj in enumerate(objects):
        if isinstance(obj, dict) and obj.get("$classname") == classname:
            return index
    raise SystemExit(f"SourceTree archive is missing class {classname}")


def node_class_uid(objects):
    for obj in objects:
        if isinstance(obj, dict) and "isLeaf" in obj and "name" in obj:
            ref = obj.get("$class")
            if isinstance(ref, plistlib.UID):
                return ref.data
    raise SystemExit("SourceTree archive has no browser nodes")


def find_node(objects, name=None, path=None):
    for index, obj in enumerate(objects):
        if not isinstance(obj, dict) or "isLeaf" not in obj:
            continue
        if name is not None and uid_text(objects, obj.get("name")) != name:
            continue
        if path is not None and uid_text(objects, obj.get("path")) != path:
            continue
        if name is not None and path is not None:
            return index
        if name is not None or path is not None:
            return index
    return None


def group_children(objects, group_index):
    ref = objects[group_index].get("children")
    if not isinstance(ref, plistlib.UID):
        return None
    return objects[ref.data].get("NS.objects")


def find_bool_uid(objects, value):
    found = find_uid(
        objects,
        lambda obj: isinstance(obj, bool) and obj is value,
    )
    if found is not None:
        return found
    objects.append(value)
    return len(objects) - 1


def find_int_uid(objects, value):
    found = find_uid(
        objects,
        lambda obj: isinstance(obj, int)
        and not isinstance(obj, bool)
        and obj == value,
    )
    if found is not None:
        return found
    objects.append(value)
    return len(objects) - 1


def unique_hash(objects, seed):
    used = {
        obj for obj in objects if isinstance(obj, int) and not isinstance(obj, bool)
    }
    value = 0xCBF29CE484222325
    for byte in seed.encode("utf-8"):
        value ^= byte
        value = (value * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    value &= 0x7FFFFFFFFFFFFFFF
    while value in used:
        value = (value + 1) & 0x7FFFFFFFFFFFFFFF
    return value


def remove_reference(objects, node_uid):
    for obj in objects:
        if isinstance(obj, dict):
            items = obj.get("NS.objects")
            if isinstance(items, list):
                obj["NS.objects"] = [
                    ref for ref in items
                    if not (isinstance(ref, plistlib.UID) and ref.data == node_uid)
                ]


def add_string(objects, value):
    if value in objects:
        return objects.index(value)
    objects.append(value)
    return len(objects) - 1


def add_group(objects, root_uid, name, array_class, browser_class):
    name_index = add_string(objects, name)
    hash_index = len(objects)
    objects.append(unique_hash(objects, "group:" + name))
    children_index = len(objects)
    objects.append({"NS.objects": [], "$class": plistlib.UID(array_class)})
    node_index = len(objects)
    objects.append(
        {
            "isLeaf": plistlib.UID(find_bool_uid(objects, False)),
            "parent": plistlib.UID(0),
            "$class": plistlib.UID(browser_class),
            "children": plistlib.UID(children_index),
            "path": plistlib.UID(0),
            "repositoryType": plistlib.UID(find_int_uid(objects, 255)),
            "hashValue": plistlib.UID(hash_index),
            "name": plistlib.UID(name_index),
        }
    )
    root = uid_target(objects, plistlib.UID(root_uid))
    root.setdefault("NS.objects", []).append(plistlib.UID(node_index))
    return node_index


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, help="local repository path")
    parser.add_argument("--name", required=True, help="bookmark display name")
    parser.add_argument("--group", required=True, help="SourceTree group name")
    parser.add_argument("--plist", default=DEFAULT_PLIST)
    parser.add_argument("--move", action="store_true", help="move an existing bookmark")
    parser.add_argument("--no-quit", action="store_true", help="do not quit SourceTree")
    parser.add_argument("--no-launch", action="store_true", help="do not launch SourceTree")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo = os.path.abspath(os.path.expanduser(args.repo))
    if not os.path.isdir(repo):
        raise SystemExit(f"repository path does not exist: {repo}")
    plist_path = os.path.abspath(os.path.expanduser(args.plist))
    if not os.path.isfile(plist_path):
        raise SystemExit(f"SourceTree bookmark file not found: {plist_path}")

    if is_running() and not args.no_quit and not args.dry_run:
        quit_sourcetree()
    elif (
        is_running()
        and not args.dry_run
        and plist_path == os.path.abspath(DEFAULT_PLIST)
    ):
        raise SystemExit(
            "SourceTree is running and would overwrite this change on quit; "
            "omit --no-quit or quit SourceTree first"
        )

    with open(plist_path, "rb") as handle:
        archive = plistlib.load(handle)
    objects = archive["$objects"]
    root_index = archive["$top"]["root"].data if isinstance(
        archive["$top"].get("root"), plistlib.UID
    ) else archive["$top"]["root"]
    root_array = objects[root_index]
    if not isinstance(root_array, dict) or "NS.objects" not in root_array:
        raise SystemExit("unsupported SourceTree bookmark layout")

    array_class = root_array["$class"].data
    browser_class = node_class_uid(objects)

    group_index = None
    for index, obj in enumerate(objects):
        if not isinstance(obj, dict) or "isLeaf" not in obj:
            continue
        if uid_text(objects, obj.get("name")) == args.group and uid_bool(
            objects, obj.get("isLeaf")
        ) is False:
            group_index = index
            break

    action = "added"
    if group_index is None:
        if args.dry_run:
            print(json.dumps({"action": "create-group-and-add", "group": args.group,
                              "name": args.name, "path": repo}, ensure_ascii=False))
            return 0
        group_index = add_group(objects, root_index, args.group, array_class, browser_class)
    else:
        children = group_children(objects, group_index)
        for ref in list(children or []):
            child = objects[ref.data] if isinstance(ref, plistlib.UID) else None
            if isinstance(child, dict) and uid_text(objects, child.get("path")) == repo:
                child_name = uid_text(objects, child.get("name"))
                if child_name == args.name:
                    print(json.dumps({"action": "exists", "group": args.group,
                                      "name": child_name, "path": repo},
                                     ensure_ascii=False))
                    return 0
                if not args.move:
                    print(json.dumps({"action": "conflict", "group": args.group,
                                      "name": child_name, "path": repo,
                                      "hint": "pass --move"}, ensure_ascii=False))
                    return 2

    existing = find_node(objects, path=repo)
    if existing is not None:
        existing_obj = objects[existing]
        current_name = uid_text(objects, existing_obj.get("name"))
        current_group = None
        for index, obj in enumerate(objects):
            if not isinstance(obj, dict) or "NS.objects" not in obj:
                continue
            if any(
                isinstance(ref, plistlib.UID) and ref.data == existing
                for ref in obj.get("NS.objects") or []
            ):
                current_group = index
                break
        if current_group == group_index and current_name == args.name:
            print(json.dumps({"action": "exists", "group": args.group,
                              "name": current_name, "path": repo},
                             ensure_ascii=False))
            return 0
        if not args.move:
            print(json.dumps({"action": "conflict", "group": args.group,
                              "name": current_name, "path": repo,
                              "hint": "pass --move"}, ensure_ascii=False))
            return 2
        action = "moved"
        remove_reference(objects, existing)
        existing_obj["parent"] = plistlib.UID(group_index)
        if current_name != args.name:
            existing_obj["name"] = plistlib.UID(add_string(objects, args.name))
        group_children(objects, group_index).append(plistlib.UID(existing))
    else:
        name_index = add_string(objects, args.name)
        path_index = add_string(objects, repo)
        hash_index = len(objects)
        objects.append(unique_hash(objects, repo + "\0" + args.name))
        leaf_index = len(objects)
        objects.append(
            {
                "isLeaf": plistlib.UID(find_bool_uid(objects, True)),
                "parent": plistlib.UID(group_index),
                "$class": plistlib.UID(browser_class),
                "children": plistlib.UID(0),
                "path": plistlib.UID(path_index),
                "repositoryType": plistlib.UID(find_int_uid(objects, 1)),
                "hashValue": plistlib.UID(hash_index),
                "name": plistlib.UID(name_index),
            }
        )
        group_children(objects, group_index).append(plistlib.UID(leaf_index))

    if args.dry_run:
        print(json.dumps({"action": "would-" + action, "group": args.group,
                          "name": args.name, "path": repo}, ensure_ascii=False))
        return 0

    backup = plist_path + ".bak-add-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(plist_path, backup)
    stat = os.stat(plist_path)
    temp_path = plist_path + ".tmp"
    with open(temp_path, "wb") as handle:
        plistlib.dump(archive, handle, fmt=plistlib.FMT_BINARY)
    os.chmod(temp_path, stat.st_mode)
    os.replace(temp_path, plist_path)

    # Reload to make sure the archive is still valid.
    with open(plist_path, "rb") as handle:
        plistlib.load(handle)

    if not args.no_launch:
        launch_sourcetree()

    print(json.dumps({
        "action": action,
        "group": args.group,
        "name": args.name,
        "path": repo,
        "backup": backup,
        "launched": not args.no_launch,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
