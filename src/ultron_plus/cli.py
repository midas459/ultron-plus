"""CLI for the local ULTRON PLUS vertical slice."""
import argparse, json
from pathlib import Path
from .core import UltronCore

def main():
    parser=argparse.ArgumentParser(prog="ultron-plus")
    parser.add_argument("--state-dir",default=".ultron-plus")
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("create"); p.add_argument("goal")
    p=sub.add_parser("summarize"); p.add_argument("mission_id"); p.add_argument("--file",required=True)
    p=sub.add_parser("show"); p.add_argument("mission_id")
    sub.add_parser("audit")
    args=parser.parse_args(); core=UltronCore(Path(args.state_dir))
    if args.command=="create": out=core.create_mission(args.goal)
    elif args.command=="summarize": out=core.run_summary(args.mission_id,Path(args.file).read_text(encoding="utf-8"))
    elif args.command=="show": out=core.get_mission(args.mission_id)
    else:
        valid=core.verify_audit(); out={"valid":valid,"events":core.events()}
        if not valid: raise SystemExit(2)
    print(json.dumps(out,indent=2))

if __name__=="__main__": main()
