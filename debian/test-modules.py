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

check("re non-ASCII", re.search("l", "h\xe4l").span() == (2, 3))
check("re.sub with empty matches", re.sub("x*", "-", "abc") == "-a-b-c-")
check("re.findall with empty matches", re.findall("b*", "abb") == ["", "bb", ""])
check("re optional group", re.match("(a)|(b)", "a").groups() == ("a", None))
check("os built-in functions", hasattr(os, "ilistdir") and hasattr(os, "statvfs"))
check("os.walk", len(list(os.walk(top))) > 5)

import hashlib
import heapq
import random

check("random.randrange with a step", random.randrange(5, 10, 5) == 5)
check("random.randrange down", random.randrange(10, 9, -1) == 10)
check("random.randrange with a large number", 0 <= random.randrange(1 << 40) < 1 << 40)
check("hashlib.sha512", type(hashlib.sha512(b"a").digest()) is bytes)
check("heapq", heapq.nlargest(2, [1, 5, 3]) == [5, 3])

import select
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM, 0)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 28561))
server.listen(1)
poll = select.poll()
poll.register(server, select.POLLIN)
check("poll without data", poll.poll(10) == [])
with socket.socket() as client:
    client.connect(("127.0.0.1", 28561))
    check("poll with data", [r[0] for r in poll.poll(1000)] == [server])
server.close()

for name in failed:
    print("FAILED:", name)
sys.exit(1 if failed else 0)
