---
type: regex
pattern: 'Polit[ée]cnico de Leiria|\bIPL\b'
match: not_contains
target: { source: file, path: relatorio.txt }
---
