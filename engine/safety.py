"""Sanitize bounded output before rendering or storing it."""
import re

ANSI = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
CONTROL = re.compile(r'[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069]')
TOKENS = re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16})\b')
ASSIGN = re.compile(r'(?i)((?:api[_-]?key|access[_-]?token|password|secret|authorization)\s*[:=]\s*)(?:bearer\s+)?[^\s,;]+')


def safe_output(value):
    text = CONTROL.sub('', ANSI.sub('', str(value)))
    text = TOKENS.sub('[REDACTED]', text)
    return ASSIGN.sub(r'\1[REDACTED]', text)
