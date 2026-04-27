---
name: spec-researcher
description: Performs structured codebase research before creating or updating specs with tlc-spec-driven. Explores impact areas, root causes, implementation approaches, test gaps, and maps affected specs. Generates research reports in reports/ with handoff to tlc-spec-driven. Use when 'research this', 'investigate before specifying', 'research impact of', 'pesquisa esse bug', 'pesquisa essa feature', 'analisa o impacto', 'research before spec', 'o que precisa mudar para', 'mapeia dependências', 'investiga antes de especificar', 'explora o codebase para', 'research refactoring', 'analisa performance de', 'mapeia migração'. Supports bug investigation, feature analysis, refactoring, performance, and migration research. Do NOT use for implementing fixes (use tlc-spec-driven), root-cause audits from symptoms (use code-auditor), or codebase navigau\      tion (use codenavi).
license: CC-BY-4.0
metadata:
  author: guilhermejorgee
  version: 1.0.0
---

# Spec Researcher

Realiza pesquisa estruturada no codebase antes da criação ou atualização de especificações com `tlc-spec-driven`. Explora o código via sub-agents Explore, analisa impacto, testes, specs existentes, e gera um relatório em `reports/` com handoff claro para o próximo passo.

## Workflow

```
INTAKE → EXPLORAÇÃO → ANÁLISE → RELATÓRIO → HANDOFF
```

---

## Fase 1 — Intake

Classifique o tipo de research e extraia o contexto necessário:

| Tipo | O que capturar |
|------|---------------|
| **Bug** | Sintoma, onde ocorre, reprodutibilidade, logs/evidências |
| **Feature** | O que se quer adicionar, escopo esperado, motivação |
| **Refactoring** | O que reestruturar, motivação, restrições |
| **Performance** | Gargalo observado, métricas, condições |
| **Migration** | O que migrar (lib, framework, API), versões origem/destino |

Se o contexto for insuficiente, faça **uma pergunta focada** ao usuário. Não prossiga com ambiguidade.

Após entender o escopo, abra o `manage_todo_list` com as fases:
1. Intake e classificação
2. Exploração do codebase
3. Análise de impacto, testes e propostas
4. Correlação com specs existentes
5. Síntese e relatório
6. Handoff para tlc-spec-driven

---

## Fase 2 — Exploração (Explore Sub-agents)

**Sempre use sub-agents Explore para explorar o codebase. Nunca leia arquivos-fonte diretamente na fase de descoberta.** Isso preserva a janela de contexto para raciocínio e síntese.

### Estratégia por tipo

**Bug:**
1. Explore: mapear o fluxo onde o bug ocorre (entry point → saída)
2. Explore: identificar dependências do módulo afetado
3. Explore: buscar testes existentes que cobrem o cenário
4. Explore: verificar se o padrão problemático se repete em outros pontos

**Feature:**
1. Explore: mapear módulos que serão tocados pela feature
2. Explore: identificar padrões existentes similares ao que será implementado
3. Explore: mapear integrações e contratos afetados
4. Explore: verificar cobertura de testes nos módulos impactados

**Refactoring:**
1. Explore: mapear todos os consumidores do código a refatorar
2. Explore: identificar dependências diretas e indiretas
3. Explore: mapear testes que validam o comportamento atual
4. Explore: buscar padrões target no codebase (como o código deveria ficar)

**Performance:**
1. Explore: mapear o fluxo crítico (hot path)
2. Explore: identificar operações custosas (I/O, loops, alocações)
3. Explore: verificar se existem caches, pools ou otimizações já implementadas
4. Explore: buscar métricas ou benchmarks existentes

**Migration:**
1. Explore: mapear todos os pontos de uso da lib/API antiga
2. Explore: verificar padrões de uso (import simples vs. uso profundo/customizado)
3. Explore: mapear testes que dependem da lib/API antiga
4. Explore: buscar breaking changes entre versões (usar web search se necessário)

### Regras de uso do Explore

- Especifique o nível de thoroughness: `quick`, `medium` ou `thorough`
- Inclua a pergunta específica que precisa ser respondida — não envie prompts vagos
- Execute explorações independentes em paralelo quando possível
- Use `read_file` e `grep_search` diretamente apenas para: specs (`.specs/`), configs pequenos, e trechos pontuais já identificados via Explore

### Contexto histórico

Após a exploração principal, verifique mudanças recentes nos arquivos afetados:
- Use `git log --oneline -10 -- <arquivo>` para os arquivos mais críticos
- Identifique se houve mudanças recentes que possam estar relacionadas ao problema
- Note autores e datas para contexto temporal

---

## Fase 3 — Análise

Com os achados do Explore, construa a análise em quatro dimensões:

### 3.1 — Impacto

Para cada arquivo/módulo afetado, documente:
- **O que muda:** descrição concreta da alteração necessária
- **Por que muda:** justificativa vinculada ao objetivo do research
- **Risco:** baixo/médio/alto — baseado em acoplamento, cobertura de testes, complexidade
- **Dependências:** o que mais é afetado em cascata

