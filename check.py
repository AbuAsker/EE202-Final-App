"""Checks both content files: runs every example, question and exercise. Usage: python check.py"""
import html, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
problems = []


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def run(code, mode="run", **extra):
    """Runs code through the app's own runner in an empty folder."""
    with tempfile.TemporaryDirectory() as tmp:
        work, meta = os.path.join(tmp, "w"), os.path.join(tmp, "meta.json")
        os.mkdir(work)
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "runner.py"), meta], cwd=work,
                           input=json.dumps(dict(code=code, mode=mode, **extra)).encode(), capture_output=True, timeout=60)
        with open(meta, encoding="utf-8") as f:
            result = json.load(f)
        result["out"] = p.stdout.decode("utf-8")
        return result


def words(text):
    return " ".join(text.split())


def example(where, block):
    r = run(block["code"], stdin=block.get("stdin", ""))
    if r.get("error") or not r["out"]:
        problems.append((where, r.get("error") or "prints nothing"))


def exercise(where, ex):
    done = run(ex["solution"], "test", tests=ex["tests"])
    if not done.get("tests") or not all(t["ok"] for t in done["tests"]):
        problems.append((where, "the solution fails", done))
    if all(t["ok"] for t in run(ex["starter"], "test", tests=ex["tests"]).get("tests", [{"ok": False}])):
        problems.append((where, "the starter already passes"))


def question(where, q):
    right = [html.unescape(re.sub("<[^>]+>", "", o["h"])) for o in q["opts"] if o["ok"]]
    if not right or len(right) == len(q["opts"]) or not q["why"]:
        problems.append((where, "needs a right option, a wrong option and an explanation"))
    if "raises" in q:
        got = (run(q["code"]).get("error") or {}).get("type")
        if got != q["raises"]:
            problems.append((where, f"raises {got}, not {q['raises']}"))
    elif q["q"].startswith("What is displayed") and q["code"]:
        r = run(q["code"])
        if r.get("error") or words(r["out"]) != words(right[0]):
            problems.append((where, r.get("error") or r["out"], right[0]))


def shape(content):
    """Everything that must be identical in the two languages."""
    qs = [q for c in content["chapters"] for q in c["quiz"]] + content["final"]
    return ([(s["id"], ["code" in b for b in s["blocks"]]) for c in content["chapters"] for s in c["sections"]],
            [(q["id"], q["q"], q["code"], q["opts"]) for q in qs],
            [(e["id"], e["ch"], e["tests"]) for e in content["exercises"]])


if __name__ == "__main__":
    jobs, contents = [], {n: load(n) for n in ("content.json", "content.en.json")}
    for name, content in contents.items():
        for chapter in content["chapters"]:
            for s in chapter["sections"]:
                jobs += [(example, f"{name} {s['id']}", b) for b in s["blocks"] if "code" in b]
        jobs += [(example, f"{name} sheet", b) for b in content["sheet"] if "code" in b]
        jobs += [(exercise, f"{name} {e['id']}", e) for e in content["exercises"]]
    english = contents["content.en.json"]
    jobs += [(question, q["id"], q) for q in [q for c in english["chapters"] for q in c["quiz"]] + english["final"]]
    ids = [x["id"] for x in english["exercises"]] + [x["id"] for c in english["chapters"] for x in c["sections"] + c["quiz"]]
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids")
    if shape(contents["content.json"]) != shape(english):
        problems.append("the two languages do not match")
    with ThreadPoolExecutor() as pool:
        for f in [pool.submit(check, where, item) for check, where, item in jobs]:
            f.result()
    for p in problems:
        print(p)
    print(f"{len(jobs)} checked,", "all OK" if not problems else f"{len(problems)} problems")
    sys.exit(bool(problems))
