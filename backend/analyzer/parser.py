import re
from dataclasses import dataclass

DO = re.compile(r"^\s*do\s+(?:(\w+)\s*=\s*)?(.+)$", re.I)
END = re.compile(r"^\s*end\s*do\b|^\s*enddo\b", re.I)
ASSIGN = re.compile(r"^\s*([a-zA-Z_]\w*(?:\s*\([^)]*\))?)\s*=\s*(.+)$")
IDENT = re.compile(r"\b[a-zA-Z_]\w*\b")
KEYWORDS = {"do", "end", "if", "then", "else", "integer", "real", "logical", "program", "subroutine", "function", "call", "print", "write", "read"}

@dataclass
class Loop:
    id: int; line: int; end_line: int; iterator: str; source: list[str]

def parse_loops(source: str) -> list[Loop]:
    stack, loops = [], []
    for line_no, raw in enumerate(source.splitlines(), 1):
        line = raw.split("!")[0]
        match = DO.match(line)
        if match:
            stack.append((line_no, match.group(1) or "", [raw]))
        elif stack:
            stack[-1][2].append(raw)
            if END.match(line):
                start, iterator, body = stack.pop()
                loops.append(Loop(len(loops)+1, start, line_no, iterator.lower(), body))
    return loops

def assignments(loop: Loop):
    result=[]
    for offset, raw in enumerate(loop.source[1:-1], 1):
        line=raw.split("!")[0]
        m=ASSIGN.match(line)
        if m: result.append((loop.line+offset, m.group(1).replace(" ", "").lower(), m.group(2).lower()))
    return result

def names(expr: str) -> set[str]:
    return {x.lower() for x in IDENT.findall(expr) if x.lower() not in KEYWORDS and not x.isdigit()}
