#!/usr/bin/env python3
"""
WorkUnit contract conformance harness (v2 — executable SPMC package).

Renders each encoding-neutral test vector to every normative encoding (JSON, RDF),
validates against that encoding's normative schema, and asserts all encodings agree
with each other AND with the vector's expected verdict. A disagreement between
encodings is contract incoherence: fix a schema, never a vector.

Structural invariants enforced here for ALL encodings (inexpressible in
JSON Schema / SHACL alone):
  1. no cross-unit edges: every cell `requires` id resolves to a cell in THIS unit
  2. context resolution: every cell `context-refs` id resolves in THIS unit's context-pool
"""
import copy
import json
import pathlib
import sys

from jsonschema import Draft202012Validator

HERE = pathlib.Path(__file__).parent
SCHEMA = json.loads((HERE / "work-unit.schema.json").read_text())
VECTORS = json.loads((HERE / "test-vectors" / "work-unit.vectors.json").read_text())

WU = "https://ai-development-contracts.example/work-unit#"


# ---------- vector mutation (dotted paths; numeric segments index arrays) ----------

def apply_mutation(base, mutate):
    unit = copy.deepcopy(base)
    for path in mutate.get("remove", []):
        _remove(unit, path.split("."))
    for path, value in mutate.get("set", {}).items():
        _set(unit, path.split("."), copy.deepcopy(value))
    return unit


def _step(node, part):
    if isinstance(node, list):
        return node[int(part)]
    return node[part]


def _remove(node, parts):
    try:
        for p in parts[:-1]:
            node = _step(node, p)
        last = parts[-1]
        if isinstance(node, list):
            node.pop(int(last))
        elif isinstance(node, dict):
            node.pop(last, None)
    except (KeyError, IndexError, ValueError, TypeError):
        return


def _set(node, parts, value):
    for p in parts[:-1]:
        try:
            nxt = _step(node, p)
        except (KeyError, IndexError):
            node[p] = {}
            nxt = node[p]
        node = nxt
    last = parts[-1]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value


# ---------- structural invariants (all encodings) ----------

def structural_ok(unit):
    cg = unit.get("cell-graph", {})
    cells = cg.get("cells", [])
    ids = {c.get("id") for c in cells}
    pool = unit.get("spmc-bundle", {}).get("context-pool", {}).get("fragments", [])
    frag_ids = {f.get("id") for f in pool}
    for c in cells:
        for req in c.get("requires", []):
            if req not in ids:
                return False
        for ref in c.get("context-refs", []) or []:
            if ref not in frag_ids:
                return False
    return True


# ---------- JSON encoding ----------

def validate_json(unit):
    if sorted(Draft202012Validator(SCHEMA).iter_errors(unit), key=str):
        return False
    return structural_ok(unit)


# ---------- RDF encoding (optional; needs rdflib + pyshacl) ----------

