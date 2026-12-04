# Put the repo root on sys.path so ============================= test session starts ==============================
platform linux -- Python 3.14.4, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/cyber/portfolio/ecommerce-ops-automations
plugins: asyncio-1.4.1, anyio-4.15.1, typeguard-4.4.4
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collected 8 items / 3 errors

==================================== ERRORS ====================================
________________ ERROR collecting tests/test_order_reconcile.py ________________
/usr/local/lib/python3.14/dist-packages/_pytest/python.py:528: in importtestmodule
    mod = import_path(
/usr/local/lib/python3.14/dist-packages/_pytest/pathlib.py:640: in import_path
    importlib.import_module(module_name)
/usr/lib/python3.14/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
<frozen importlib._bootstrap>:1406: in _gcd_import
    ???
<frozen importlib._bootstrap>:1371: in _find_and_load
    ???
<frozen importlib._bootstrap>:1342: in _find_and_load_unlocked
    ???
<frozen importlib._bootstrap>:938: in _load_unlocked
    ???
/usr/local/lib/python3.14/dist-packages/_pytest/assertion/rewrite.py:185: in exec_module
    exec(co, module.__dict__)
tests/test_order_reconcile.py:3: in <module>
    from ops_automation.order_reconcile import reconcile
E     File "/home/cyber/portfolio/ecommerce-ops-automations/ops_automation/order_reconcile.py", line 19
E       return 3, describe(3, "both lists", f"could not read: {, .join(missing)}")
E                                                              ^
E   SyntaxError: f-string: expecting a valid expression after '{'
____________________ ERROR collecting tests/test_refunds.py ____________________
/usr/local/lib/python3.14/dist-packages/_pytest/python.py:528: in importtestmodule
    mod = import_path(
/usr/local/lib/python3.14/dist-packages/_pytest/pathlib.py:640: in import_path
    importlib.import_module(module_name)
/usr/lib/python3.14/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
<frozen importlib._bootstrap>:1406: in _gcd_import
    ???
<frozen importlib._bootstrap>:1371: in _find_and_load
    ???
<frozen importlib._bootstrap>:1342: in _find_and_load_unlocked
    ???
<frozen importlib._bootstrap>:938: in _load_unlocked
    ???
/usr/local/lib/python3.14/dist-packages/_pytest/assertion/rewrite.py:185: in exec_module
    exec(co, module.__dict__)
tests/test_refunds.py:1: in <module>
    from ops_automation.refunds import decide
E     File "/home/cyber/portfolio/ecommerce-ops-automations/ops_automation/refunds.py", line 26
E       return 3, describe(3, f"order {order.get(id, ?) if order else ?}",
E                                               ^
E   SyntaxError: f-string: expecting '=', or '!', or ':', or '}'
__________________ ERROR collecting tests/test_stock_sync.py ___________________
/usr/local/lib/python3.14/dist-packages/_pytest/python.py:528: in importtestmodule
    mod = import_path(
/usr/local/lib/python3.14/dist-packages/_pytest/pathlib.py:640: in import_path
    importlib.import_module(module_name)
/usr/lib/python3.14/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
<frozen importlib._bootstrap>:1406: in _gcd_import
    ???
<frozen importlib._bootstrap>:1371: in _find_and_load
    ???
<frozen importlib._bootstrap>:1342: in _find_and_load_unlocked
    ???
<frozen importlib._bootstrap>:938: in _load_unlocked
    ???
/usr/local/lib/python3.14/dist-packages/_pytest/assertion/rewrite.py:185: in exec_module
    exec(co, module.__dict__)
tests/test_stock_sync.py:1: in <module>
    from ops_automation.stock_sync import build_patch
E     File "/home/cyber/portfolio/ecommerce-ops-automations/ops_automation/stock_sync.py", line 16
E       return 3, describe(3, f"the count for {listing.get(sku, ?)}",
E                                                         ^
E   SyntaxError: f-string: expecting '=', or '!', or ':', or '}'
=========================== short test summary info ============================
ERROR tests/test_order_reconcile.py
ERROR tests/test_refunds.py
ERROR tests/test_stock_sync.py
!!!!!!!!!!!!!!!!!!! Interrupted: 3 errors during collection !!!!!!!!!!!!!!!!!!!!
============================== 3 errors in 0.25s =============================== works from a clean clone without installing the package.
# Without this, pytest inserts only tests/ and  fails - measured 2026-12-04.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
