#!/usr/bin/env python3
"""Derive the computed parts of manifest.json, SHA256SUMS and the README summary table from the model files.

    python3 tools/describe.py --write    recompute them
    python3 tools/describe.py --check    exit 1 if any of them differs from what the files give

Standard library only. Per model it computes ``files`` (path, sha256 and size of each file), ``top``, ``structure``
(read from the OpenPSA XML) and ``circuit`` (read from the nombrilo.circuit header and arrays). Every other key of
manifest.json, such as ``reference``, is written by hand and kept as it is.

Gates are counted as nodes: every formula element is one gate, nested ones included, so ``<not><and/></not>`` is
one not gate and one and gate. A gate with exactly one child is a null gate (it passes the child through), whatever
its connective, except not; so is a define-gate whose formula is a single gate or basic-event reference.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest.json"
SUMS = ROOT / "SHA256SUMS"
README = ROOT / "README.md"
XML_DIR = "openpsa.xml"
CIRCUIT_DIR = "nombrilo.circuit"
TABLE_START = "<!-- summary:start (tools/describe.py) -->"
TABLE_END = "<!-- summary:end -->"

GATE_TYPES = ("and", "or", "atleast", "xor", "not", "nand", "nor", "xnor", "null")
TYPE_OF_TAG = {"and": "and", "or": "or", "atleast": "atleast", "xor": "xor", "not": "not", "nand": "nand", "nor": "nor",
               "iff": "xnor"}
REFERENCES = ("gate", "basic-event", "house-event", "event")
NEGATING = ("not", "xor", "nand", "nor", "xnor")
SAMPLER_MIN_P = 2.0**-32
COMPUTED = ("files", "top", "structure", "circuit")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def file_entry(path: Path) -> dict:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}


def children_of(element: ET.Element) -> list[ET.Element]:
    return [c for c in element if c.tag not in ("label", "attributes")]


def structure(xml: Path) -> tuple[dict, dict, dict[str, str]]:
    """``top``, ``structure`` and the basic-event probabilities (as written) of one OpenPSA MEF file."""
    root = ET.parse(xml).getroot()
    trees = root.findall(".//define-fault-tree")
    formulas = {g.get("name"): children_of(g)[0] for g in root.iter("define-gate")}
    probs: dict[str, str] = {}
    for be in root.iter("define-basic-event"):
        (expr,) = children_of(be)
        if expr.tag != "float":
            raise ValueError(f"{xml.name}: basic event {be.get('name')} has a {expr.tag} expression, not a float")
        probs[be.get("name")] = expr.get("value")
    top = next(iter(formulas))

    # One node per gate: types, k of atleast, and children as ("gate", node) or ("event", name).
    gate_node = {name: i for i, name in enumerate(formulas)}
    types: list[str] = [""] * len(formulas)
    ks: list[int | None] = [None] * len(formulas)
    kids: list[list[tuple[str, object]]] = [[] for _ in formulas]

    def child(element: ET.Element, owner: str) -> tuple[str, object]:
        if element.tag in REFERENCES:
            name = element.get("name")
            if name in gate_node:
                return ("gate", gate_node[name])
            if name in probs:
                return ("event", name)
            raise ValueError(f"{xml.name}: {owner} refers to undefined {element.tag} {name}")
        return ("gate", node(element, None, owner))

    def node(element: ET.Element, index: int | None, owner: str) -> int:
        if index is None:
            types.append("")
            ks.append(None)
            kids.append([])
            index = len(types) - 1
        if element.tag in REFERENCES:  # a define-gate whose formula is one reference
            types[index] = "null"
            kids[index] = [child(element, owner)]
            return index
        if element.tag not in TYPE_OF_TAG:
            raise ValueError(f"{xml.name}: {owner} has an unsupported formula {element.tag}")
        args = [child(c, owner) for c in children_of(element)]
        kind = TYPE_OF_TAG[element.tag]
        types[index] = "null" if len(args) == 1 and kind != "not" else kind
        if types[index] == "atleast":
            ks[index] = int(element.get("min"))
        kids[index] = args
        return index

    for name, formula in formulas.items():
        node(formula, gate_node[name], name)

    n = len(types)
    gate_parents: list[set[int]] = [set() for _ in range(n)]
    event_parents: dict[str, set[int]] = {e: set() for e in probs}
    for parent, args in enumerate(kids):
        for kind, target in args:
            (gate_parents[target] if kind == "gate" else event_parents[target]).add(parent)

    # Reachability and depth (gates on the longest path from the top gate to a basic event), without recursion.
    start = gate_node[top]
    order: list[int] = []
    state = [0] * n  # 0 unvisited, 1 on the stack, 2 done
    stack: list[tuple[int, bool]] = [(start, False)]
    while stack:
        g, done = stack.pop()
        if done:
            state[g] = 2
            order.append(g)
            continue
        if state[g]:
            continue
        state[g] = 1
        stack.append((g, True))
        stack.extend((t, False) for kind, t in kids[g] if kind == "gate" and not state[t])
    reachable = set(order)
    depth = [0] * n
    for g in order:
        depth[g] = 1 + max((depth[t] for kind, t in kids[g] if kind == "gate"), default=0)
    used_events = {e for e, parents in event_parents.items() if parents & reachable}
    values = [float(v) for v in probs.values()]
    roots = sorted(name for name, i in gate_node.items() if not gate_parents[i])
    by_type = Counter(types)
    k_of_n = Counter(f"{ks[i]}/{len(kids[i])}" for i in range(n) if types[i] == "atleast")
    edges = Counter(kind for args in kids for kind, _ in args)

    top_entry = {"fault_tree": trees[0].get("name") if len(trees) == 1 else None, "gate": top, "roots": roots}
    struct_entry = {
        "fault_trees": len(trees),
        "basic_events": len(probs),
        "house_events": sum(1 for _ in root.iter("define-house-event")),
        "parameters": sum(1 for _ in root.iter("define-parameter")),
        "gates": n,
        "gates_by_type": {t: by_type.get(t, 0) for t in GATE_TYPES},
        "named_gates": len(formulas),
        "atleast_k_of_n": dict(sorted(k_of_n.items(), key=lambda kv: tuple(int(x) for x in kv[0].split("/")))),
        "edges": edges["gate"] + edges["event"],
        "edges_to_gates": edges["gate"],
        "edges_to_basic_events": edges["event"],
        "max_fan_in": max(len(a) for a in kids),
        "depth": depth[start],
        "shared_gates": sum(1 for p in gate_parents if len(p) > 1),
        "shared_basic_events": sum(1 for p in event_parents.values() if len(p) > 1),
        "gates_unreachable_from_top": n - len(reachable),
        "basic_events_unreachable_from_top": len(probs) - len(used_events),
        "coherent": not any(by_type.get(t, 0) for t in NEGATING),
        "basic_event_probability": {
            "min": min(probs.values(), key=float),
            "max": max(probs.values(), key=float),
            "zero": sum(1 for v in values if v == 0.0),
            "one": sum(1 for v in values if v == 1.0),
            "below_2^-32": sum(1 for v in values if 0.0 < v < SAMPLER_MIN_P),
        },
    }
    return top_entry, struct_entry, probs


def circuit(path: Path, probs: dict[str, str]) -> dict:
    """Header fields of a nombrilo.circuit file, and whether its named inputs carry the XML's probabilities."""
    data = path.read_bytes()
    (n,) = struct.unpack("<Q", data[:8])
    header = json.loads(data[8 : 8 + n])
    meta = header.get("__metadata__", {})
    body = data[8 + n :]

    def array(name: str, fmt: str) -> list:
        spec = header.get(name)
        if spec is None:
            return []
        start, end = spec["data_offsets"]
        count = (end - start) // struct.calcsize(fmt)
        return list(struct.unpack(f"<{count}{fmt}", body[start:end]))

    weights = array("weights", "d")
    names = bytes(array("names", "B")).split(b"\0") if "names" in header else []
    lits = array("name_lits", "I")
    base = int(meta["base_count"])
    # A name may also be a gate that only passes one input through, so only the XML's basic-event names are checked.
    weight_of = {}
    for name, lit in zip((x.decode() for x in names if x), lits):
        var = lit >> 1
        if name in probs and 1 <= var <= base and lit & 1:
            weight_of[name] = weights[var - 1]
    return {
        "format": meta.get("format"),
        "version": meta.get("version"),
        "inputs": base,
        "gates": len(array("operators", "I")),
        "basic_events_named_as_inputs": len(weight_of),
        "input_probabilities_match_xml": all(float(probs[name]) == w for name, w in weight_of.items()),
    }


