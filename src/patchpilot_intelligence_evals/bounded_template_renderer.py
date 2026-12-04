"""Bounded renderer for the two pinned SmolLM3 chat templates.

The interpreter accepts one closed Jinja subset. It has no filesystem,
environment, network, subprocess, import, reflection, host-clock, host-timezone,
or host-locale access. A clock value is returned only for the one approved
format on an explicit policy object.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any

EMBEDDED_TEMPLATE_SHA256 = "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"
STANDALONE_TEMPLATE_SHA256 = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
PINNED_TEMPLATE_SHA256 = frozenset({EMBEDDED_TEMPLATE_SHA256, STANDALONE_TEMPLATE_SHA256})
APPROVED_CLOCK_FORMAT = "%d %B %Y"
APPROVED_CLOCK_OUTPUT = "01 January 2026"
_MESSAGE_LIMIT = 8
_TEXT_LIMIT = 2_000
_TOOL_LIMIT = 4
_METHODS = frozenset({"lstrip", "replace", "rstrip"})
_FILTERS = frozenset({"tojson"})
_TESTS = frozenset({"defined", "string"})
_KEYWORDS = frozenset(
    {"and", "elif", "else", "false", "if", "in", "is", "none", "not", "or", "true"}
)
_CONTROL_TOKENS = (
    "<|im_start|>",
    "<|im_end|>",
    "</tool_call>",
    "</think>",
    "</tools>",
    "</code>",
    "<tool_call>",
    "<think>",
    "<tools>",
    "<code>",
)
_Node = tuple[Any, ...]


class BoundedTemplateError(ValueError):
    """One closed renderer failure. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class ClockPolicy:
    """An explicit clock value. The host clock is never consulted."""

    adopted: bool
    instant: str
    timezone: str
    locale: str
    approved_format: str
    output: str


EVALUATED_CLOCK = ClockPolicy(
    adopted=False,
    instant="2026-01-01T00:00:00Z",
    timezone="UTC",
    locale="C",
    approved_format=APPROVED_CLOCK_FORMAT,
    output=APPROVED_CLOCK_OUTPUT,
)


class _Undefined:
    """A missing name. It is false and cannot be rendered."""

    def __bool__(self) -> bool:
        return False

    def __str__(self) -> str:
        raise BoundedTemplateError("rendering-failure")


class _Namespace:
    """One Jinja namespace. Attribute writes stay on this object."""

    def __init__(self, values: dict[str, Any]) -> None:
        self.values = dict(values)


class _Trace:
    def __init__(self) -> None:
        self.functions: list[str] = []
        self.methods: list[str] = []
        self.filters: list[str] = []
        self.branches: list[str] = []

    def add(self, bucket: list[str], value: str) -> None:
        if value not in bucket:
            bucket.append(value)


def template_sha256(template: str) -> str:
    """SHA-256 of the exact UTF-8 bytes. The text is not normalized."""
    return hashlib.sha256(template.encode("utf-8")).hexdigest()


def render_bounded(
    template: str,
    messages: list[dict[str, Any]],
    *,
    tools: list[dict[str, Any]] | None = None,
    add_generation_prompt: bool = True,
    enable_thinking: bool | None = None,
    clock: ClockPolicy | None = None,
) -> dict[str, Any]:
    """Render one bounded template. Unknown syntax and unknown calls fail."""
    _check_inputs(messages, tools, add_generation_prompt, enable_thinking, clock)
    program = _parse_template(template)
    env: dict[str, Any] = {"add_generation_prompt": add_generation_prompt, "messages": messages}
    if tools is not None:
        env["tools"] = tools
    if enable_thinking is not None:
        env["enable_thinking"] = enable_thinking
    trace = _Trace()
    rendered = _render(program, env, clock, trace)
    return _result(rendered, trace)


def render_pinned(
    template: str,
    messages: list[dict[str, Any]],
    *,
    tools: list[dict[str, Any]] | None = None,
    add_generation_prompt: bool = True,
    enable_thinking: bool | None = None,
    clock: ClockPolicy | None = None,
) -> dict[str, Any]:
    """Render one pinned template. Any other byte string is refused."""
    observed = template_sha256(template)
    if observed not in PINNED_TEMPLATE_SHA256:
        raise BoundedTemplateError("identity-mismatch")
    result = render_bounded(
        template,
        messages,
        tools=tools,
        add_generation_prompt=add_generation_prompt,
        enable_thinking=enable_thinking,
        clock=clock,
    )
    result["templateSha256"] = observed
    return result


