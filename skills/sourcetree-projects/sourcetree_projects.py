#!/usr/bin/env python3
"""Read SourceTree bookmarks (browser.plist) and resolve a project name to its path."""

import argparse
import json
import os
import plistlib
import sys

DEFAULT_PLIST = os.path.expanduser(
    "~/Library/Application Support/SourceTree/browser.plist"
)


def load_bookmarks(plist_path):
    with open(plist_path, "rb") as handle:
        archive = plistlib.load(handle)
    objects = archive["$objects"]

    def target(value):
        return objects[value.data] if isinstance(value, plistlib.UID) else value

    def text(value):
        value = target(value)
        if isinstance(value, bytes):
            return value.decode("utf-8", "replace")
        return value if isinstance(value, str) else ""

    def items(value):
        value = target(value)
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            return value.get("NS.objects") or []
        return []

    bookmarks = []
    seen = set()

    def walk(uid, group):
        node = target(uid)
        if not isinstance(node, dict) or "isLeaf" not in node:
            return
        name = text(node.get("name"))
        is_leaf = target(node.get("isLeaf"))
        if is_leaf is False:
            for child in items(node.get("children")):
                walk(child, name)
            return
        path = text(node.get("path"))
        key = (name, path, group)
        if key in seen:
            return
        seen.add(key)
        bookmarks.append(
            {
                "name": name,
                "path": path,
                "group": group or "",
                "exists": bool(path) and os.path.isdir(path),
                "is_git": bool(path) and os.path.isdir(os.path.join(path, ".git")),
            }
        )

    for root in items(archive["$top"]["root"]):
        walk(root, "")
    return bookmarks


def matches(bookmarks, query, group=None):
    pool = [b for b in bookmarks if group is None or b["group"] == group]
    q = query.strip()
    ql = q.lower()
    exact = [b for b in pool if b["name"] == q]
    if exact:
        return exact, "exact"
    ci = [b for b in pool if b["name"].lower() == ql]
    if ci:
        return ci, "case-insensitive"
    partial = [
        b for b in pool
        if ql in b["name"].lower() or ql in os.path.basename(b["path"]).lower()
    ]
    return partial, "partial"


def cmd_list(bookmarks, args):
    rows = [b for b in bookmarks if args.group is None or b["group"] == args.group]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    current = None
    for row in rows:
        if row["group"] != current:
            current = row["group"]
            print(f"[{current}]")
        flag = "" if row["exists"] else "  (路径不存在)"
        print(f"  {row['name']}  ->  {row['path']}{flag}")
    return 0


def cmd_find(bookmarks, args):
    found, how = matches(bookmarks, args.query, args.group)
    if args.json:
        print(json.dumps(
            {"query": args.query, "match": how, "results": found},
            ensure_ascii=False, indent=2,
        ))
        return 0 if len(found) == 1 else (2 if found else 1)
    if not found:
        print(f"未找到匹配「{args.query}」的 SourceTree 项目", file=sys.stderr)
        return 1
    if len(found) > 1:
        print(f"「{args.query}」匹配到 {len(found)} 个项目，请给出更准确的名字或分组：",
              file=sys.stderr)
        for row in found:
            print(f"  {row['name']}  [{row['group']}]  {row['path']}", file=sys.stderr)
        return 2
    row = found[0]
    if args.path_only:
        print(row["path"])
    else:
        print(json.dumps(row, ensure_ascii=False))
        if not row["exists"]:
            print("(提示：bookmark 路径不存在)", file=sys.stderr)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plist", default=DEFAULT_PLIST)
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="列出所有书签（按分组）")
    p_list.add_argument("--group", help="只看某个分组")
    p_list.add_argument("--json", action="store_true")

    p_find = sub.add_parser("find", help="按名字查找项目（精确 > 忽略大小写 > 包含）")
    p_find.add_argument("query")
    p_find.add_argument("--group", help="限定分组")
    p_find.add_argument("--json", action="store_true")
    p_find.add_argument("--path-only", action="store_true", help="只输出路径")

    args = parser.parse_args()
    if not os.path.isfile(args.plist):
        print(f"SourceTree bookmark file not found: {args.plist}", file=sys.stderr)
        return 1
    bookmarks = load_bookmarks(args.plist)
    if args.command == "list":
        return cmd_list(bookmarks, args)
    return cmd_find(bookmarks, args)


if __name__ == "__main__":
    sys.exit(main())