def describe(manifest: dict) -> dict:
    hand = {m["id"]: m for m in manifest.get("models", [])}
    models = []
    for xml in sorted((ROOT / XML_DIR).glob("*.xml")):
        mid = xml.stem
        top, struct_entry, probs = structure(xml)
        files = {"openpsa_xml": file_entry(xml)}
        entry = {"id": mid, "files": files, "top": top, "structure": struct_entry}
        circ = ROOT / CIRCUIT_DIR / f"{mid}.safetensors"
        if circ.is_file():
            files["nombrilo_circuit"] = file_entry(circ)
            entry["circuit"] = circuit(circ, probs)
        for key, value in hand.get(mid, {}).items():
            if key not in COMPUTED and key != "id":
                entry[key] = value
        models.append(entry)
    out = {k: v for k, v in manifest.items() if k != "models"}
    out["models"] = models
    return out


def sums(manifest: dict) -> str:
    rows = sorted((f["path"], f["sha256"]) for m in manifest["models"] for f in m["files"].values())
    return "".join(f"{digest}  {path}\n" for path, digest in rows)


def _probability(entry: dict) -> str:
    value = entry.get("value")
    if value is None:
        return "—"
    star = "*" if entry.get("kind") == "published" else ""
    return f"{float(value):.5E}{star}"


