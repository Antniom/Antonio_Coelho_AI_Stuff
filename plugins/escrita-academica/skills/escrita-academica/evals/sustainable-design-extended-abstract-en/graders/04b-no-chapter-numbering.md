---
type: regex
pattern: '(Table|Figure)\s\d+\.\d'
match: not_contains
target: { source: file, path: abstract.txt }
---