def unit_to_rdf(unit):
    import rdflib
    from rdflib import Graph, Literal, RDF, URIRef, BNode
    g = Graph()
    root = URIRef(unit.get("unit-ref", "urn:anon"))
    g.add((root, RDF.type, URIRef(WU + "WorkUnit")))

    def lit(subj, pred, value, dt=None):
        g.add((subj, URIRef(WU + pred), Literal(value, datatype=dt)))

    for k in ("unit-ref", "parent-deliverable", "bundle-hash", "tier", "acceptance-class"):
        if k in unit:
            lit(root, k, str(unit[k]))
    if "ladder-position" in unit:
        lit(root, "ladder-position", unit["ladder-position"], rdflib.XSD.integer)

    ad = unit.get("artifact-delivery")
    if ad is not None:
        adn = BNode(); g.add((root, URIRef(WU + "artifact-delivery"), adn))
        if "mode" in ad:
            lit(adn, "mode", str(ad["mode"]))
        repo = ad.get("repository")
        if repo is not None:
            rn = BNode(); g.add((adn, URIRef(WU + "repository"), rn))
            for k in ("url", "base-ref"):
                if k in repo:
                    lit(rn, k, str(repo[k]))
            integ = repo.get("integration")
            if integ is not None:
                inode = BNode(); g.add((rn, URIRef(WU + "integration"), inode))
                for k in ("method", "target-ref", "branch-name"):
                    if k in integ:
                        lit(inode, k, str(integ[k]))

    b = unit.get("spmc-bundle")
    if b is not None:
        bn = BNode(); g.add((root, URIRef(WU + "spmc-bundle"), bn))
        m = b.get("model")
        if m is not None:
            mn = BNode(); g.add((bn, URIRef(WU + "model"), mn))
            binding = m.get("binding")
            if binding is not None:
                bd = BNode(); g.add((mn, URIRef(WU + "binding"), bd))
                for k in ("provider", "model-id", "quantization", "architecture"):
                    if k in binding:
                        lit(bd, k, str(binding[k]))
                if "invocation" in binding:
                    inv = BNode(); g.add((bd, URIRef(WU + "invocation"), inv))
        cp = b.get("context-pool")
        if cp is not None:
            cpn = BNode(); g.add((bn, URIRef(WU + "context-pool"), cpn))
            for frag in cp.get("fragments", []):
                fn = BNode(); g.add((cpn, URIRef(WU + "fragment"), fn))
                if "id" in frag:
                    lit(fn, "id", frag["id"])
                if "content" in frag:
                    c = frag["content"]
                    lit(fn, "content", c if isinstance(c, str) else json.dumps(c))

    cg = unit.get("cell-graph")
    if cg is not None:
        cgn = BNode(); g.add((root, URIRef(WU + "cell-graph"), cgn))
        for cell in cg.get("cells", []):
            celln = BNode(); g.add((cgn, URIRef(WU + "cell"), celln))
            if "id" in cell:
                lit(celln, "id", cell["id"])
            for req in cell.get("requires", []):
                lit(celln, "requires", req)
            sc = cell.get("schema")
            if sc is not None:
                scn = BNode(); g.add((celln, URIRef(WU + "schema"), scn))
                if "shape-language" in sc:
                    lit(scn, "shape-language", sc["shape-language"])
                if "document" in sc:
                    d = sc["document"]
                    lit(scn, "document", d if isinstance(d, str) else json.dumps(d))
            pr = cell.get("prompt")
            if pr is not None:
                prn = BNode(); g.add((celln, URIRef(WU + "prompt"), prn))
                if "content" in pr:
                    c = pr["content"]
                    lit(prn, "content", c if isinstance(c, str) else json.dumps(c))
            for ref in cell.get("context-refs", []) or []:
                lit(celln, "context-ref", ref)
            out = cell.get("output")
            if out is not None:
                on = BNode(); g.add((celln, URIRef(WU + "output"), on))
                if "artifact-id" in out:
                    lit(on, "artifact-id", out["artifact-id"])
    return g


def validate_shacl(unit):
    from pyshacl import validate as shacl_validate
    conforms, _, _ = shacl_validate(
        unit_to_rdf(unit),
        shacl_graph=str(HERE / "work-unit.shacl.ttl"),
        shacl_graph_format="turtle",
        inference="none",
        advanced=True,
    )
    return bool(conforms) and structural_ok(unit)


def shacl_available():
    try:
        import rdflib, pyshacl  # noqa
        return True
    except Exception:
        return False


# ---------- runner ----------

def resolve_unit(vec, base):
    if "unit" in vec:
        return vec["unit"]
    if "mutate" in vec:
        return apply_mutation(base, vec["mutate"])
    raise ValueError(f"vector {vec['name']} has neither 'unit' nor 'mutate'")


def main():
    base = next(v["unit"] for v in VECTORS["vectors"] if v.get("name") == "minimal-valid")
    use_shacl = shacl_available()
    print(f"Encodings under test: JSON{' + SHACL' if use_shacl else ' (SHACL engine absent — JSON only this run)'}\n")

    failures, disagreements = [], []
    for vec in VECTORS["vectors"]:
        unit = resolve_unit(vec, base)
        json_ok = validate_json(unit)
        got_json = "valid" if json_ok else "invalid"
        row = "  {}" + f"{vec['name']:<38} expect={vec['expect']:<7} json={got_json:<7}"
        got_shacl = None
        if use_shacl:
            shacl_ok = validate_shacl(unit)
            got_shacl = "valid" if shacl_ok else "invalid"
            row += f" shacl={got_shacl:<7}"
            if json_ok != shacl_ok:
                disagreements.append(vec["name"])
        agree = got_json == vec["expect"] and (got_shacl is None or got_shacl == vec["expect"])
        mark = "ok " if (agree and vec["name"] not in disagreements) else "XX "
        print(row.format(mark) + f" ({vec['exercises']})")
        if not agree:
            failures.append(vec["name"])

    print()
    rc = 0
    if disagreements:
        print(f"ENCODINGS DISAGREE on: {disagreements} — contract incoherence. Fix a schema, not a vector.")
        rc = 1
    if failures:
        print(f"Schema disagrees with expected verdict on: {failures}")
        rc = 1
    if rc == 0:
        enc = "Both encodings agree" if use_shacl else "JSON encoding agrees"
        print(f"{enc} with all {len(VECTORS['vectors'])} vectors, and match every expected verdict.")
    return rc


# ---------- VerdictEvent (JSON encoding; SHACL pending, same vectors will govern) ----------

