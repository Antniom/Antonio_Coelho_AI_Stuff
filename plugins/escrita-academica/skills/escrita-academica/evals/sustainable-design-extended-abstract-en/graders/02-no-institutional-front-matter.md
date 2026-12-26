---
type: regex
pattern: 'Table of Contents|List of Figures|Originality and Copyright'
flags: i
match: not_contains
target: { source: file, path: abstract.txt }
---
