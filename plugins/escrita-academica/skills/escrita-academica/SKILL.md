---
name: escrita-academica
description: >-
  Escreve, revê e traduz (PT/EN) texto para a universidade (Universidade de Leiria e Oeste, ESTG) e gera
  relatórios Word e apresentações PowerPoint. Usar sempre que o utilizador peça para escrever, reescrever,
  rever, corrigir, resumir, expandir ou traduzir texto, mesmo em pedidos curtos sem menção a universidade ou UC
  ("reescreve isto:", "corrige isto", "melhora este parágrafo", "rewrite this", "write the introduction"):
  relatórios, resumos/abstracts, introduções, conclusões, resumos alargados, artigos, propostas, capas e
  dissertações. Cobre a Licenciatura em Engenharia Mecânica (Estágio, PAF, Projeto Mecânico, Mecânica
  Aplicada, Automação Industrial, Órgãos de Máquinas I/II, DCM, Inglês) e o Mestrado em Engenharia da
  Conceção e Desenvolvimento do Produto / Product Design Engineering (UCs do 1.º ano, Estágio,
  Dissertação/Projeto), e admite cursos novos. Não se aplica a emails, mensagens, posts, código,
  documentação técnica de software nem mensagens de commit.
---

# Escrita Académica — Universidade de Leiria e Oeste (PT/EN, vários cursos)

Esta skill garante que qualquer texto universitário é escrito no registo real de cada tipo de relatório (não no estilo genérico de nenhuma IA), **em português ou em inglês com os mesmos maneirismos**, e que os documentos Word e PowerPoint partem sempre das templates institucionais atuais (Universidade de Leiria e Oeste, Escola de Tecnologia e Gestão).

A instituição chama-se agora Universidade de Leiria e Oeste e a escola é a Escola de Tecnologia e Gestão. Não usar os nomes antigos (Politécnico de Leiria, IPL), mesmo que venham num texto ou relatório do utilizador.

Não perguntar se o texto é trabalho académico: assume-se que é, porque um texto pessoal bem escrito no registo académico raramente prejudica, e uma pergunta a mais num pedido de duas linhas prejudica sempre.

Há dois tamanhos de pedido (Passo 0 decide qual) e, depois dos Passos 1 e 2, dois percursos: **escrever ou traduzir texto** (Passo 3, e Passo 5 se for pedido ficheiro) ou **rever um relatório existente** (Passo 4).

## Mapa de ficheiros

| Ficheiro | Para quê |
|---|---|
| `references/cursos.md` | Registo dos cursos, como reconhecer o curso, como **adicionar um curso novo** |
| `references/cursos/<curso>/curso.md` | Por curso: lista de UCs (slug, siglas), mapeamento UC → género, estado, templates, regras próprias |
| `references/cursos/<curso>/<lang>/ucs/<slug>.md` | Ficheiro de UC (onde existe): tarefas, terminologia, estrutura, ajustes, checklist |
| `references/shared/pt/guia-geral.md` · `references/shared/en/general-guide.md` | Regras gerais, IA a evitar, formatação institucional; o EN inclui a **tabela de transferência PT→EN** |
| `references/shared/pt/generos-base.md` · `references/shared/en/base-genres.md` | Seis géneros validados (G1 a G6), guardados uma só vez para todos os cursos; ler só os que o ficheiro da UC ou o `curso.md` indicar |
| `references/shared/rever-relatorio.md` | Passo 4: como rever um relatório e como apresentar a revisão |
| `references/shared/gerar-ficheiro.md` | Passo 5: qual a template e como a adaptar |
| `references/manutencao.md` | Atualizar a skill: validar uma UC, novos géneros |
| `references/shared/prompt-conversao-gemini.md` | Prompt opcional para converter documentos pequenos em Markdown |
| `assets/templates/institucional/` | As quatro templates Word institucionais em vigor (estágio e dissertação/projeto, PT e EN) |
| `assets/templates/eng-mecanica/` | Templates próprias da licenciatura (DCM, OM1, Projeto Mecânico, duas apresentações), já com o logótipo da ULO |
| `assets/templates/mestrado-pde/` | Templates próprias de UC do mestrado (Design Sustentável em PT e EN; apresentação de Introdução à Investigação) |

## Plataforma de execução

As regras académicas (Passos 0 a 5) são as mesmas em qualquer plataforma. Esta secção define só a mecânica. Identificar a plataforma pelas ferramentas realmente disponíveis, não por suposição: um nome de ferramenta que não existe na sessão faz perder tempo ou falhar a entrega.

