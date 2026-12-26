# Rever um relatório existente (Passo 4)

Se for `.pdf`, extrair primeiro o conteúdo com a ferramenta da secção "Plataforma de execução" do `SKILL.md`. A revisão é feita **na língua do relatório** e nunca se limita ao conteúdo; cobre sempre três dimensões:

1. **Conteúdo:** completude, coerência, correspondência com o enunciado e com o ficheiro da UC, lacunas.
2. **Gramática e registo:** aplicar os guias da língua e o género da UC (conectores, construções impessoais, fórmulas fixas, IA a evitar). Em relatórios em inglês, assinalar também calques do português e inglês não britânico.
3. **Formatação e estrutura:** comparar com a template de referência (abaixo).

## Referência de formatação obrigatória

Os caminhos de templates são relativos a `assets/templates/`. A **template de referência** é a institucional da mesma língua e do mesmo tipo de trabalho: relatório de estágio → `institucional/Modelo_relatorio_estagio_<PT|EN>.docx`; qualquer outro trabalho (dissertação, projeto, relatório de UC) → `institucional/Modelo_dissertacao_relatorio_projeto_<PT|EN>.docx`. Na licenciatura, a template da UC (ver `curso.md`) prevalece só nos elementos em que difira. **Se a UC tiver template própria** (ver `curso.md` e o ficheiro da UC, por exemplo Design Sustentável), essa é a referência de formatação e prevalece sobre a institucional.

1. Inspecionar a estrutura da template (no Claude, skill `docx`: `pandoc -t markdown` para leitura rápida, ou `unzip` + `document.xml` para estilos e numeração) para obter secções obrigatórias, ordem, estilos de título, numeração, legendas, cabeçalho/rodapé e capa.
2. Comparar secção a secção e assinalar: secções obrigatórias em falta (Originalidade e Direitos de Autor, Resumo/Abstract, Índice, listas, Bibliografia), secções fora de ordem ou com título divergente, desvios de formatação (numeração, legendas "Figura N.M - ...", cabeçalho, capa, numeração romana/árabe das páginas).
3. Qualquer parte estrutural em falta é complementada **copiando a secção da template** e adaptando o conteúdo, sem inventar estrutura nova.
4. **Precedência:** aplica-se a formatação da template de referência, **exceto** onde a template real usada pelo aluno ou o docente definir explicitamente outra para esse elemento; aí prevalece só nesse ponto. Não assumir formatação que não esteja confirmada.

## Como apresentar a revisão

- Organizar sempre nas três dimensões (Conteúdo / Gramática e registo / Formatação e estrutura), dizendo "sem problemas de formatação encontrados" em vez de omitir uma dimensão.
- Ser concreto: secção, frase ou página, e a correção sugerida.
- Se o utilizador quiser as correções no ficheiro, perguntar como as quer ver marcadas (alterações registadas, destaque a cores, ou substituição direta) e editar o documento existente com a skill `docx` sem o recriar a partir da template.
