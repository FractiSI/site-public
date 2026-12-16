#!/usr/bin/env python3
"""Plan/execute private Git preservation under FractiSI. Never modify FractiAI.
Run on a machine with authenticated gh, git, git-lfs, and approved source access.
Default dry-run; --apply requires explicit review of source/license/sensitive data.
"""
import argparse, json, pathlib, subprocess, tempfile, sys, datetime, re

def cmd(*args, capture=True):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None).stdout or ""

def refs(url):
    return sorted(x for x in cmd("git","ls-remote","--refs","--heads","--tags",url).splitlines() if x)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--reviewed", action="store_true", help="Confirm source rights and secret/content review")
    p.add_argument("--only", action="append", default=[], help="Explicit reviewed source name; repeatable")
    p.add_argument("--all-reviewed",action="store_true",help="Confirm all public sources individually reviewed")
    p.add_argument("--ledger",default="mirror-results.jsonl")
    args=p.parse_args()
    if args.apply and (not args.reviewed or not (args.only or args.all_reviewed)):
        p.error("--apply requires --reviewed and --only NAME or --all-reviewed")
    cmd("gh","auth","status",capture=False)
    # User-owned public repositories; pagination does not rely on GitHub search limits.
    pages=json.loads(cmd("gh","api","--paginate","--slurp","users/FractiAI/repos?per_page=100&type=owner"))
    repos=[r for page in pages for r in page if not r["private"] and r["owner"]["login"].lower()=="fractiai"]
    seen={r["name"] for r in repos}
    if not set(args.only)<=seen:
        p.error("Unknown requested repository: "+str(set(args.only)-seen))
    selected=sorted((r for r in repos if not args.only or r["name"] in args.only),key=lambda r:r["name"].lower())
    print(f"Public source repositories: {len(repos)}; selected: {len(selected)}")
    failures=0
    for r in selected:
        name=r["name"]; dest="FractiSI/archive-"+name
        if not re.fullmatch(r"[A-Za-z0-9_.-]+",name): raise ValueError(name)
        src=r["clone_url"]; dst=f"https://github.com/{dest}.git"
        entry={"source":r["html_url"],"destination":dest,"upstream_default_branch":r["default_branch"],
               "time_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"planned"}
        print(f"{src} -> {dest} [private]")
        if not args.apply: continue
        try:
            # A read-only mirror clone preserves original commits and avoids checkout/hooks.
            source_refs=refs(src)
            with tempfile.TemporaryDirectory(prefix="fractiai-") as tmp:
                bare=str(pathlib.Path(tmp)/"source.git")
                cmd("git","clone","--mirror",src,bare,capture=False)
                # Never trust existing destination or replace refs. Creation fails closed on collisions.
                cmd("gh","repo","create",dest,"--private","--description",f"Private historical mirror of {r['html_url']}",capture=False)
                cmd("gh","api","--method","PUT",f"repos/{dest}/actions/permissions","-F","enabled=false",capture=False)
                policy=json.loads(cmd("gh","api",f"repos/{dest}/actions/permissions"))
                if policy.get("enabled") is not False: raise RuntimeError("Actions not disabled")
                # Preserve LFS if available; fail closed if LFS transfer fails.
                cmd("git","-C",bare,"lfs","fetch","--all","origin",capture=False)
                cmd("git","-C",bare,"remote","add","archive",dst)
                cmd("git","-C",bare,"lfs","push","--all","archive",capture=False)
                if any("refs/heads/" in x for x in source_refs): cmd("git","-C",bare,"push","archive","--all",capture=False)
                if any("refs/tags/" in x for x in source_refs): cmd("git","-C",bare,"push","archive","--tags",capture=False)
                final_source=refs(src); target_refs=refs(dst)
                if source_refs!=final_source: raise RuntimeError("Source changed during mirror; verify manually")
                if source_refs!=target_refs: raise RuntimeError("Ref mismatch; do not mark archived")
                if any(x.endswith("\trefs/heads/"+r["default_branch"]) for x in target_refs):
                    cmd("gh","repo","edit",dest,"--default-branch",r["default_branch"],capture=False)
                # NOTE: archive only Git repository refs, not all GitHub service metadata.
                cmd("gh","repo","archive",dest,"--yes",capture=False)
                entry.update(status="git-refs-verified",ref_count=len(target_refs),source_refs=source_refs,github_metadata="Not preserved by this tool")
        except (subprocess.CalledProcessError,RuntimeError,ValueError) as e:
            failures+=1; entry.update(status="failed",error=str(e))
            print("FAILED:",dest,e,file=sys.stderr)
        finally:
            with open(args.ledger,"a",encoding="utf-8") as f: f.write(json.dumps(entry)+"\n")
    return int(bool(failures))

if __name__=="__main__":
    sys.exit(main())
