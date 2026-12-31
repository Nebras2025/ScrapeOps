import json
import sys
 
 
def main(path):
    with open(path, encoding="utf-8") as f:
        cells = json.load(f)["cells"]
    sources = ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]
    sources = [s for s in sources if s.strip()]
    scope = {"__name__": "__main__"}
    try:
        for number, source in enumerate(sources, 1):
            first = source.strip().splitlines()[0]
            label = first.lstrip("# ") if first.startswith("#") else "preparing"
            print(f"STAGE:Step {number} of {len(sources)}: {label}", flush=True)
            exec(compile(source, f"cell {number}", "exec"), scope)
    except BaseException:
        # The notebook detaches Chrome, so close it if a cell fails.
        if "driver" in scope:
            try:
                scope["driver"].quit()
            except Exception:
                pass
        raise
 
 
if __name__ == "__main__":
    main(sys.argv[1])