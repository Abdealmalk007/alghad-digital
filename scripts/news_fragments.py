"""Shared helpers for replacing editorial HTML while preserving the page shell."""
from html.parser import HTMLParser

class FragmentSpans(HTMLParser):
    def __init__(self, markup, target):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        self.markup = markup
        for line in markup.splitlines(keepends=True):
            self.lines.append(self.lines[-1] + len(line))
        self.tag, self.selector = target
        self.stack = []
        self.spans = []
        self.feed(markup)
        self.close()

    def byte_index(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag == self.tag:
            attrs = dict(attrs)
            matches = (attrs.get("id") == self.selector[1:] if self.selector.startswith("#")
                       else self.selector in attrs.get("class", "").split())
            self.stack.append(self.byte_index() if matches else None)

    def handle_endtag(self, tag):
        if tag == self.tag and self.stack:
            start = self.stack.pop()
            if start is not None:
                end = self.markup.index(">", self.byte_index()) + 1
                self.spans.append((start, end))


def bounds(markup, start, end):
    starts = sorted(FragmentSpans(markup, start).spans)
    ends = sorted(FragmentSpans(markup, end).spans)
    if len(starts) != 1 or not ends:
        raise ValueError(f"Missing or ambiguous editorial fragment: {start}, {end}")
    lo, hi = starts[0][0], ends[-1][1]
    if lo >= hi:
        raise ValueError(f"Out-of-order editorial fragment: {start}, {end}")
    return lo, hi


def replace_fragment(original, rendered, start, end):
    old_a, old_b = bounds(original, start, end)
    new_a, new_b = bounds(rendered, start, end)
    return original[:old_a] + rendered[new_a:new_b] + original[old_b:]