VE_SCHEMA = json.loads((HERE / "verdict-event.schema.json").read_text())
VE_VECTORS = json.loads((HERE / "test-vectors" / "verdict-event.vectors.json").read_text())


def validate_verdict_json(event):
    return not sorted(Draft202012Validator(VE_SCHEMA).iter_errors(event), key=str)


def run_verdict_suite():
    by_name = {v["name"]: v for v in VE_VECTORS["vectors"]}
    base = by_name["minimal-valid-inline"]["event"]
    print("\nVerdictEvent (JSON):\n")
    failures = []
    for vec in VE_VECTORS["vectors"]:
        if "event" in vec:
            event = vec["event"]
        else:
            b = by_name[vec["mutate_base"]]["event"] if "mutate_base" in vec else base
            event = apply_mutation(b, vec["mutate"])
        got = "valid" if validate_verdict_json(event) else "invalid"
        ok = got == vec["expect"]
        print(f"  {'ok ' if ok else 'XX '}{vec['name']:<38} expect={vec['expect']:<7} json={got:<7} ({vec['exercises']})")
        if not ok:
            failures.append(vec["name"])
    if failures:
        print(f"\nVerdictEvent schema disagrees on: {failures}")
        return 1
    print(f"\nVerdictEvent JSON encoding agrees with all {len(VE_VECTORS['vectors'])} vectors.")
    return 0


CM_SCHEMA = json.loads((HERE / "capability-manifest.schema.json").read_text())
CM_VECTORS = json.loads((HERE / "test-vectors" / "capability-manifest.vectors.json").read_text())


def run_manifest_suite():
    base = next(v["manifest"] for v in CM_VECTORS["vectors"] if v.get("name") == "minimal-valid")
    print("\nCapabilityManifest (JSON):\n")
    validator = Draft202012Validator(CM_SCHEMA)
    failures = []
    for vec in CM_VECTORS["vectors"]:
        m = vec["manifest"] if "manifest" in vec else apply_mutation(base, vec["mutate"])
        got = "valid" if not sorted(validator.iter_errors(m), key=str) else "invalid"
        ok = got == vec["expect"]
        print(f"  {'ok ' if ok else 'XX '}{vec['name']:<38} expect={vec['expect']:<7} json={got:<7} ({vec['exercises']})")
        if not ok:
            failures.append(vec["name"])
    if failures:
        print(f"\nCapabilityManifest schema disagrees on: {failures}")
        return 1
    print(f"\nCapabilityManifest JSON encoding agrees with all {len(CM_VECTORS['vectors'])} vectors.")
    return 0




# ---------- Reification seam (JSON; SHACL pending, same vectors will govern) ----------

UI_SCHEMA = json.loads((HERE / "ui-intent.schema.json").read_text())
UI_VECTORS = json.loads((HERE / "test-vectors" / "ui-intent.vectors.json").read_text())
RR_SCHEMA = json.loads((HERE / "reification-report.schema.json").read_text())
RR_VECTORS = json.loads((HERE / "test-vectors" / "reification-report.vectors.json").read_text())


def ui_structural_ok(intent):
    pg = intent.get("page-graph", {})
    ids = {n.get("id") for n in pg.get("nodes", [])}
    for e in pg.get("edges", []):
        if e.get("from") not in ids or e.get("to") not in ids:
            return False
    for r in pg.get("roots", []) or []:
        if r not in ids:
            return False
    return True


def run_reification_suite():
    rc = 0
    for label, schema, vectors, key, structural in (
        ("UIIntent", UI_SCHEMA, UI_VECTORS, "intent", ui_structural_ok),
        ("ReificationReport", RR_SCHEMA, RR_VECTORS, "report", None),
    ):
        base = next(v[key] for v in vectors["vectors"] if key in v)
        validator = Draft202012Validator(schema)
        print(f"\n{label} (JSON):\n")
        failures = []
        for vec in vectors["vectors"]:
            item = vec[key] if key in vec else apply_mutation(base, vec["mutate"])
            ok = not sorted(validator.iter_errors(item), key=str)
            if ok and structural:
                ok = structural(item)
            got = "valid" if ok else "invalid"
            good = got == vec["expect"]
            print(f"  {'ok ' if good else 'XX '}{vec['name']:<38} expect={vec['expect']:<7} json={got:<7} ({vec['exercises']})")
            if not good:
                failures.append(vec["name"])
        if failures:
            print(f"\n{label} schema disagrees on: {failures}")
            rc = 1
        else:
            print(f"\n{label} JSON encoding agrees with all {len(vectors['vectors'])} vectors.")
    return rc


if __name__ == "__main__":
    rc = main()
    rc = run_verdict_suite() or rc
    rc = run_manifest_suite() or rc
    rc = run_reification_suite() or rc
    sys.exit(rc)
