from dataclasses import dataclass
from typing import ClassVar, Self

from mypy.checker import TypeChecker
from mypy.nodes import Context, Decorator, Expression, MypyFile, Statement
from mypy.plugin import FunctionContext, MethodContext
from mypy.types import Type


@dataclass(frozen=True)
class DecoratorContext:
    _cache: ClassVar[dict[str, dict[int, Decorator]]] = {}

    ctx: MethodContext | FunctionContext
    checker: TypeChecker
    decorator: Decorator

    @classmethod
    def _update_decorator_owners(cls, stmts: list[Statement], owners: dict[int, Decorator]) -> None:
        for s in stmts:
            if isinstance(s, Decorator):
                for d in s.decorators:
                    owners[id(d)] = s

    @classmethod
    def _find_decorator_owner(cls, checker: TypeChecker, expr: Context) -> Decorator | None:
        tree: MypyFile = checker.tree
        index = cls._cache.get(tree.fullname)
        if index is None:
            owners: dict[int, Decorator] = {}
            cls._update_decorator_owners(tree.defs, owners)
            index = cls._cache[tree.fullname] = owners
        return index.get(id(expr))

    @classmethod
    def from_context(cls, ctx: MethodContext | FunctionContext) -> Self | None:
        if (
            isinstance(ctx.api, TypeChecker)
            and isinstance(ctx.context, Expression)
            and (decorator := cls._find_decorator_owner(ctx.api, ctx.context)) is not None
        ):
            return cls(ctx, ctx.api, decorator)
        return None

    @property
    def default_return_type(self) -> Type:
        return self.ctx.default_return_type
