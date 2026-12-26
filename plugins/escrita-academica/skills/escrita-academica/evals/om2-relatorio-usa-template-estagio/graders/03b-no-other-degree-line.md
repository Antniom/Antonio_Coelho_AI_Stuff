---
type: regex
pattern: 'TeSP|Técnico Superior Profissional|Mestrado em'
match: not_contains
target: { source: file, path: relatorio.txt }
---
