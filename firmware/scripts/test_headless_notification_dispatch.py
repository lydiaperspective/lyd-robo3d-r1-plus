#!/usr/bin/env python3
"""Exercise the patched headless notification dispatch on a host C++ compiler.

This verifies the exact two functions extracted from the pinned Marlin source
route RAM vs program-memory strings to the correct handler. The real AVR build
and a supervised physical test are still required.
"""
import pathlib
import re
import subprocess
import sys
import tempfile

src = pathlib.Path(sys.argv[1]) / "Marlin" / "src" / "lcd" / "marlinui.cpp"
headless = src.read_text().split("#else // !HAS_STATUS_MESSAGE", 1)[1].split(
    "#endif // !HAS_STATUS_MESSAGE", 1
)[0]
methods = []
for method in ("_set_status", "_set_alert"):
    match = re.search(r"void MarlinUI::" + method + r"\([^\n]+\) \{\n.*?\n  \}", headless, re.S)
    if not match:
        raise SystemExit(f"Missing headless method {method}")
    methods.append(match.group())
stub = r"""
#include <cstdint>
#include <cassert>
static int route;
static const char *received;
class MarlinUI {
public:
    static void host_notify(const char *p) { route = 1; received = p; }
    static void host_notify_P(const char *p) { route = 2; received = p; }
    static void _set_status(const char *ustr, bool persist, bool pgm);
    static void _set_alert(const char *ustr, int8_t level, bool pgm);
};
"""
main = r"""
int main() {
    const char buffer[] = "Settings Stored";
    MarlinUI::_set_status(buffer, false, false);
    assert(route == 1 && received == buffer);
    MarlinUI::_set_status(buffer, false, true);
    assert(route == 2 && received == buffer);
    MarlinUI::_set_alert(buffer, 0, false);
    assert(route == 1 && received == buffer);
    MarlinUI::_set_alert(buffer, 0, true);
    assert(route == 2 && received == buffer);
}
"""
with tempfile.TemporaryDirectory() as temp:
    code = pathlib.Path(temp) / "test.cpp"
    binary = pathlib.Path(temp) / "test"
    code.write_text(stub + "\n".join(methods) + main)
    subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", str(code), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], cwd=temp, check=True)
print("Headless notification RAM/flash dispatch tests passed.")
