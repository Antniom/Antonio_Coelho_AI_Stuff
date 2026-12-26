---
type: regex
pattern: '\b(aluminum|analyz(e|ed|es|ing)|colors?|centers?|modeling|behavior|optimiz(e|ed|ation|ing)|minimiz(e|ed|ing))\b'
flags: i
match: not_contains
target: { source: file, path: abstract.txt }
---
