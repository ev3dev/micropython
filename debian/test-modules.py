# Imports every module in the folder and checks that the patched ones work.
import sys
import os

top = sys.argv[1]
failed = []


def check(name, ok):
    if not ok:
        failed.append(name)


def names(path, prefix=""):
    for entry in sorted(os.ilistdir(path)):
        name = entry[0]
        if entry[1] == 0x4000:
            yield from names(path + "/" + name, prefix + name + ".")
        elif name == "__init__.mpy":
            yield prefix[:-1]
        elif name.endswith(".mpy") and name != "__main__.mpy":
            yield prefix + name[:-4]


count = 0
for name in names(top):
    try:
        __import__(name)
        count += 1
    except Exception as e:
        failed.append("import %s: %s %s" % (name, type(e).__name__, e))
print(count, "modules imported")

import re

check("re back-reference", re.sub(r"(a)b", r"\1c", "abab") == "acac")
check("re non-ASCII", re.search("l", "h\xe4l").span() == (2, 3))
check("re empty match", re.sub("x*", "-", "abc") == "-a-b-c-")
check("re optional group", re.match("(a)|(b)", "a").groups() == ("a", None))
check("os built-in functions", hasattr(os, "ilistdir") and hasattr(os, "statvfs"))
check("os.environ", os.environ.get("PATH") == os.getenv("PATH"))
check("os.walk", len(list(os.walk(top))) > 5)

for name in failed:
    print("FAILED:", name)
sys.exit(1 if failed else 0)