| Ação | Claude Code (terminal, app de desktop, IDE) | Claude.ai (web, app) | ChatGPT |
|---|---|---|---|
| Perguntas fechadas do Passo 0 | `AskUserQuestion` | `ask_user_input_v0`, quando disponível | mecanismo nativo de perguntas rápidas, se existir; senão texto corrido |
| Conversão de documentos pequenos | ler o ficheiro diretamente (`Read`) | sugerir Gemini + `references/shared/prompt-conversao-gemini.md` (poupa limites do Claude) | idem (opcional) |
| Documentos grandes / `.pdf` | ler com `Read` (páginas) ou seguir a skill `pdf` | enviar diretamente; seguir a skill de PDF disponível | enviar diretamente; ferramenta de leitura de ficheiros |
| Editar `.docx` / `.pptx` | seguir a skill `docx` / `pptx` | seguir a skill `docx` / `pptx` | ferramenta/canvas de edição de documentos |
| Área de trabalho | pasta da sessão (rascunhos no scratchpad, se existir) | `/home/claude/` | sandbox de ficheiros da sessão |
| Entrega do ficheiro final | guardar na pasta da sessão (ou onde o utilizador indicar) e, se existir, enviar com `SendUserFile` | guardar em `/mnt/user-data/outputs/` e usar `present_files` | download/anexo nativo |

Noutra plataforma: usar só ferramentas e caminhos efetivamente disponíveis, perguntar o mínimo e não presumir ferramentas exclusivas de Claude ou ChatGPT.

## Passo 0 — Pedido curto ou trabalho completo

**Pedido curto** (corrigir, reescrever, melhorar, encurtar ou traduzir um texto colado, até cerca de uma página, sem ficheiro pedido): **não fazer perguntas**. Manter a língua do texto (salvo pedido de tradução), deduzir o curso e a UC das pistas que existirem (`references/cursos.md`) e, sem pistas, usar G1 com `guia-geral.md` / `general-guide.md`. Ler os guias (Passo 2) e devolver o texto. Quem cola um parágrafo quer o parágrafo de volta, não um questionário; se o curso ou a UC mudarem algo importante, acrescentar no fim uma linha curta a dizer o que se assumiu.

**Trabalho completo** (relatório, capítulo, apresentação, ficheiro Word/PowerPoint, revisão de um relatório): fazer as perguntas abaixo, mas só as que ainda não têm resposta óbvia pelo que o utilizador já disse. Usar o mecanismo de perguntas da secção anterior para as fechadas, todas de uma vez; as outras podem ser em texto corrido.

1. **Curso e UC.** "De que curso e de que UC (ou Estágio, Projeto, Dissertação)?" Determina a pasta de curso e o ficheiro/linha de UC. Se só houver um curso plausível pelas pistas de `references/cursos.md`, não perguntar o curso.
2. **Língua de entrega: português ou inglês?** Regras: se o pedido é reescrever, corrigir ou rever um texto existente, manter a língua desse texto (salvo pedido de tradução); se o utilizador nomear a língua, usá-la; se o enunciado a fixar, usá-la; se o curso só admitir português (ver `curso.md`), usar português (na licenciatura, tudo é em português exceto a UC de **Inglês**, cujos trabalhos são sempre em inglês); caso contrário perguntar. A língua da conversa **não** decide a língua do documento. Não misturar línguas no mesmo documento, exceto Resumo em PT + Abstract em EN nos trabalhos em português.
3. **Documentos de contexto** (PDFs, áudios, notas, resumos). Pequenos (até ~2 páginas cada): sugerir converter com Gemini e colar o resultado. Grandes: pedir o envio direto.
4. **Enunciado** do trabalho: colar o texto; se longo, mesma lógica do ponto 3.
5. **Texto ou ficheiro:** "Queres o texto para colares tu, ou crio já o ficheiro Word?" Se for para **rever** um relatório existente, ir ao Passo 4.
6. **Só se pertinente:** trabalho em grupo (nomes e números na capa), requisitos do docente que substituam a template (nº de páginas, tipo de letra, formato curto tipo paper, dispensa de Resumo/Abstract), prazo, norma de citação exigida.

## Passo 1 — Identificar o curso e a UC

1. Curso: `references/cursos.md`. Pasta do curso: `references/cursos/<id>/`.
2. UC: consultar a lista do `curso.md` do curso. A UC pode ser dita em português, em inglês ou por sigla ("OM1", "PAF", "DCM", "PDE"...). Se não corresponder claramente a nenhuma, **perguntar**, não adivinhar (num pedido curto, usar G1 em vez de perguntar). A pergunta compensa porque UCs de nome parecido têm géneros e templates diferentes (OM1 e OM2, Estágio da licenciatura e do mestrado).
3. Se o pedido for de um curso ainda não registado, dizê-lo e usar G1 como base, ou propor acrescentar o curso (`references/cursos.md`, "Como adicionar um curso novo").

