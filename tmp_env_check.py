import importlib

for m in ("numpy", "matplotlib", "PIL", "plyfile", "torch", "scipy", "cv2"):
    try:
        mod = importlib.import_module(m)
        print(f"OK   {m:12s} {getattr(mod, '__version__', '?')}")
    except Exception as e:
        print(f"MISS {m:12s} {type(e).__name__}: {e}")