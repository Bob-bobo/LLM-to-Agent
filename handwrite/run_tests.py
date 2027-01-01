"""一键运行所有手撕脚本的自测。用法：python run_tests.py"""
import importlib.util
import glob
import os

here = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(here, '0*.py')))
for f in files:
    spec = importlib.util.spec_from_file_location('hw_' + os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.selftest()
print('\nALL HANDWRITE TESTS PASSED ✅ (%d 个)' % len(files))