def static_constructs(template: str) -> dict[str, bool]:
    """Return the construct names present in one template."""
    found = {
        "attribute": False,
        "boolean-and": False,
        "boolean-not": False,
        "boolean-or": False,
        "call": False,
        "comment": False,
        "comparison": False,
        "concatenation": False,
        "filter-tojson": False,
        "for": False,
        "if": False,
        "if-expression": False,
        "index": False,
        "membership": False,
        "method-lstrip": False,
        "method-replace": False,
        "method-rstrip": False,
        "namespace": False,
        "output": False,
        "raise-exception": False,
        "set-attribute": False,
        "set-name": False,
        "slice": False,
        "strftime-now": False,
        "test-defined": False,
        "test-string": False,
    }
    if "{#" in template:
        found["comment"] = True
    _walk(found, _parse_template(template))
    return found


def control_token_sequence(text: str) -> list[str]:
    """Return control tokens in left-to-right order. This is not tokenization."""
    found: list[str] = []
    index = 0
    while index < len(text):
        matched = next((token for token in _CONTROL_TOKENS if text.startswith(token, index)), "")
        if matched:
            found.append(matched)
            index += len(matched)
            continue
        index += 1
    return found


def _check_inputs(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None,
    add_generation_prompt: bool,
    enable_thinking: bool | None,
    clock: ClockPolicy | None,
) -> None:
    if not isinstance(add_generation_prompt, bool):
        raise BoundedTemplateError("input-bound")
    if enable_thinking is not None and not isinstance(enable_thinking, bool):
        raise BoundedTemplateError("input-bound")
    if clock is not None and (
        clock.approved_format != APPROVED_CLOCK_FORMAT or clock.output != APPROVED_CLOCK_OUTPUT
    ):
        raise BoundedTemplateError("clock-format-denied")
    if not isinstance(messages, list) or len(messages) > _MESSAGE_LIMIT:
        raise BoundedTemplateError("input-bound")
    for message in messages:
        if not isinstance(message, dict):
            raise BoundedTemplateError("input-bound")
        content = message.get("content", "")
        if isinstance(content, str) and len(content) > _TEXT_LIMIT:
            raise BoundedTemplateError("input-bound")
    if tools is None:
        return
    if not isinstance(tools, list) or len(tools) > _TOOL_LIMIT:
        raise BoundedTemplateError("input-bound")
    for tool in tools:
        if not isinstance(tool, dict):
            raise BoundedTemplateError("input-bound")


def _result(rendered: str, trace: _Trace) -> dict[str, Any]:
    encoded = rendered.encode("utf-8")
    return {
        "branches": list(trace.branches),
        "clockFormats": [APPROVED_CLOCK_FORMAT] if "strftime_now" in trace.functions else [],
        "clockInvoked": "strftime_now" in trace.functions,
        "controlTokens": control_token_sequence(rendered),
        "dateString": _line_value(rendered, "Today Date: "),
        "filters": list(trace.filters),
        "functions": list(trace.functions),
        "metadataPresent": "## Metadata\n" in rendered,
        "methods": list(trace.methods),
        "outputBytes": len(encoded),
        "outputSha256": hashlib.sha256(encoded).hexdigest(),
        "outputText": rendered,
        "reasoningModeLine": _line_value(rendered, "Reasoning Mode: "),
        "status": "rendered",
        "toolsHeaderPresent": "### Tools\n" in rendered,
    }


def _line_value(text: str, marker: str) -> str | None:
    index = text.find(marker)
    if index < 0:
        return None
    line = text[index + len(marker) :].split("\n", 1)[0]
    if marker == "Reasoning Mode: " and line not in {"/think", "/no_think"}:
        raise BoundedTemplateError("rendering-failure")
    if marker == "Today Date: " and line != APPROVED_CLOCK_OUTPUT:
        raise BoundedTemplateError("rendering-failure")
    return line


def _parse_template(template: str) -> list[_Node]:
    try:
        return _Parser(_blocks(template)).parse_body(frozenset())
    except BoundedTemplateError:
        raise
    except (IndexError, KeyError, TypeError, ValueError) as exc:
        raise BoundedTemplateError("unsupported-template-language") from exc


