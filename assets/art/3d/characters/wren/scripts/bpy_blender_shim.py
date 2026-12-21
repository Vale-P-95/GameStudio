#!/home/user/bpyenv/bin/python
"""Minimal Blender CLI shim on top of the bpy module (headless only).
Supports: -b, --factory-startup, <file.blend>, --python-exit-code N, --python/-P script, --python-expr expr, -- args."""
import sys, runpy, traceback
argv = sys.argv[1:]
rest = []
if "--" in argv:
    i = argv.index("--"); rest = argv[i+1:]; argv = argv[:i]
if argv == ["--version"]:
    import bpy; print("Blender", bpy.app.version_string); sys.exit(0)
import bpy
actions = []; blend = None; factory = False; exit_code = 0
it = iter(argv)
for a in it:
    if a in ("-b", "--background"): continue
    elif a == "--factory-startup": factory = True
    elif a == "--python-exit-code": exit_code = int(next(it))
    elif a in ("--python", "-P"): actions.append(("file", next(it)))
    elif a == "--python-expr": actions.append(("expr", next(it)))
    elif a.endswith(".blend"): blend = a
    elif a.startswith("-"): pass
    else: blend = a
if blend:
    bpy.ops.wm.open_mainfile(filepath=blend)
elif factory:
    bpy.ops.wm.read_factory_settings(use_empty=False)
sys.argv = ["blender"] + argv + ["--"] + rest
rc = 0
for kind, val in actions:
    try:
        if kind == "file":
            runpy.run_path(val, run_name="__main__")
        else:
            exec(compile(val, "<expr>", "exec"), {"__name__": "__main__"})
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if code: rc = code; break
    except Exception:
        traceback.print_exc(); rc = exit_code or 1; break
sys.stdout.flush()
import os; os._exit(rc)