def _cut_sets(entry: dict) -> str:
    if entry.get("count") is not None:
        text = f"{entry['count']:,}"
    elif entry.get("value") is not None:
        text = entry["value"]
    else:
        return "—"
    return text + ("*" if entry.get("kind") == "published" else "")


def table(manifest: dict) -> str:
    cols = ("and", "or", "atleast", "xor", "not", "nand", "nor", "xnor", "null")
    head = ("| # | model | basic events | gates | " + " | ".join(cols) + " | depth | minimal cut sets | top-event probability |\n"
            "|---|---|" + "---:|" * (len(cols) + 5) + "\n")
    rows = []
    for i, m in enumerate(manifest["models"], 1):
        s = m["structure"]
        t = s["gates_by_type"]
        ref = m.get("reference", {})
        rows.append(
            f"| {i} | {m['id']} | {s['basic_events']:,} | {s['gates']:,} | "
            + " | ".join(f"{t[c]:,}" for c in cols)
            + f" | {s['depth']} | {_cut_sets(ref.get('minimal_cut_sets') or {})} | {_probability(ref.get('probability') or {})} |"
        )
    return TABLE_START + "\n" + head + "\n".join(rows) + "\n" + TABLE_END


def with_table(readme: str, manifest: dict) -> str:
    if TABLE_START not in readme or TABLE_END not in readme:
        raise SystemExit(f"README.md has no {TABLE_START} … {TABLE_END} section")
    before, rest = readme.split(TABLE_START, 1)
    _, after = rest.split(TABLE_END, 1)
    return before + table(manifest) + after


def dump(manifest: dict) -> str:
    return json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="recompute the derived files")
    mode.add_argument("--check", action="store_true", help="exit 1 if a derived file is stale")
    args = ap.parse_args(argv)
    current = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.is_file() else {"models": []}
    manifest = describe(current)
    want = {MANIFEST: dump(manifest), SUMS: sums(manifest), README: with_table(README.read_text(encoding="utf-8"), manifest)}
    if args.write:
        for path, text in want.items():
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)}")
        return 0
    stale = [path.relative_to(ROOT).as_posix() for path, text in want.items()
             if not path.is_file() or path.read_text(encoding="utf-8") != text]
    for path in stale:
        print(f"stale: {path}", file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