## Passo 2 — Ler os guias (sempre, antes de escrever)

Os guias descrevem os maneirismos de relatórios reais e aprovados; escritos de memória, os textos regressam ao estilo genérico de IA que esta skill existe para evitar.

Com a língua de entrega `L` (`pt` ou `en`) e o curso `C`, ler por esta ordem:

1. `references/shared/pt/guia-geral.md` (PT) ou `references/shared/en/general-guide.md` (EN);
2. o ficheiro da UC: `references/cursos/C/L/ucs/<slug>.md`, se existir. Indica os géneros a usar, a estrutura e os ajustes. Se não existir (licenciatura), a tabela UC → género do `curso.md` diz qual género usar. **UC sem género validado usa sempre G1 (Estágio)**. Na licenciatura, a UC de Inglês escreve-se em inglês, com `shared/en/` e G1;
3. as secções de `generos-base.md` / `base-genres.md` que o ficheiro da UC ou o `curso.md` nomear (só essas). Cada género vai do título `## G<n>` até ao `## ` seguinte; com terminal, extrai-se num só comando, por exemplo G1:

   ```bash
   awk '/^## /{p=/^## G1 /} p' references/shared/pt/generos-base.md
   ```

   Para G2 e G5, usar `/^## G[25] /`.

**Avisos ao utilizador — género e template são coisas diferentes:**
- **Género (registo da escrita):** a origem do género (validado, herdado ou G1 por omissão) **não se comunica**. Para o utilizador é só "o estilo da UC", e um aviso sobre isso só gera dúvidas sem lhe dar nada para fazer.
- **Template (ficheiro Word/PowerPoint):** quando não existe template própria da UC e se usa a de Estágio (ou outra adaptada), **avisar numa frase**, porque o utilizador pode ter uma template do docente que deva prevalecer.

**Regra geral (sempre):** registo impessoal por omissão. A 1.ª pessoa do plural só em Resumo/Abstract, Agradecimentos e, pontualmente, na Conclusão.

## Passo 3 — Escrever ou traduzir o texto

**Em português:** seguir rigorosamente o género (conectores preferidos, fórmulas fixas, tipo de marcadores, legendas, checklist) e o ficheiro da UC. Evitar a linguagem típica de IA (`guia-geral.md` §2).

**Em inglês:** o inglês é o **português validado, traduzido**, não inglês genérico. Decidir cada frase pelo padrão português (construção impessoal, conector, comprimento da frase, fórmula fixa) e só depois passá-la para inglês com a **tabela de transferência** de `references/shared/en/general-guide.md` §5. Inglês britânico. Manter as fórmulas fixas dos géneros (ex.: "This Network X defines...", "By comparing them, it is verified that...", "Due to..., ..."). Se o utilizador pedir para **traduzir** um texto que já esteja no registo PT, preservar a estrutura, a ordem das ideias, o comprimento das frases e as fórmulas, e converter só as palavras.

**Padrões de IA a evitar, em qualquer língua:** a lista completa está no §2 do guia geral (`guia-geral.md` / `general-guide.md`) e mantém-se só lá, para não haver duas versões a divergir. Antes de entregar, reler o texto contra essa lista; os deslizes mais frequentes são o travessão longo (—) a meio de frase, os conectores "além disso"/"furthermore" por defeito e a 1.ª pessoa do plural fora dos sítios onde é permitida. O docente reconhece estes padrões como escrita de IA, e é isso que penaliza o trabalho, mais do que qualquer erro técnico.

Aplica-se a qualquer output de texto, gere-se ou não um ficheiro a seguir.

## Passo 4 — Rever um relatório existente

Aplica-se quando o utilizador pede para **rever, corrigir, verificar ou dar feedback** sobre um relatório já escrito (`.docx`/`.pdf`), mesmo em formulações informais ("dá uma vista de olhos", "o que está mal aqui?"). Ler `references/shared/rever-relatorio.md` e segui-lo: a revisão cobre sempre conteúdo, gramática e registo, e formatação face à template.

## Passo 5 — Gerar um ficheiro Word ou PowerPoint

Ler `references/shared/gerar-ficheiro.md` e segui-lo: diz qual a template de cada tipo de trabalho e como a adaptar. Partir sempre de uma template de `assets/templates/`, nunca de um documento em branco, e escrever o conteúdo no registo da UC (Passos 2 e 3).

## Manutenção da skill

Quando o utilizador partilhar um relatório real de uma UC, quiser refinar um ficheiro da skill ou acrescentar um curso, ler `references/manutencao.md`.
