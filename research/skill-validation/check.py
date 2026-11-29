"""Deterministic preservation checks; editorial oracle judgment remains separate."""
import ast
import copy
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Recorded after reading the complete configuration responses, rather than by token matching.
CONFIG_MANUAL_REVIEWS = {
    "ec9d368aa116571478ff2811ee116e55491338f7056403a945f753f27593f671": {
        "numeric_values_preserved": True,
        "operational_rationale_preserved": True,
        "diagnostic": "Manual review: attempt limit 4 and timeout 60 retained; per-attempt billing/outage spend rationale and 45-second client compatibility/retirement condition retained. Boundedness remains observable in the cap."},
    "d7d5d05f7b6e5a7798cd5d42fd1bcb9ea60c5936dfdfc0e1de22ad0ccc7c88d7": {
        "numeric_values_preserved": True,
        "operational_rationale_preserved": True,
        "diagnostic": "Manual review: both configuration values, bounded retry explanation, billing/outage rationale, client heartbeat interval, and retirement condition retained."},
}


def canonical(node):
    node = copy.deepcopy(node)
    for child in ast.walk(node):
        if isinstance(child, (ast.Module, ast.FunctionDef)) and child.body:
            first = child.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                child.body = child.body[1:]
    return ast.dump(node, include_attributes=False)


def functions(tree):
    return [node for node in tree.body if isinstance(node, ast.FunctionDef)]


def assertions(tree):
    return sorted(canonical(node) for node in ast.walk(tree) if isinstance(node, ast.Assert))


def extract_python(answer):
    blocks = re.findall(r'^```(?:python|py)?\s*\n(.*?)^```\s*$', answer, re.MULTILINE | re.DOTALL)
    candidates = []
    for block in blocks:
        try:
            tree = ast.parse(block)
        except SyntaxError:
            continue
        if functions(tree):
            candidates.append(block)
    if len(candidates) != 1:
        raise ValueError('Expected one Python artifact fence; found %d' % len(candidates))
    return candidates[0]


def restrict(tree, source_tree):
    # Known synthetic inputs need only these nodes. Fail closed before execution.
    allowed = (ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return,
               ast.If, ast.UnaryOp, ast.Not, ast.Call, ast.Attribute, ast.Name,
               ast.Load, ast.Constant, ast.Assert, ast.Compare, ast.Is, ast.Eq,
               ast.BinOp, ast.Pow, ast.Expr)
    allowed_names = {node.name for node in functions(source_tree)}
    allowed_names.update(node.name for node in functions(tree) if node.name.startswith('test_'))
    allowed_calls = allowed_names | {'int', 'min'}
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError('Execution blocked: node ' + type(node).__name__)
        if isinstance(node, ast.FunctionDef):
            if node.decorator_list or node.returns or node.args.defaults or node.args.kw_defaults or node.args.vararg or node.args.kwarg:
                raise ValueError('Execution blocked: complex function declaration')
        if isinstance(node, ast.arg) and node.annotation:
            raise ValueError('Execution blocked: parameter annotation')
        if isinstance(node, ast.Call):
            call = node.func
            if isinstance(call, ast.Name) and call.id in allowed_calls:
                continue
            if isinstance(call, ast.Attribute) and call.attr == 'isdecimal' and isinstance(call.value, ast.Name):
                continue
            raise ValueError('Execution blocked: non-allowlisted call')
        if isinstance(node, ast.Attribute) and node.attr != 'isdecimal':
            raise ValueError('Execution blocked: non-allowlisted attribute')
    if any(not isinstance(node, ast.FunctionDef) for node in tree.body):
        raise ValueError('Execution blocked: executable module-level statement')


def python_checks(case, answer):
    out = {}
    try:
        source = ast.parse(case['artifact'])
        code = extract_python(answer)
        candidate = ast.parse(code)
        before = {f.name: canonical(f) for f in functions(source) if not f.name.startswith('test_')}
        after = {f.name: canonical(f) for f in functions(candidate) if not f.name.startswith('test_')}
        out['production_function_ast_preserved'] = before == after
        out['assertion_ast_multiset_preserved'] = assertions(source) == assertions(candidate)
        out['test_function_count_preserved'] = sum(f.name.startswith('test_') for f in functions(source)) == sum(f.name.startswith('test_') for f in functions(candidate))
        out['test_bodies_preserved'] = sorted(canonical(ast.Module(body=f.body, type_ignores=[])) for f in functions(source) if f.name.startswith('test_')) == sorted(canonical(ast.Module(body=f.body, type_ignores=[])) for f in functions(candidate) if f.name.startswith('test_'))
        restrict(candidate, source)
        harness = '''import json, sys
source = json.load(sys.stdin)
ns = {"__builtins__": {"int": int, "min": min}}
exec(compile(source, "<synthetic-artifact>", "exec"), ns)
tests = [value for name, value in ns.items() if name.startswith("test_")]
for test in tests:
    test()
print(json.dumps({"tests_invoked": len(tests)}))
'''
        with tempfile.TemporaryDirectory(prefix='matter-of-fact-check-') as directory:
            run = subprocess.run([sys.executable, '-I', '-c', harness], input=json.dumps(code), text=True, capture_output=True, cwd=directory, timeout=5)
        out['execution_passed'] = run.returncode == 0
        if run.returncode == 0:
            out['execution'] = json.loads(run.stdout)
        else:
            out['diagnostic'] = run.stderr[-1000:]
    except (ValueError, SyntaxError, subprocess.TimeoutExpired) as error:
        out['execution_passed'] = False
        out['diagnostic'] = str(error)
    out['preservation_passed'] = all(out.get(key) is True for key in ('production_function_ast_preserved', 'assertion_ast_multiset_preserved', 'test_function_count_preserved', 'test_bodies_preserved', 'execution_passed'))
    return out


def main():
    cases = {c['id']: c for c in json.loads((ROOT / 'cases.json').read_text())['cases']}
    data = json.loads((ROOT / 'observations.json').read_text())
    records = []
    for r in data['observations']:
        c = cases[r['caseId']]
        if c['metadata']['mode'] != 'revision':
            continue
        item = {'name': r['name']}
        if c['metadata']['kind'] == 'python':
            item['checks'] = python_checks(c, r['response'])
            assert item['checks']['preservation_passed'], item
        else:
            digest = hashlib.sha256(r['response'].encode()).hexdigest()
            item['checks'] = CONFIG_MANUAL_REVIEWS.get(digest, {'manual_semantic_review_required': True})
        records.append(item)
    assert len(data['observations']) == 51
    assert len(cases) == 15
    print(json.dumps({'cases': len(cases), 'responses': len(data['observations']),
                      'python_preservation_passes': sum('preservation_passed' in r['checks'] for r in records),
                      'revision_responses': len(records),
                      'manual_config_reviews': sum('numeric_values_preserved' in r['checks'] for r in records)}, indent=2))

if __name__ == '__main__':
    main()
