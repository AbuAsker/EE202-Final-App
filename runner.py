"""Runs the student's code in a separate process. Usage: runner.py meta.json  (job JSON on stdin)"""
import builtins, contextlib, io, json, os, sys, traceback, types

meta_path = sys.argv[1]
job = json.loads(sys.stdin.buffer.read().decode("utf-8"))
code, mode = job["code"], job["mode"]
inputs = (job.get("stdin") or "").split("\n") if job.get("stdin") else []
NAME, LIMIT = "<كودك>", 60_000
meta = {}
real_out = sys.stdout


def finish(status=0):
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)
    real_out.flush()
    os._exit(status)


class Limited(io.TextIOBase):
    """Stops runaway printing (an infinite loop) even inside a bare except."""
    count = 0

    def write(self, s):
        self.count += len(s)
        real_out.write(s)
        if self.count > LIMIT:
            meta["toolong"] = True
            finish()
        return len(s)

    def flush(self):
        real_out.flush()


def fake_input(prompt=""):
    print(prompt, end="")
    if not inputs:
        meta["need_input"] = True
        raise EOFError("الكود يطلب إدخال أكثر من اللي كتبته")
    value = inputs.pop(0)
    print(value)
    return value


def describe(ex):
    line = getattr(ex, "lineno", None) if isinstance(ex, SyntaxError) else None
    if line is None:
        lines = [f.lineno for f in traceback.extract_tb(ex.__traceback__) if f.filename == NAME]
        line = lines[-1] if lines else None
    msg = ex.msg if isinstance(ex, SyntaxError) else str(ex)
    return {"type": type(ex).__name__, "msg": msg, "line": line}


# The code runs as the real __main__ so that pickle can find its classes.
main = types.ModuleType("__main__")
sys.modules["__main__"] = main
builtins.input = fake_input
sys.path.insert(0, os.getcwd())


def run():
    exec(compile(code, NAME, "exec"), main.__dict__)


def test():
    with contextlib.redirect_stdout(io.StringIO()):
        run()
    meta["tests"] = results = []
    for src, expected_src in job["tests"]:
        ns = dict(main.__dict__)

        def printed(body):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(body, ns)
            return "\n".join(x.rstrip() for x in buf.getvalue().strip().splitlines())

        ns["printed"] = printed
        *before, last = src.split("\n")
        try:
            expected = eval(expected_src, ns)
        except NameError as ex:       # the student has not defined a class the test needs
            results.append({"src": src, "ok": False, "want": expected_src, "got": f"NameError: {ex}"})
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec("\n".join(before), ns)
                got = eval(last, ns)
        except Exception as ex:
            got, shown = type(ex), f"{type(ex).__name__}: {ex}"
        else:
            shown = got if isinstance(got, str) and "\n" in got else repr(got)
        ok = type(got) == type(expected) and got == expected
        want = expected.__name__ if isinstance(expected, type) else (
            expected if isinstance(expected, str) and "\n" in expected else repr(expected))
        results.append({"src": src, "ok": ok, "want": want, "got": shown})


def trace():
    steps, buf, ids = [], io.StringIO(), {}
    meta["steps"] = steps

    def show(v, depth=0):
        if type(v).__module__ == "__main__" and hasattr(v, "__dict__") and not isinstance(v, type):
            if depth > 2:
                return type(v).__name__ + "(...)"
            return type(v).__name__ + "(" + ", ".join(f"{k}={show(x, depth + 1)}" for k, x in v.__dict__.items()) + ")"
        if type(v) is list:
            return "[" + ", ".join(show(x, depth + 1) for x in v[:30]) + ("..." if len(v) > 30 else "") + "]" if depth < 4 else "[...]"
        return repr(v)[:200]

    def variables(d):
        out = []
        for k, v in d.items():
            if k.startswith("__") or isinstance(v, (types.ModuleType, types.FunctionType, type)) or callable(v) and not hasattr(v, "__dict__"):
                continue
            shared = isinstance(v, (list, dict, set)) or type(v).__module__ == "__main__"
            out.append([k, show(v), ids.setdefault(id(v), len(ids) + 1) if shared else 0])
        return out

    keep = []     # keeps traced objects alive so an id is never reused

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != NAME:
            return None
        if frame.f_code.co_name.startswith("<") and frame.f_code.co_name != "<module>":
            return None
        if event in ("line", "return", "exception"):
            keep.extend(frame.f_locals.values())
            stack, f = [], frame
            while f is not None and f.f_code.co_filename == NAME:
                stack.insert(0, {"name": f.f_code.co_name, "vars": variables(dict(f.f_locals))})
                f = f.f_back
            step = {"line": frame.f_lineno, "event": event, "stack": stack, "out": buf.getvalue()[-4000:]}
            if event == "return":
                step["value"] = show(arg)
            if event == "exception":
                step["value"] = f"{arg[0].__name__}: {arg[1]}"
            steps.append(step)
            if len(steps) >= 400:
                meta["cut"] = True
                finish()
        return tracer

    compiled = compile(code, NAME, "exec")
    with contextlib.redirect_stdout(buf):
        sys.settrace(tracer)
        try:
            exec(compiled, main.__dict__)
        finally:
            sys.settrace(None)


sys.stdout = Limited()
try:
    {"run": run, "test": test, "trace": trace}[mode]()
except SystemExit:
    pass
except BaseException as ex:
    meta["error"] = describe(ex)
finish()
