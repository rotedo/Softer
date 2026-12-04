"""a local 'import x' inside api.handle must not hide a module imported at the top (caused UnboundLocalError on Narratives)"""
import ast
t = ast.parse(open("api.py").read())
top = {a.asname or a.name for n in t.body if isinstance(n, ast.Import) for a in n.names}
bad = [(a.name, n.lineno) for f in ast.walk(t) if isinstance(f, ast.FunctionDef) for n in ast.walk(f) if isinstance(n, ast.Import) for a in n.names if (a.asname or a.name) in top]
assert not bad, bad
import tempfile, os, store, api, news
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
news.narratives = lambda: [{"name": "AI"}]
api.auth.ok = getattr(api.auth, "ok", None)
print("API NAMES OK")