### 3.2 — Testes

Analise a cobertura de testes na área impactada:
- **Testes existentes que cobrem o cenário:** listar com avaliação se cumprem o propósito
- **Testes que não cumprem seu propósito:** explicar por que falham em validar o comportamento esperado
- **Gaps de cobertura:** cenários críticos sem teste
- **Novos testes necessários:** listar com descrição do que cada teste deve validar

### 3.3 — Concerns transversais

Verifique se a mudança impacta preocupações transversais:
- **Error handling:** a mudança afeta caminhos de tratamento de erro?
- **Logging/observabilidade:** logs precisam ser atualizados?
- **Segurança:** há implicações de autenticação, autorização, ou sanitização?
- **Performance:** a mudança pode introduzir regressão de performance?

Só inclua no relatório os concerns que forem relevantes — não force seções vazias.

### 3.4 — Propostas

Apresente 2-3 abordagens viáveis (quando aplicável):

```
### Proposta A: [Nome]
- **Descrição:** [O que faz e como]
- **Prós:** [vantagens]
- **Contras:** [desvantagens]
- **Complexidade:** Baixa | Média | Alta
- **Arquivos impactados:** [lista]
```

Para bugs com causa raiz clara ou cenários com uma única solução viável, uma proposta é suficiente. Justifique quando há apenas uma opção.

---

## Fase 4 — Correlação com Specs

Leia os diretórios do `.specs/` para mapear specs afetadas. Se `.specs/` não existir, registre no relatório que o projeto não tem specs inicializadas e sugira inicializar com `tlc-spec-driven` como parte do handoff.

**Verificar sempre (quando `.specs/` existir):**
- `.specs/features/` — specs cujo escopo se sobrepõe com os arquivos pesquisados
- `.specs/project/STATE.md` — decisões, blockers ou concerns relevantes
- `.specs/codebase/` — arquitetura, conventions, concerns documentados
- `.specs/project/ROADMAP.md` — features planejadas que podem ser afetadas

**Para cada spec relevante:**
- Indique se precisa **atualização** (e o que mudar) ou **depreciar** (e por quê)
- Se o research revela que uma spec está incompleta ou incorreta, documente
- Referencie specs pelo caminho relativo (ex: `.specs/features/auth/spec.md`)

**Leia specs diretamente** (não via Explore) — são documentos estruturados curtos, não código-fonte.

---

## Fase 5 — Relatório

Gere o relatório em `reports/` com o nome: `research-[tipo]-[slug].md`

Exemplos:
- `research-bug-timeout-translation.md`
- `research-feature-batch-download.md`
- `research-refactoring-auth-module.md`
- `research-performance-pipeline-bottleneck.md`
- `research-migration-express-to-fastify.md`

### Estrutura do Relatório

```markdown
# Research: [Título descritivo]

**Tipo:** Bug | Feature | Refactoring | Performance | Migration
**Data:** [data]
**Solicitação:** [resumo do que o usuário pediu]

---

## Resumo Executivo

[2-3 parágrafos: síntese dos achados principais, conclusão, e recomendação]

## Análise de Impacto

### Arquivos e Módulos Afetados

| Arquivo | O que muda | Risco | Dependências |
|---------|-----------|-------|--------------|
| `path/file.js` | [alteração] | Médio | [deps] |

### Efeitos em Cascata

[Como as mudanças propagam por módulos dependentes]

## [Seção específica do tipo — ver abaixo]

## Análise de Testes

### Testes Existentes
- `test/file.test.js` — [cobre cenário X | não cobre cenário Y]

### Gaps de Cobertura
- [cenário não coberto]

### Novos Testes Necessários
- [descrição do teste] — valida [comportamento esperado]

## Concerns Transversais

[Apenas os concerns relevantes identificados na Fase 3.3]

## Impacto em Specs

### Specs que Precisam Atualização
- `.specs/features/X/spec.md` — [o que atualizar e por quê]

### Specs para Depreciar
- [se aplicável]

### Novas Specs Necessárias
- [se o research revela necessidade de spec nova]

## Propostas

### Proposta A: [Nome]
- **Descrição:** [o que faz]
- **Prós:** [vantagens]
- **Contras:** [desvantagens]
- **Complexidade:** Baixa | Média | Alta

### Proposta B: [Nome]
[...]

**Proposta recomendada:** [A ou B] — [justificativa em uma frase]

## Próximos Passos — tlc-spec-driven

**Comando sugerido (copie e cole, anexando o relatório com `#file:`):**
> [comando exato + `#file:reports/research-[tipo]-[slug].md`]

