import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import auth
os.environ["ADMIN_PASSWORD"] = "correct horse battery"
# 5 wrong guesses from one address -> blocked, even with the right password after
for _ in range(5): assert auth.login("bad", "1.1.1.1") is None
assert auth.limited("1.1.1.1") and auth.login("correct horse battery", "1.1.1.1") is None
# guessing from many addresses: blocked after 40 in total
for i in range(40): auth.login("bad", "9.9.%d.%d" % (i // 250, i % 250))
assert auth.limited("7.7.7.7")
auth._FAILS.clear()
assert auth.login("correct horse battery", "2.2.2.2")
import web
src = open("web.py").read()
assert "def _ip" in src and 'peer in ("127.0.0.1", "::1")' in src and "X-Frame-Options" in src
assert src.count("not self._authed()") >= 2
print("SECURITY OK")
