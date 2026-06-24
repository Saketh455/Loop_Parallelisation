import re
from .parser import Loop, assignments, names

def analyze(loop: Loop) -> dict:
    reads, writes, warnings = set(), set(), []
    unsafe_reason = None
    for _, lhs, rhs in assignments(loop):
        base = lhs.split("(")[0]
        writes.add(base); reads |= names(rhs) - {base}
        indexed = "(" in lhs and ")" in lhs
        if base in names(rhs) and not indexed:
            unsafe_reason = f"Scalar '{base}' is updated across iterations (possible reduction)"
        if indexed and loop.iterator:
            inside = lhs[lhs.find("(")+1:lhs.rfind(")")]
            if loop.iterator not in inside:
                unsafe_reason = f"Write to '{base}' is not indexed by loop iterator '{loop.iterator}'"
            # a(i)=a(i-1) / a(i+1): conservative loop-carried dependence
            for access in re.findall(rf"{re.escape(base)}\s*\(([^)]*)\)", rhs, re.I):
                if loop.iterator in access and re.search(rf"{re.escape(loop.iterator)}\s*[+-]\s*\d+", access):
                    unsafe_reason = f"Loop-carried dependency through '{base}({access})'"
    if not assignments(loop):
        unsafe_reason = "No assignments found; requires review"
    classification = "Not Safe" if unsafe_reason else "Likely Parallelizable"
    reason = unsafe_reason or "Independent iteration writes to iterator-indexed arrays"
    if unsafe_reason: warnings.append(reason)
    return {"loopId": loop.id, "line": loop.line, "endLine": loop.end_line, "classification": classification,
            "reason": reason, "variablesRead": sorted(reads), "variablesWritten": sorted(writes), "warnings": warnings,
            "firSnippet": f"fir.do_loop %{loop.iterator or 'iv'} = ...", "source": "\n".join(loop.source),
            "memoryReads": len(reads), "memoryWrites": len(writes)}