def _blocks(template: str) -> list[_Node]:
    blocks: list[_Node] = []
    index = 0
    length = len(template)
    while index < length:
        start = template.find("{", index)
        if start < 0:
            blocks.append(("text", template[index:], False, False))
            break
        if start > index:
            blocks.append(("text", template[index:start], False, False))
        if start + 1 >= length or template[start + 1] not in {"%", "{", "#"}:
            raise BoundedTemplateError("unsupported-template-language")
        kind = template[start + 1]
        cursor = start + 2
        lstrip = False
        if cursor < length and template[cursor] == "-":
            lstrip = True
            cursor += 1
        closer = {"%": "%}", "{": "}}", "#": "#}"}[kind]
        end, rstrip = _find_closer(template, cursor, closer)
        inner_end = end - 1 if rstrip else end
        inner = template[cursor:inner_end].strip()
        index = end + len(closer)
        if kind == "#":
            blocks.append(("text", "", lstrip, rstrip))
        else:
            blocks.append(("expr" if kind == "{" else "stmt", inner, lstrip, rstrip))
    return blocks


def _find_closer(template: str, start: int, closer: str) -> tuple[int, bool]:
    quote: str | None = None
    escape = False
    index = start
    while index < len(template):
        char = template[index]
        if quote is not None:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote:
                quote = None
            index += 1
            continue
        if char in {"'", '"'}:
            quote = char
            index += 1
            continue
        if template.startswith(closer, index):
            rstrip = index > start and template[index - 1] == "-"
            return index, rstrip
        index += 1
    raise BoundedTemplateError("unsupported-template-language")


class _Parser:
    def __init__(self, blocks: list[_Node]) -> None:
        self.blocks = blocks
        self.index = 0
        self.serial = 0

    def parse_body(self, stop: frozenset[str]) -> list[_Node]:
        nodes: list[_Node] = []
        while self.index < len(self.blocks):
            kind, payload, lstrip, rstrip = self.blocks[self.index]
            if kind == "text":
                nodes.append(("text", payload, lstrip, rstrip))
                self.index += 1
                continue
            if kind == "expr":
                nodes.append(("output", _expression(str(payload)), lstrip, rstrip))
                self.index += 1
                continue
            keyword = str(payload).split(None, 1)[0] if payload else ""
            if keyword in stop:
                return nodes
            self.index += 1
            if keyword == "if":
                nodes.append(self._parse_if(str(payload), bool(lstrip), bool(rstrip)))
            elif keyword == "for":
                nodes.append(self._parse_for(str(payload), bool(lstrip), bool(rstrip)))
            elif keyword == "set":
                nodes.append(("set", _assignment(str(payload)), lstrip, rstrip))
            else:
                raise BoundedTemplateError("unsupported-template-language")
        if stop:
            raise BoundedTemplateError("unsupported-template-language")
        return nodes

    def _next_id(self) -> int:
        self.serial += 1
        return self.serial

    def _parse_if(self, header: str, lstrip: bool, rstrip: bool) -> _Node:
        condition_text = header.removeprefix("if").strip()
        condition = _expression(condition_text)
        body = self.parse_body(frozenset({"elif", "else", "endif"}))
        first = body
        _mark_open(first, rstrip)
        arms: list[tuple[str, _Node, list[_Node]]] = []
        else_body: list[_Node] = []
        while self.index < len(self.blocks):
            kind, payload, left, right = self.blocks[self.index]
            if kind != "stmt":
                break
            word = str(payload).split(None, 1)[0]
            if word == "elif":
                self.index += 1
                _mark_close(body, bool(left))
                elif_text = str(payload).removeprefix("elif").strip()
                arm = self.parse_body(frozenset({"elif", "else", "endif"}))
                _mark_open(arm, bool(right))
                arms.append((elif_text, _expression(elif_text), arm))
                body = arm
            elif word == "else":
                self.index += 1
                _mark_close(body, bool(left))
                else_body = self.parse_body(frozenset({"endif"}))
                _mark_open(else_body, bool(right))
                body = else_body
            elif word == "endif":
                self.index += 1
                _mark_close(body, bool(left))
                return (
                    "if",
                    self._next_id(),
                    condition_text,
                    condition,
                    first,
                    arms,
                    else_body,
                    lstrip,
                    right,
                )
            else:
                break
        raise BoundedTemplateError("unsupported-template-language")

    def _parse_for(self, header: str, lstrip: bool, rstrip: bool) -> _Node:
        match = re.fullmatch(r"for\s+([A-Za-z_][A-Za-z0-9_]*)\s+in\s+(.+)", header.strip())
        if match is None:
            raise BoundedTemplateError("unsupported-template-language")
        body = self.parse_body(frozenset({"endfor"}))
        _mark_open(body, rstrip)
        if self.index >= len(self.blocks):
            raise BoundedTemplateError("unsupported-template-language")
        kind, payload, left, right = self.blocks[self.index]
        if kind != "stmt" or str(payload).split(None, 1)[0] != "endfor":
            raise BoundedTemplateError("unsupported-template-language")
        self.index += 1
        _mark_close(body, bool(left))
        return (
            "for",
            self._next_id(),
            match.group(1),
            match.group(2).strip(),
            _expression(match.group(2)),
            body,
            lstrip,
            right,
        )


