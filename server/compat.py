"""Restore AST helpers removed in Python 3.14.

Werkzeug 2.2.2 builds routes with ast.Str. Pytest 7.2.0 rewrites
assertions with ast.Str, ast.Num, and ast.NameConstant. This lab pins
both packages, so those names are put back before either one imports.
"""

import ast
import sys


def install():
    if sys.version_info < (3, 14):
        return

    if not hasattr(ast, "Str"):

        class _LegacyStr(ast.Constant):
            def __init__(self, value=None, s=None, kind=None):
                if s is not None:
                    value = s
                super().__init__(value, kind)
                self.s = value

        ast.Str = _LegacyStr

    if not hasattr(ast, "Num"):

        class _LegacyNum(ast.Constant):
            def __init__(self, n, kind=None):
                super().__init__(n, kind)
                self.n = n

        ast.Num = _LegacyNum

    if not hasattr(ast, "NameConstant"):

        class _LegacyNameConstant(ast.Constant):
            def __init__(self, value, kind=None):
                super().__init__(value, kind)

        ast.NameConstant = _LegacyNameConstant

    if not hasattr(ast, "Bytes"):

        class _LegacyBytes(ast.Constant):
            def __init__(self, s, kind=None):
                super().__init__(s, kind)
                self.s = s

        ast.Bytes = _LegacyBytes


install()
