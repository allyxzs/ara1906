import json
import sys

from . import __version__
from .core import analyze, demo_request
from .grafico import grafico_svg


def print_result(res):
    print("reference %s · %d batches · %d ready/mature · avg score %s · %d caution"
          % (res["reference_date"], res["total_batches"], res["ready_or_mature"],
             res["avg_score"], res["caution"]))
    for b in res["batches"]:
        print("%-18s %-14s day %-3d window %d-%dd · %s · salt %sg = %s%% (target %s%%, %s) · pH %s (%s) · tastings %d avg %s"
              % (b["name"], b["type"], b["days"], b["window_days"][0], b["window_days"][1],
                 b["status"], b["salt_g"], b["salt_pct"], b["target_salt_pct"], b["salt_flag"],
                 b["ph"], b["ph_flag"], b["tastings"], b["avg_score"]))


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    cmd = args[0] if args else "demo"
    try:
        if cmd in ("--version", "version"):
            print("ara1906 " + __version__)
        elif cmd == "demo":
            print("ARA 1906 — Fermentation Logbook (demo, 2026-12-18)")
            print_result(analyze(demo_request()))
        elif cmd == "analyze":
            if len(args) < 2:
                print("usage: ara1906 analyze exemplo/fermentos.json", file=sys.stderr)
                return 2
            with open(args[1], encoding="utf-8") as fh:
                print_result(analyze(json.load(fh)))
        elif cmd == "grafico":
            svg = grafico_svg(analyze(demo_request()))
            if len(args) > 1:
                with open(args[1], "w", encoding="utf-8") as fh:
                    fh.write(svg)
                print("grafico written to " + args[1])
            else:
                sys.stdout.write(svg)
        elif cmd == "serve":
            from .server import serve
            serve()
        else:
            print("usage: ara1906 [demo|analyze <file>|grafico [path]|serve|--version]", file=sys.stderr)
            return 2
    except (ValueError, KeyError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0