def _mark_open(body: list[_Node], rstrip: bool) -> None:
    if rstrip and body and body[0][0] == "text":
        body[0] = ("text", str(body[0][1]).lstrip(), False, False)


def _mark_close(body: list[_Node], lstrip: bool) -> None:
    if lstrip and body and body[-1][0] == "text":
        body[-1] = ("text", str(body[-1][1]).rstrip(), False, False)


def _assignment(header: str) -> tuple[_Node, _Node]:
    body = header.removeprefix("set").strip()
    target_text, expr = _split_assignment(body)
    target = target_text.strip()
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", target):
        return (("name", target), _expression(expr.strip()))
    attribute = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)", target)
    if attribute is None:
        raise BoundedTemplateError("unsupported-template-language")
    return (("attr", attribute.group(1), attribute.group(2)), _expression(expr.strip()))


def _split_assignment(body: str) -> tuple[str, str]:
    quote: str | None = None
    escape = False
    index = 0
    while index < len(body):
        char = body[index]
        if quote is not None:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote:
                quote = None
            index += 1
            continue
        if char in {"'", '"'}:
            quote = char
            index += 1
            continue
        if body.startswith(("==", "!="), index):
            index += 2
            continue
        if char == "=":
            return body[:index], body[index + 1 :]
        index += 1
    raise BoundedTemplateError("unsupported-template-language")


def _expression(text: str) -> _Node:
    parser = _Expr(_tokenize(text))
    node = parser.parse_if()
    if parser.index != len(parser.tokens):
        raise BoundedTemplateError("unsupported-template-language")
    return node


