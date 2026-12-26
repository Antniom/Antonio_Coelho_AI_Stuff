---
type: regex
pattern: '\b(nós|nosso|nossa|nossos|nossas|procedemos|utilizámos|utilizamos|obtivemos|fizemos|concluímos|considerámos|consideramos|escolhemos|calculámos|calculamos|selecionámos|selecionamos|verificámos|verificamos|adotámos|adotamos)\b'
flags: i
match: not_contains
target: { source: file, path: relatorio.txt }
---
