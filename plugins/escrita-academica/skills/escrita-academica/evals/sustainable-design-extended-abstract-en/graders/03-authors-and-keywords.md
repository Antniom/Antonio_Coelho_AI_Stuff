---
type: regex
pattern: 'João Martins\s&\sInês Rocha[\s\S]*Keywords:\s*[^,;\n]+([,;][^,;\n]+){2,4}\n'
target: { source: file, path: abstract.txt }
---