def _tokenize(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    index = 0
    while index < len(text):
        if text[index].isspace():
            index += 1
            continue
        if text[index] in {"'", '"'}:
            value, index = _string(text, index)
            tokens.append(("string", value))
            continue
        if text.startswith(("==", "!="), index):
            tokens.append(("op", text[index : index + 2]))
            index += 2
            continue
        if text[index] in "()[].,|:+-=":
            tokens.append(("punct", text[index]))
            index += 1
            continue
        if text[index].isdigit():
            end = index + 1
            while end < len(text) and text[end].isdigit():
                end += 1
            tokens.append(("number", text[index:end]))
            index = end
            continue
        if text[index].isalpha() or text[index] == "_":
            end = index + 1
            while end < len(text) and (text[end].isalnum() or text[end] == "_"):
                end += 1
            tokens.append(("name", text[index:end]))
            index = end
            continue
        raise BoundedTemplateError("unsupported-template-language")
    return tokens


def _string(text: str, start: int) -> tuple[str, int]:
    quote = text[start]
    index = start + 1
    chars: list[str] = []
    while index < len(text):
        char = text[index]
        if char == "\\":
            if index + 1 >= len(text):
                raise BoundedTemplateError("unsupported-template-language")
            escaped = text[index + 1]
            chars.append(
                {"n": "\n", "t": "\t", "\\": "\\", "'": "'", '"': '"'}.get(escaped, escaped)
            )
            index += 2
            continue
        if char == quote:
            return "".join(chars), index + 1
        chars.append(char)
        index += 1
    raise BoundedTemplateError("unsupported-template-language")


class _Expr:
    def __init__(self, tokens: list[tuple[str, str]]) -> None:
        self.tokens = tokens
        self.index = 0

    def parse_if(self) -> _Node:
        node = self.parse_or()
        if self._matches("name", "if"):
            condition = self.parse_or()
            self._expect_name("else")
            return ("ifexp", node, condition, self.parse_if())
        return node

    def parse_or(self) -> _Node:
        node = self.parse_and()
        while self._matches("name", "or"):
            node = ("or", node, self.parse_and())
        return node

    def parse_and(self) -> _Node:
        node = self.parse_not()
        while self._matches("name", "and"):
            node = ("and", node, self.parse_not())
        return node

    def parse_not(self) -> _Node:
        if self._matches("name", "not"):
            return ("not", self.parse_not())
        return self.parse_comparison()

    def parse_comparison(self) -> _Node:
        node = self.parse_sum()
        if self._matches("name", "is"):
            negated = self._matches("name", "not")
            name = self._take("name")
            if name not in _TESTS:
                raise BoundedTemplateError("unsupported-template-language")
            return ("test", node, name, negated)
        if self._matches("name", "in"):
            return ("in", node, self.parse_sum())
        if self._matches("name", "not") and self._matches("name", "in"):
            return ("not", ("in", node, self.parse_sum()))
        token = self._peek()
        if token is not None and token[0] == "op":
            operator = self._take("op")
            return ("cmp", operator, node, self.parse_sum())
        return node

    def parse_sum(self) -> _Node:
        node = self.parse_filter()
        while self._matches("punct", "+"):
            node = ("add", node, self.parse_filter())
        return node

    def parse_filter(self) -> _Node:
        node = self.parse_unary()
        while self._matches("punct", "|"):
            name = self._take("name")
            if name not in _FILTERS:
                raise BoundedTemplateError("unsupported-template-language")
            arguments: list[_Node] = []
            if self._matches("punct", "("):
                if not self._matches("punct", ")"):
                    arguments.append(self.parse_if())
                    while self._matches("punct", ","):
                        arguments.append(self.parse_if())
                    self._expect("punct", ")")
            node = ("filter", name, node, arguments)
        return node

    def parse_unary(self) -> _Node:
        if self._matches("punct", "-"):
            raise BoundedTemplateError("unsupported-template-language")
        return self.parse_postfix()

    def parse_postfix(self) -> _Node:
        node = self.parse_primary()
        while True:
            if self._matches("punct", "."):
                node = ("attr", node, self._take("name"))
            elif self._matches("punct", "("):
                node = ("call", node, self._arguments())
            elif self._matches("punct", "["):
                node = self._subscript(node)
            else:
                return node

    def parse_primary(self) -> _Node:
        token = self._peek()
        if token is None:
            raise BoundedTemplateError("unsupported-template-language")
        if token == ("punct", "("):
            self.index += 1
            node = self.parse_if()
            self._expect("punct", ")")
            return node
        if token[0] == "string":
            self.index += 1
            return ("lit", token[1])
        if token[0] == "number":
            self.index += 1
            return ("lit", int(token[1]))
        if token[0] == "name":
            self.index += 1
            if token[1] == "true":
                return ("lit", True)
            if token[1] == "false":
                return ("lit", False)
            if token[1] == "none":
                return ("lit", None)
            if token[1] in _KEYWORDS:
                raise BoundedTemplateError("unsupported-template-language")
            return ("name", token[1])
        raise BoundedTemplateError("unsupported-template-language")

    def _arguments(self) -> list[_Node]:
        if self._matches("punct", ")"):
            return []
        arguments = [self._argument()]
        while self._matches("punct", ","):
            arguments.append(self._argument())
        self._expect("punct", ")")
        return arguments

    def _argument(self) -> _Node:
        token = self._peek()
        following = self.tokens[self.index + 1] if self.index + 1 < len(self.tokens) else None
        if token is not None and token[0] == "name" and following == ("punct", "="):
            self.index += 2
            return ("kw", token[1], self.parse_if())
        return self.parse_if()

    def _subscript(self, node: _Node) -> _Node:
        if self._matches("punct", ":"):
            end = None if self._matches("punct", "]") else self.parse_if()
            if end is not None:
                self._expect("punct", "]")
            return ("slice", node, None, end)
        start = self.parse_if()
        if self._matches("punct", ":"):
            end = None if self._peek() == ("punct", "]") else self.parse_if()
            self._expect("punct", "]")
            return ("slice", node, start, end)
        self._expect("punct", "]")
        return ("index", node, start)

    def _peek(self) -> tuple[str, str] | None:
        if self.index >= len(self.tokens):
            return None
        return self.tokens[self.index]

    def _matches(self, kind: str, value: str) -> bool:
        if self._peek() == (kind, value):
            self.index += 1
            return True
        return False

    def _expect(self, kind: str, value: str) -> None:
        if not self._matches(kind, value):
            raise BoundedTemplateError("unsupported-template-language")

    def _expect_name(self, value: str) -> None:
        self._expect("name", value)

    def _take(self, kind: str) -> str:
        token = self._peek()
        if token is None or token[0] != kind:
            raise BoundedTemplateError("unsupported-template-language")
        self.index += 1
        return token[1]


def _render(
    nodes: list[_Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> str:
    parts: list[str] = []
    for node in _prepare(nodes):
        kind = node[0]
        if kind == "text":
            parts.append(str(node[1]))
        elif kind == "output":
            parts.append(_text(_evaluate(node[1], env, clock, trace)))
        elif kind == "set":
            _assign(node[1], env, clock, trace)
        elif kind == "if":
            parts.append(_render_if(node, env, clock, trace))
        elif kind == "for":
            parts.append(_render_for(node, env, clock, trace))
        else:
            raise BoundedTemplateError("unsupported-template-language")
    return "".join(parts)


def _prepare(nodes: list[_Node]) -> list[_Node]:
    prepared = list(nodes)
    for index, node in enumerate(nodes):
        lstrip = bool(node[-2])
        rstrip = bool(node[-1])
        if lstrip and index > 0 and prepared[index - 1][0] == "text":
            previous = prepared[index - 1]
            prepared[index - 1] = ("text", str(previous[1]).rstrip(), False, False)
        if rstrip and index + 1 < len(prepared) and prepared[index + 1][0] == "text":
            following = prepared[index + 1]
            prepared[index + 1] = ("text", str(following[1]).lstrip(), False, False)
    return prepared


def _render_if(
    node: _Node,
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> str:
    _kind, serial, condition_text, condition, body, arms, else_body = node[:7]
    if _true(_evaluate(condition, env, clock, trace)):
        trace.add(trace.branches, f"if-{serial}|{condition_text}|then")
        return _render(body, env, clock, trace)
    for arm_index, arm in enumerate(arms):
        elif_text, elif_condition, elif_body = arm
        if _true(_evaluate(elif_condition, env, clock, trace)):
            trace.add(trace.branches, f"if-{serial}|{elif_text}|elif-{arm_index}")
            return _render(elif_body, env, clock, trace)
    trace.add(trace.branches, f"if-{serial}|{condition_text}|else")
    return _render(else_body, env, clock, trace)


def _render_for(
    node: _Node,
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> str:
    _kind, serial, name, source, values_node, body = node[:6]
    values = _evaluate(values_node, env, clock, trace)
    if isinstance(values, str) or not isinstance(values, list):
        raise BoundedTemplateError("rendering-failure")
    trace.add(trace.branches, f"for-{serial}|{source}")
    rendered: list[str] = []
    for item in values:
        frame = dict(env)
        frame[str(name)] = item
        rendered.append(_render(body, frame, clock, trace))
    return "".join(rendered)


def _assign(
    assignment: tuple[_Node, _Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> None:
    target, expr = assignment
    value = _evaluate(expr, env, clock, trace)
    if target[0] == "name":
        env[str(target[1])] = value
        return
    owner = env.get(str(target[1]), _Undefined())
    if not isinstance(owner, _Namespace):
        raise BoundedTemplateError("rendering-failure")
    owner.values[str(target[2])] = value


def _evaluate(node: _Node, env: dict[str, Any], clock: ClockPolicy | None, trace: _Trace) -> Any:
    kind = node[0]
    if kind == "lit":
        return node[1]
    if kind == "name":
        if node[1] == "namespace":
            return ("namespace",)
        return env.get(str(node[1]), _Undefined())
    if kind == "attr":
        return _attribute(_evaluate(node[1], env, clock, trace), str(node[2]))
    if kind == "index":
        return _index(
            _evaluate(node[1], env, clock, trace),
            _evaluate(node[2], env, clock, trace),
        )
    if kind == "slice":
        return _slice(node, env, clock, trace)
    if kind == "add":
        return _add(
            _evaluate(node[1], env, clock, trace),
            _evaluate(node[2], env, clock, trace),
        )
    if kind == "and":
        left = _evaluate(node[1], env, clock, trace)
        return _evaluate(node[2], env, clock, trace) if _true(left) else left
    if kind == "or":
        left = _evaluate(node[1], env, clock, trace)
        return left if _true(left) else _evaluate(node[2], env, clock, trace)
    if kind == "not":
        return not _true(_evaluate(node[1], env, clock, trace))
    if kind == "cmp":
        return _compare(
            str(node[1]),
            _evaluate(node[2], env, clock, trace),
            _evaluate(node[3], env, clock, trace),
        )
    if kind == "in":
        return _contains(
            _evaluate(node[2], env, clock, trace),
            _evaluate(node[1], env, clock, trace),
        )
    if kind == "test":
        return _test(node, env, clock, trace)
    if kind == "ifexp":
        chosen = node[1] if _true(_evaluate(node[2], env, clock, trace)) else node[3]
        return _evaluate(chosen, env, clock, trace)
    if kind == "filter":
        return _filter(node, env, clock, trace)
    if kind == "call":
        return _call(node[1], node[2], env, clock, trace)
    raise BoundedTemplateError("unsupported-template-language")


def _attribute(owner: Any, name: str) -> Any:
    if name.startswith("_") or name in _KEYWORDS:
        raise BoundedTemplateError("unsupported-template-language")
    if isinstance(owner, _Undefined):
        return _Undefined()
    if isinstance(owner, _Namespace):
        return owner.values.get(name, _Undefined())
    if isinstance(owner, dict):
        return owner.get(name, _Undefined())
    if isinstance(owner, str):
        if name not in _METHODS:
            raise BoundedTemplateError("unsupported-template-language")
        return ("method", owner, name)
    raise BoundedTemplateError("rendering-failure")


def _index(value: Any, item: Any) -> Any:
    if isinstance(value, list) and isinstance(item, int):
        return value[item]
    if isinstance(value, dict) and isinstance(item, str):
        return value[item]
    raise BoundedTemplateError("rendering-failure")


def _slice(node: _Node, env: dict[str, Any], clock: ClockPolicy | None, trace: _Trace) -> list[Any]:
    value = _evaluate(node[1], env, clock, trace)
    if not isinstance(value, list):
        raise BoundedTemplateError("rendering-failure")
    start = 0 if node[2] is None else int(_evaluate(node[2], env, clock, trace))
    end = None if node[3] is None else int(_evaluate(node[3], env, clock, trace))
    return value[start:end]


def _add(left: Any, right: Any) -> str:
    if isinstance(left, str) and isinstance(right, str):
        return left + right
    raise BoundedTemplateError("rendering-failure")


def _compare(operator: str, left: Any, right: Any) -> bool:
    if isinstance(left, _Undefined) or isinstance(right, _Undefined):
        return False
    if operator == "==":
        return bool(left == right)
    if operator == "!=":
        return bool(left != right)
    raise BoundedTemplateError("unsupported-template-language")


def _contains(container: Any, item: Any) -> bool:
    if isinstance(container, _Undefined):
        return False
    if isinstance(container, str) and isinstance(item, str):
        return item in container
    if isinstance(container, list):
        return item in container
    raise BoundedTemplateError("rendering-failure")


def _test(node: _Node, env: dict[str, Any], clock: ClockPolicy | None, trace: _Trace) -> bool:
    value = _evaluate(node[1], env, clock, trace)
    name = str(node[2])
    if name == "defined":
        passed = not isinstance(value, _Undefined)
    elif name == "string":
        passed = isinstance(value, str)
    else:
        raise BoundedTemplateError("unsupported-template-language")
    return (not passed) if node[3] else passed


def _filter(node: _Node, env: dict[str, Any], clock: ClockPolicy | None, trace: _Trace) -> str:
    name = str(node[1])
    value = _evaluate(node[2], env, clock, trace)
    arguments = node[3]
    if name != "tojson" or arguments:
        raise BoundedTemplateError("unsupported-template-language")
    if not isinstance(value, dict | list):
        raise BoundedTemplateError("rendering-failure")
    trace.add(trace.filters, "tojson")
    return json.dumps(value, ensure_ascii=False)


def _call(
    callee: _Node,
    arguments: list[_Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> Any:
    if isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "namespace":
        return _namespace(arguments, env, clock, trace)
    if isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "strftime_now":
        return _strftime(arguments, env, clock, trace)
    if isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "raise_exception":
        trace.add(trace.functions, "raise_exception")
        raise BoundedTemplateError("template-exception")
    evaluated = _evaluate(callee, env, clock, trace)
    if isinstance(evaluated, tuple) and evaluated[0] == "method":
        return _method(str(evaluated[2]), str(evaluated[1]), arguments, env, clock, trace)
    if isinstance(evaluated, tuple) and evaluated[0] == "namespace":
        return _namespace(arguments, env, clock, trace)
    raise BoundedTemplateError("unsupported-template-language")


def _namespace(
    arguments: list[_Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> _Namespace:
    values: dict[str, Any] = {}
    for item in arguments:
        if item[0] != "kw":
            raise BoundedTemplateError("unsupported-template-language")
        values[str(item[1])] = _evaluate(item[2], env, clock, trace)
    trace.add(trace.functions, "namespace")
    return _Namespace(values)


def _strftime(
    arguments: list[_Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> str:
    if clock is None:
        raise BoundedTemplateError("clock-denied")
    if len(arguments) != 1:
        raise BoundedTemplateError("clock-format-denied")
    requested = _evaluate(arguments[0], env, clock, trace)
    if requested != clock.approved_format or requested != APPROVED_CLOCK_FORMAT:
        raise BoundedTemplateError("clock-format-denied")
    trace.add(trace.functions, "strftime_now")
    return clock.output


def _method(
    name: str,
    owner: str,
    arguments: list[_Node],
    env: dict[str, Any],
    clock: ClockPolicy | None,
    trace: _Trace,
) -> str:
    if name not in _METHODS:
        raise BoundedTemplateError("unsupported-template-language")
    evaluated = [_evaluate(item, env, clock, trace) for item in arguments]
    trace.add(trace.methods, name)
    if name == "replace":
        if len(evaluated) != 2 or not all(isinstance(item, str) for item in evaluated):
            raise BoundedTemplateError("rendering-failure")
        return owner.replace(str(evaluated[0]), str(evaluated[1]))
    if name == "rstrip":
        if evaluated:
            raise BoundedTemplateError("rendering-failure")
        return owner.rstrip()
    if len(evaluated) != 1 or not isinstance(evaluated[0], str):
        raise BoundedTemplateError("rendering-failure")
    return owner.lstrip(str(evaluated[0]))


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    raise BoundedTemplateError("rendering-failure")


def _true(value: Any) -> bool:
    if isinstance(value, _Undefined):
        return False
    return bool(value)


def _walk(found: dict[str, bool], nodes: list[_Node]) -> None:
    for node in nodes:
        kind = node[0]
        if kind == "output":
            found["output"] = True
            _walk_expr(found, node[1])
        elif kind == "set":
            target = node[1][0]
            found["set-attribute" if target[0] == "attr" else "set-name"] = True
            _walk_expr(found, node[1][1])
        elif kind == "if":
            found["if"] = True
            _walk_expr(found, node[3])
            _walk(found, node[4])
            for arm in node[5]:
                _walk_expr(found, arm[1])
                _walk(found, arm[2])
            _walk(found, node[6])
        elif kind == "for":
            found["for"] = True
            _walk_expr(found, node[4])
            _walk(found, node[5])


def _walk_expr(found: dict[str, bool], node: _Node) -> None:
    kind = node[0]
    if kind == "attr":
        found["attribute"] = True
        _walk_expr(found, node[1])
    elif kind == "index":
        found["index"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
    elif kind == "slice":
        found["slice"] = True
        _walk_expr(found, node[1])
    elif kind == "add":
        found["concatenation"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
    elif kind == "and":
        found["boolean-and"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
    elif kind == "or":
        found["boolean-or"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
    elif kind == "not":
        found["boolean-not"] = True
        _walk_expr(found, node[1])
    elif kind == "cmp":
        found["comparison"] = True
        _walk_expr(found, node[2])
        _walk_expr(found, node[3])
    elif kind == "in":
        found["membership"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
    elif kind == "test":
        found["test-defined" if node[2] == "defined" else "test-string"] = True
        _walk_expr(found, node[1])
    elif kind == "ifexp":
        found["if-expression"] = True
        _walk_expr(found, node[1])
        _walk_expr(found, node[2])
        _walk_expr(found, node[3])
    elif kind == "filter":
        if node[1] == "tojson":
            found["filter-tojson"] = True
        _walk_expr(found, node[2])
    elif kind == "call":
        found["call"] = True
        callee = node[1]
        if isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "namespace":
            found["namespace"] = True
        elif isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "strftime_now":
            found["strftime-now"] = True
        elif isinstance(callee, tuple) and callee[0] == "name" and callee[1] == "raise_exception":
            found["raise-exception"] = True
        elif isinstance(callee, tuple) and callee[0] == "attr":
            method = str(callee[2])
            if method == "replace":
                found["method-replace"] = True
            elif method == "rstrip":
                found["method-rstrip"] = True
            elif method == "lstrip":
                found["method-lstrip"] = True
            _walk_expr(found, callee[1])
        for argument in node[2]:
            if argument[0] == "kw":
                _walk_expr(found, argument[2])
            else:
                _walk_expr(found, argument)
