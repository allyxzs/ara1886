"""cli.py — demo | build <file.json> | grafico [file] | serve | --version"""
import json
import sys

from .core import analyze, demo_analysis, demo_summary
from .grafico import grafico_svg
from .server import serve


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in args:
        i = args.index("--lang")
        lang = args[i + 1] if i + 1 < len(args) else "en"
        args = args[:i] + args[i + 2:]
    cmd = args[0] if args else "demo"
    if cmd in ("--version", "version"):
        print("ara1886 1.0.0")
    elif cmd == "demo":
        print(demo_summary(lang))
    elif cmd == "build":
        if len(args) < 2:
            print("usage: ara1886 build <file.json>", file=sys.stderr)
            return 2
        with open(args[1], encoding="utf-8") as fh:
            print(json.dumps(analyze(json.load(fh)), indent=2, ensure_ascii=False))
    elif cmd == "grafico":
        svg = grafico_svg(demo_analysis()["chart"], "ARA 1886 Offline Travel Kit Builder")
        if len(args) > 1:
            with open(args[1], "w", encoding="utf-8") as fh:
                fh.write(svg)
        else:
            sys.stdout.write(svg)
    elif cmd == "serve":
        serve()
    else:
        print(f"unknown command: {cmd} (demo|build|grafico|serve|--version)", file=sys.stderr)
        return 2
    return 0