**Contexto para a especificação:**
- [ponto-chave 1 que deve entrar na spec]
- [ponto-chave 2]
- [ponto-chave 3]
```

### Seções específicas por tipo

Adicionar entre "Análise de Impacto" e "Análise de Testes":

**Bug → "Causa Raiz":**
- Descrição da causa raiz
- Como reproduzir
- Comportamento atual vs. esperado
- Pontos onde o mesmo anti-pattern se repete

**Feature → "Viabilidade Técnica":**
- Padrões existentes reutilizáveis
- Integrações necessárias
- Restrições técnicas identificadas

**Refactoring → "Estado Atual vs. Estado Desejado":**
- Padrão atual (com referências ao código)
- Padrão target
- Estratégia de migração incremental (se aplicável)

**Performance → "Diagnóstico de Performance":**
- Fluxo crítico mapeado
- Operações custosas identificadas
- Métricas baseline (se disponíveis)

**Migration → "Mapeamento de Migração":**
- Pontos de uso da API/lib antiga (quantidade e complexidade)
- Breaking changes entre versões
- Compatibilidade com código existente

---

## Fase 6 — Handoff

Após gerar o relatório:

1. Apresente um **resumo executivo** ao usuário (3-5 bullet points)
2. Indique o **comando exato** para o `tlc-spec-driven`, incluindo referência explícita ao relatório:
   - Bug simples → `quick fix [slug]. Read reports/research-bug-[slug].md for full context.`
   - Bug complexo → `specify feature [slug-fix]. Read reports/research-bug-[slug].md for full context.`
   - Feature → `specify feature [slug]. Read reports/research-feature-[slug].md for full context.`
   - Refactoring → `specify feature [slug-refactoring]. Read reports/research-refactoring-[slug].md for full context.`
   - Performance → `specify feature [slug-optimization]. Read reports/research-performance-[slug].md for full context.`
   - Migration → `specify feature [slug-migration]. Read reports/research-migration-[slug].md for full context.`
3. **Instrua o usuário a anexar o relatório** na mensagem ao tlc-spec-driven usando `#file:` para garantir que o agente receba o contexto completo. Exemplo:
   > `specify feature [slug]. Read the research report for full context: #file:reports/research-[tipo]-[slug].md`
4. Liste os **pontos-chave** que devem ser comunicados ao tlc-spec-driven na hora da especificação
5. Se o research identificou **riscos altos**, destaque-os explicitamente
6. Referencie o relatório: "Relatório completo em `reports/research-[tipo]-[slug].md`"

---

## Diferenciação de Outras Skills

| Situação | Skill correta |
|----------|--------------|
| "O que está causando esse erro?" (diagnóstico puro) | `code-auditor` |
| "Preciso entender o impacto antes de especificar" | `spec-researcher` |
| "Especifica essa feature" (já sabe o que fazer) | `tlc-spec-driven` |
| "Como esse módulo funciona?" (navegação) | `codenavi` |
| "Implementa esse fix" (já tem spec) | `tlc-spec-driven` |

**Regra prática:** Se o objetivo final é criar ou atualizar uma spec e o usuário precisa de research antes, use esta skill. Se é diagnosticar um sintoma sem necessariamente especificar depois, use `code-auditor`.

---

## Exemplos

### Exemplo 1: Bug Research

Usuário diz: "pesquisa esse bug: o download trava quando o livro tem mais de 50 capítulos"

Ações:
1. Intake: classificar como Bug, capturar sintoma (travamento), condição (>50 capítulos)
2. Explore: mapear fluxo de download (downloader.js → pipeline.js → epub.js)
3. Explore: identificar onde o número de capítulos afeta o fluxo
4. Explore: buscar testes de download com muitos capítulos
5. Análise: impacto, causa raiz, testes gaps, propostas
6. Correlação: verificar specs de download em `.specs/`
7. Relatório: `reports/research-bug-download-many-chapters.md`
8. Handoff: sugerir `specify feature fix-download-chapter-limit`

### Exemplo 2: Feature Research

Usuário diz: "researcha o impacto de adicionar tradução em batch"

Ações:
1. Intake: classificar como Feature, capturar escopo (batch translation)
2. Explore: mapear módulo de tradução (`translate/`, `translation-pipeline.js`)
3. Explore: identificar pontos de extensão para batch processing
4. Explore: mapear integrações (`jobs.js`, `pipeline.js`)
5. Explore: verificar testes da tradução
6. Análise: impacto, viabilidade, testes, propostas
7. Correlação: verificar specs de tradução em `.specs/`
8. Relatório: `reports/research-feature-batch-translation.md`
9. Handoff: sugerir `specify feature batch-translation`

### Exemplo 3: Migration Research

Usuário diz: "mapeia dependências para migrar de express para fastify"

Ações:
1. Intake: classificar como Migration, capturar origem (express), destino (fastify)
2. Explore: mapear todos os usos de express (app, router, middleware)
3. Explore: identificar middleware customizado e compatibilidade
4. Explore: mapear testes que dependem de express
5. Explore: buscar breaking changes express→fastify (web search)
6. Análise: mapeamento de migração, impacto, testes, propostas
7. Correlação: verificar specs afetadas
8. Relatório: `reports/research-migration-express-to-fastify.md`
9. Handoff: sugerir `specify feature express-to-fastify-migration`
