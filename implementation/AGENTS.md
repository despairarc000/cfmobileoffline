# Implementation workspace

This directory is intentionally a scaffold on `main`. Do not place an APK, `libil2cpp.so`, `global-metadata.dat`, private keystore, or extracted vendor asset bundle here. Version-specific native source, patch specs, scripts, tests, and reports belong on a versioned implementation branch.

Use separate subdirectories for `native`, `termux`, `tests`, and `research` when a branch needs them. Every patch must state the analyzed build identity, ABI, exact offset or method mapping, expected original bytes, replacement bytes, rollback behavior, and runtime limitations.
