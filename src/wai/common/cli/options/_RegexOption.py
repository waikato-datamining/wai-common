import re
from typing import Any, Match, Optional, Tuple

from ...meta import non_default_kwargs
from ...meta.code_repr import CodeRepresentation, from_init
from .._typing import OptionsList
from ._Option import Option


class RegexOption(Option):
    """
    An option whose argument must match the entire pattern. Its value is
    a tuple containing the full match followed by the captured groups.
    Unmatched optional groups are None.
    """
    def __init__(self,
                 *flags: str,
                 pattern: str,
                 required: bool = ...,
                 metavar: str = ...,
                 help: str = ...):
        code_representation: CodeRepresentation = from_init(self, locals())
        self._pattern = re.compile(pattern)
        super().__init__(code_representation,
                         *flags,
                         **non_default_kwargs(RegexOption.__init__, locals()))

    def __eq__(self, other) -> bool:
        return isinstance(other, RegexOption) and self._pattern == other._pattern and super().__eq__(other)

    def _match(self, namespace_value: str) -> Match[str]:
        match = self._pattern.fullmatch(namespace_value)
        if match is None:
            raise ValueError(f"Expected a full match for {self._pattern.pattern!r}")
        return match

    def _namespace_value_to_internal_value(self, namespace_value: str) -> Tuple[Optional[str], ...]:
        match = self._match(namespace_value)
        return (match.group(0),) + match.groups()

    def _internal_value_to_namespace_value(self, internal_value: tuple) -> str:
        return internal_value[0]

    def _namespace_value_to_options_list(self, namespace_value: str) -> OptionsList:
        return [self.flags[0], self._match(namespace_value).group(0)]

    def _validate_internal_value(self, internal_value: Any):
        if not isinstance(internal_value, tuple) or not internal_value:
            raise TypeError("Regex option expects a non-empty tuple of groups")
        if self._namespace_value_to_internal_value(internal_value[0]) != internal_value:
            raise ValueError("Capture groups do not match the full value")

    def _validate_namespace_value(self, namespace_value: Any):
        if not isinstance(namespace_value, str):
            raise TypeError("Regex option expects a string argument")
