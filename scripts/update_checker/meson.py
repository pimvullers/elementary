from __future__ import annotations

import re


def _strip_comments(value: str) -> str:
    output: list[str] = []
    quote: str | None = None
    escaped = False
    in_comment = False

    for character in value:
        if in_comment:
            if character == "\n":
                in_comment = False
                output.append(character)
            continue
        if quote is not None:
            output.append(character)
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
            continue
        if character in {"'", '"'}:
            quote = character
            output.append(character)
        elif character == "#":
            in_comment = True
        else:
            output.append(character)
    return "".join(output)


def _normalize_call(value: str) -> str:
    output: list[str] = []
    quote: str | None = None
    escaped = False

    for character in value:
        if quote is not None:
            output.append(character)
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
        elif character in {"'", '"'}:
            quote = character
            output.append(character)
        elif not character.isspace():
            output.append(character)
    return "".join(output)


def _dependency_calls(value: str) -> list[str]:
    source = _strip_comments(value)
    calls: list[str] = []
    index = 0
    quote: str | None = None
    escaped = False

    while index < len(source):
        character = source[index]
        if quote is not None:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
            index += 1
            continue
        if character in {"'", '"'}:
            quote = character
            index += 1
            continue

        match = re.match(r"dependency\s*\(", source[index:])
        if match is None or (
            index > 0
            and (source[index - 1].isalnum() or source[index - 1] == "_")
        ):
            index += 1
            continue

        open_index = index + match.end() - 1
        depth = 1
        cursor = open_index + 1
        call_quote: str | None = None
        call_escaped = False
        while cursor < len(source) and depth:
            current = source[cursor]
            if call_quote is not None:
                if call_escaped:
                    call_escaped = False
                elif current == "\\":
                    call_escaped = True
                elif current == call_quote:
                    call_quote = None
            elif current in {"'", '"'}:
                call_quote = current
            elif current == "(":
                depth += 1
            elif current == ")":
                depth -= 1
            cursor += 1

        if depth == 0:
            call = source[index:cursor]
            calls.append(_normalize_call(call))
            index = cursor
        else:
            index += 1

    return sorted(calls)


def dependency_changes(before: str, after: str) -> tuple[str, ...]:
    """Describe added and removed Meson dependency() declarations."""
    old_calls = _dependency_calls(before)
    new_calls = _dependency_calls(after)
    remaining = list(new_calls)
    removed: list[str] = []
    for call in old_calls:
        try:
            remaining.remove(call)
        except ValueError:
            removed.append(call)

    added = remaining
    changes = [f"- {call}" for call in removed]
    changes.extend(f"+ {call}" for call in added)
    return tuple(changes)
