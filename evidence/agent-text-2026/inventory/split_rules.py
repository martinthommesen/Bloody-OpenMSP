"""Reproducible statement segmentation for tracked Markdown at baseline 67b9fd46.

Rules (documented in README):
- Physical lines; skip blank lines, ATX headings, horizontal rules, fenced code
  blocks (fence lines and contents), link-reference definitions, YAML `name:`
  metadata, table separator rows, and table header rows immediately preceding a
  separator. Include table body rows (pipe rows) and HTML-comment prose.
- Within an eligible line, remove HTML comment delimiters as structure; protect
  inline code spans, Markdown link destinations, and raw URLs; do not split on
  ordered-list markers; split after . ! ? ; (outside protected spans) when
  followed by optional closing markup and whitespace. Curly closing quotes are
  intentionally not treated as closing markup, matching the historical rule.
- Strip outer table pipes before splitting so a trailing pipe never forms a
  statement.
"""
import re

_CLOSE = '*_`])}"\''

def split_statements(line: str):
    s = line.rstrip('\n')
    if s.lstrip().startswith('|'):
        s = re.sub(r'\s*\|\s*$', '', s)
    s = re.sub(r'<!--|-->', ' ', s)
    masked = list(s)
    mlist = re.match(r'^(\s*\d+\.)\s', s)
    if mlist:
        for i in range(mlist.start(1), mlist.end(1)):
            masked[i] = '\x00'
    def mask(a, b):
        for i in range(a, min(b, len(masked))):
            masked[i] = '\x00'
    # inline code spans, including multi-backtick delimiters
    i = 0
    while i < len(s):
        if s[i] == '`':
            j = i
            while j < len(s) and s[j] == '`':
                j += 1
            ticks = s[i:j]
            k = s.find(ticks, j)
            if k != -1:
                mask(i, k + len(ticks))
                i = k + len(ticks)
                continue
            i = j
            continue
        i += 1
    # Markdown link/image destinations ](...)
    for m in re.finditer(r'\]\(([^)\n]*)\)', s):
        mask(m.start(1), m.end(1))
    # raw URLs not already inside inline code
    for m in re.finditer(r'https?://[^\s)>`]+', s):
        if masked[m.start()] == '\x00':
            continue
        mask(m.start(), m.end())
    cuts = []
    for i, ch in enumerate(s):
        if ch in '.!?;' and masked[i] != '\x00':
            j = i + 1
            while j < len(s) and s[j] in _CLOSE and masked[j] != '\x00':
                j += 1
            if j < len(s) and s[j].isspace():
                cuts.append(j)
    parts = []
    start = 0
    for c in cuts:
        part = s[start:c].strip()
        if part:
            parts.append(part)
        start = c
    tail = s[start:].strip()
    if tail:
        parts.append(tail)
    return parts

def eligible_lines(lines):
    """Return {1-based line number: [statement strings]} for eligible physical lines."""
    res = {}
    in_fence = False
    for idx, line in enumerate(lines):
        s = line.strip()
        if not s:
            continue
        if re.match(r'^(```+|~~~+)', s):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if s.startswith('#'):
            continue
        if re.fullmatch(r'[|\-: ]+', s):
            continue
        if re.fullmatch(r'-{3,}|\*{3,}|_{3,}', s):
            continue
        if '|' in s and idx + 1 < len(lines) and re.fullmatch(r'[|\-: ]+', lines[idx + 1].strip()):
            continue
        if re.match(r'^\[[^\]]+\]:\s', s):
            continue
        if re.match(r'^name:\s', s):
            continue
        res[idx + 1] = split_statements(line)
    return res

def statement_records(lines):
    out = []
    for ln, parts in sorted(eligible_lines(lines).items()):
        for ord_, text in enumerate(parts, 1):
            out.append({'line': ln, 'ordinal': ord_, 'text': text})
    return out
