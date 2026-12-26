# Gerar um ficheiro Word ou PowerPoint (Passo 5)

Partir sempre de uma template de `assets/templates/`, nunca de um documento em branco: as templates já trazem o logótipo e o nome atuais da ULO, os estilos de título e de legenda, a numeração romana/árabe e os campos de Índice, e refazer isso à mão dá quase sempre um documento que o docente reconhece como fora do modelo. Copiar para a área de trabalho, editar mantendo formatação, cabeçalhos, numeração e estilos (no Claude, seguir a skill `docx` ou `pptx`), escrever o conteúdo no registo da UC (Passos 2 e 3) e entregar como definido em "Plataforma de execução" do `SKILL.md`.

## Qual template

Caminhos relativos a `assets/templates/`.

| Tipo de trabalho | Português | English |
|---|---|---|
| Estágio (qualquer curso) | `institucional/Modelo_relatorio_estagio_PT.docx` | `institucional/Modelo_relatorio_estagio_EN.docx` |
| Dissertação ou Trabalho de Projeto (mestrado) | `institucional/Modelo_dissertacao_relatorio_projeto_PT.docx` | `institucional/Modelo_dissertacao_relatorio_projeto_EN.docx` |
| Relatório de UC do mestrado | a de dissertação/projeto, adaptada (abaixo) | a de dissertação/projeto, adaptada (abaixo) |
| UC do mestrado com template própria | a indicada no ficheiro da UC (`mestrado-pde/...`) | idem |
| Relatório de UC da licenciatura | a que o `curso.md` indicar (`eng-mecanica/...` ou fallback de Estágio) | fallback: `institucional/Modelo_relatorio_estagio_EN.docx` |
| Apresentação (PowerPoint) | a que o `curso.md` indicar; senão `eng-mecanica/Modelo_apresentacao_Estagio.pptx` adaptada, avisando que não é oficial | idem |

Estas são as únicas templates válidas: as anteriores (Politécnico de Leiria, logótipos IPL/ESTG) foram retiradas ou atualizadas, porque a instituição passou a chamar-se Universidade de Leiria e Oeste. Não repor nomes nem logótipos antigos, nem a partir de um relatório antigo que o utilizador envie como exemplo.

## Adaptar a template

Preencher, mantendo a formatação:

- **Antes de editar o XML:** os marcadores das templates (« Título », "Mestrado em XXXXX", "Nome do autor") vêm partidos em vários `<w:r>`; antes de procurar e substituir texto, juntá-los com `scripts/merge_runs.py` da skill `docx`. Esse script só trata o `document.xml`: nos cabeçalhos, escrever o texto novo no primeiro `<w:t>` do marcador e esvaziar os restantes.
- **Capa e folha de rosto:** título; ciclo de estudos exatamente como indicado no `curso.md` do curso; nome do estudante; "Leiria, mês de ano". Nas templates de estágio, **apagar as linhas de TeSP e as de ciclos de estudos que não se aplicam**, ficando só a do curso. Orientação: docente orientador (e coorientador ou supervisor da entidade de acolhimento, no estágio).
- **Originalidade e Direitos de Autor:** completar o ciclo de estudos e o ano letivo; escolher "dissertação" ou "relatório de projeto" (e a concordância de género em português); usar sempre "Escola de Tecnologia e Gestão da Universidade de Leiria e Oeste".
- **Cabeçalhos:** substituir "Nome do autor" e o título do trabalho.
- **Elementos facultativos** (Dedicatória, Agradecimentos) e **quando aplicável** (Listas de Figuras, Tabelas, Siglas, Glossário, Anexos): preencher ou apagar por completo, sem deixar texto-guia da template. Todo o texto-guia (instruções a itálico ou entre "Inserir aqui...") tem de desaparecer.
- **Templates EN:** só têm Abstract (sem Resumo em português). Se o docente exigir Resumo, acrescentá-lo copiando a estrutura da template PT.
- **Relatório de UC** (usa a template de dissertação/projeto, ou a de estágio como fallback): trocar a frase de orientação da folha de rosto por "Trabalho realizado no âmbito da unidade curricular de [UC], lecionada por [docente]" (EN: "Work carried out within the scope of the curricular unit of [UC], taught by [lecturer]"); adaptar o texto de Originalidade ("relatório" em vez de "dissertação/relatório de projeto") e retirar a referência a provas públicas; manter Resumo e Abstract, salvo dispensa do docente. Se usar a de estágio, adaptar as secções específicas de estágio (Entidade de Acolhimento, Programa de Estágio) ao tipo de trabalho.
- **UC com template própria** (por exemplo, o resumo alargado de Design Sustentável com `mestrado-pde/SD_Template_PT.docx` ou `_EN.docx`): usar **só** essa template e as regras de formatação do ficheiro da UC; não juntar capa, Originalidade, Índice nem listas das templates institucionais. Substituir título, linha de autores (nomes separados por "&"), linha de emails, resumo, palavras-chave e secções, duplicando o parágrafo-modelo de cada estilo (títulos numerados com o estilo "Cabeçalho 1", legendas com o estilo Legenda e campo de numeração, referências com o estilo de referências); apagar todo o texto-guia e os exemplos. Em inglês, não copiar as gralhas da template EN (ver ficheiro da UC). Depois de gerar, converter para PDF e verificar o número de páginas face ao limite do enunciado.
- **Apresentação com template própria** (Introdução à Investigação, com `mestrado-pde/II_Proposal_template_2026_Final_LOGO_ULO.pptx`): seguir a skill `pptx`, manter os 5 diapositivos e o cabeçalho, substituir as caixas de texto-guia e o "TITLE" do cabeçalho de cada diapositivo.
- **Índice e listas:** após editar, atualizar os campos (marcar `w:updateFields` em `word/settings.xml` ou regenerar por LibreOffice) e, se não for possível, avisar o utilizador para atualizar os campos no Word (Ctrl+A, F9).
- Confirmar que as legendas usam o estilo "Legenda/caption" e a numeração por capítulo, e que o Resumo/Abstract começam em página ímpar.
- **Apresentações:** seguir a skill `pptx`; usar sempre as versões com o logótipo da ULO de `assets/templates/eng-mecanica/`.

Após gerar, converter para PDF e olhar para as páginas (skill `docx`) antes de entregar.
