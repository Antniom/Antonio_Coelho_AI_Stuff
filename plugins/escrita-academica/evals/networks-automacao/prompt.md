---
max_turns: 15
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill]
---

Escreve o texto das networks para o relatório de Automação Industrial, é só para eu colar:
- Network 4: passa da Etapa 0 (%M0.0) para a Etapa 1 (%M0.1) quando a etapa inicial está ativa e o sensor S1 (%I0.2) deteta uma caixa
- Network 5: passa da Etapa 1 (%M0.1) para a Etapa 2 (%M0.2) quando o temporizador T1 chega ao fim
- Networks 8 e 9: ligam os tapetes 1 (%Q0.0) e 2 (%Q0.1) quando a Etapa 2 está ativa
