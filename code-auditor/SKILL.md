---
name: code-auditor
description: Performs deep root-cause audits from symptoms or reported problems in the codebase. Investigates across modules, traces causality chains, identifies anti-patterns, and proposes corrective solutions with severity classification. Generates audit reports in reports/ with handoff suggestions for tlc-spec-driven. Use when 'audit this', 'root cause analysis', 'why is this failing', 'audita esse problema', 'encontra a causa raiz', 'analisa esse erro', 'investiga esse bug a fundo', 'auditoria de seguranca', 'auditoria de performance', 'auditoria de arquitetura', 'what is causing this', 'diagnostica esse problema', 'por que isso esta quebrando', 'faz uma auditoria'. Do NOT use for pre-spec research or exploration (use spec-researcher), codebase navigation (use codenavi), or implementing fixes (use tlc-spec-driven).
license: CC-BY-4.0
metadata:
  author: guilhermejorgee
  version: 1.0.0
---

# Code Auditor

Realiza auditorias profundas de root cause a partir de sintomas ou problemas reportados. Investiga transversalmente módulos, traça cadeias de causalidade, identifica anti-patterns, e propõe soluções corretivas com classificação de severidade. Gera relatórios de auditoria em `reports/` com handoff para `tlc-spec-driven`.

## Diferença do spec-researcher

- **spec-researcher**: Exploração pré-spec — mapeia impacto e viabilidade antes de especificar. Foco em preparação.
- **code-auditor**: Investigação profunda — traça do sintoma até a causa raiz. Foco em diagnóstico e solução.

Se o usuário quer "pesquisar antes de especificar", use spec-researcher. Se quer "entender por que algo está quebrando/falhando/errado", use code-auditor.

## Workflow

```
INTAKE → INVESTIGAÇÃO → DIAGNÓSTICO → CORRELAÇÃO SPECS → RELATÓRIO → HANDOFF
```

---

## Fase 1 — Intake

Colete e classifique o problema reportado:

| Tipo | O que capturar |
|------|---------------|
| **Bug/Erro** | Sintoma exato, mensagens de erro, reprodutibilidade, frequência, logs |
| **Arquitetura** | Preocupação específica, módulos envolvidos, o que motivou a suspeita |
| **Segurança** | Vetor de ataque ou concern, componentes expostos, contexto de uso |
| **Performance** | Sintoma (lentidão, timeout, uso de memória), condições, métricas se disponíveis |

**Regras do intake:**
- Se o problema for vago, faça **uma pergunta focada** para esclarecer. Não prossiga com ambiguidade.
- Se o usuário fornecer logs ou mensagens de erro, extraia os dados-chave antes de iniciar a investigação.
- Classifique a **severidade inicial** com base no impacto descrito: Crítico | Alto | Médio | Baixo.

Após entender o escopo, abra o `manage_todo_list` com as fases:
1. Intake e classificação do problema
2. Investigação no codebase (Explore)
3. Diagnóstico de causa raiz
4. Correlação com specs existentes
5. Síntese e relatório de auditoria
6. Handoff para tlc-spec-driven

---

## Fase 2 — Investigação (Explore Sub-agents)

**Sempre use sub-agents Explore para explorar o codebase. Nunca leia arquivos-fonte diretamente na fase de investigação.** Isso preserva a janela de contexto principal para raciocínio, correlação e síntese.

### Estratégia investigativa

A investigação segue o método **"do sintoma à raiz"** — comece pelo ponto onde o problema se manifesta e trace para trás.

**Rodada 1 — Localizar o sintoma:**
1. Explore (quick): Encontrar o ponto exato no código onde o sintoma se manifesta (arquivo, função, linha)
2. Explore (medium): Mapear o fluxo que leva até esse ponto (quem chama, de onde vêm os dados)

**Rodada 2 — Traçar a cadeia causal:**
3. Explore (medium): Para cada nó do fluxo, verificar tratamento de erro, validações, e edge cases
4. Explore (medium): Investigar dependências externas do fluxo (DB, APIs, configs, serviços)

**Rodada 3 — Expandir o raio de investigação:**
5. Explore (thorough): Buscar se o padrão problemático se repete em outros módulos
6. Explore (quick): Verificar histórico git dos arquivos críticos (`git log --oneline -10 -- <arquivo>`)

**Rodada 4 — Validar hipóteses (quando necessário):**
7. Explore (medium): Investigar cenários específicos baseados nas hipóteses formadas nas rodadas anteriores

### Regras de uso do Explore

- Especifique o nível de thoroughness: `quick`, `medium` ou `thorough`
- Inclua a pergunta específica que precisa ser respondida — não envie prompts vagos
- Execute explorações independentes em paralelo quando possível
- Use `read_file` e `grep_search` diretamente apenas para: specs (`.specs/`), configs pequenos, e trechos pontuais **já identificados** via Explore
- Cada chamada ao Explore deve ter um objetivo claro e atômico. Evite "explore tudo sobre X"

### Adaptação por tipo de auditoria

**Bug/Erro:**
- Priorize o stack trace / mensagem de erro como ponto de partida
- Trace o fluxo de dados de trás pra frente (onde o dado corrompeu?)
- Verifique condições de corrida, race conditions, estado compartilhado

**Arquitetura:**
- Mapeie dependências entre módulos (quem depende de quem)
- Identifique acoplamentos excessivos, responsabilidades misturadas
- Verifique se existem abstrações quebradas ou leaky abstractions

**Segurança:**
- Mapeie input boundaries (onde dados externos entram no sistema)
- Trace o fluxo de dados sensíveis (credenciais, tokens, PII)
- Verifique sanitização, validação, e controle de acesso

**Performance:**
- Mapeie o hot path completo (do request à response)
- Identifique operações O(n²), queries N+1, loops síncronos bloqueantes
- Verifique uso de caches, pools de conexão, e estratégias de buffering

---

## Fase 3 — Diagnóstico

Com os achados da investigação, construa o diagnóstico estruturado.

### 3.1 — Cadeia de causalidade

Trace a cadeia completa: **Sintoma → Causa imediata → Causa intermediária → Causa raiz**

```
Sintoma: [o que o usuário observa]
  ↑ causado por
Causa imediata: [o que diretamente produz o sintoma]
  ↑ causado por
Causa intermediária: [condição ou decisão que permite a causa imediata]
  ↑ causado por
Causa raiz: [o problema fundamental que origina toda a cadeia]
```

Nem todo problema tem 4 níveis. Use quantos forem necessários para chegar à causa real. O importante é não parar na causa imediata — vá até a raiz.

### 3.2 — Classificação de severidade

Para cada achado da auditoria, classifique:

| Severidade | Critério |
|-----------|---------|
| **Crítico** | Quebra funcionalidade core, perda de dados, vulnerabilidade explorável |
| **Alto** | Impacta muitos usuários/fluxos, workaround difícil, degradação significativa |
| **Médio** | Impacta caso de uso específico, workaround existe, degradação moderada |
| **Baixo** | Inconveniência, edge case raro, melhoria de qualidade de código |

### 3.3 — Anti-patterns identificados

Para cada anti-pattern encontrado, documente:
- **Nome/descrição** do anti-pattern
- **Onde ocorre** (arquivos e linhas específicos)
- **Quantas vezes se repete** no codebase
- **Por que é problemático** no contexto deste sistema
- **Padrão correto** que deveria substituí-lo

### 3.4 — Propostas de correção

Para cada causa raiz, apresente soluções concretas:

```
### Correção: [Nome descritivo]
- **Causa raiz endereçada:** [ref à causa raiz]
- **O que fazer:** [descrição concreta da mudança]
- **Arquivos impactados:** [lista]
- **Risco da mudança:** Baixo | Médio | Alto
- **Complexidade:** Baixa | Média | Alta
- **Dependências:** [outras correções que precisam vir antes/junto]
```

Se há múltiplas abordagens para resolver a mesma causa raiz, apresente como alternativas com prós/contras. Se há uma única solução viável, justifique.

---

## Fase 4 — Correlação com Specs

Leia os diretórios do `.specs/` para mapear specs relacionadas ao problema auditado. Se `.specs/` não existir, registre no relatório que o projeto não tem specs inicializadas e sugira inicializar com `tlc-spec-driven`.

**Verificar sempre (quando `.specs/` existir):**
- `.specs/features/` — specs cujo escopo toca os arquivos/módulos auditados
- `.specs/project/STATE.md` — decisões, blockers ou concerns já documentados sobre o problema
- `.specs/codebase/` — arquitetura, conventions, e concerns que contextualizam o achado
- `.specs/project/ROADMAP.md` — features planejadas que podem ser afetadas pela correção

**Para cada spec relevante:**
- Indique no relatório: esta spec tem relação com o problema auditado?
- A spec precisa de **atualização** para refletir o achado? (o que mudar)
- A correção proposta **conflita** com alguma spec existente?
- Há specs que evidenciam que o problema já era **conhecido mas não tratado**?

**Leia specs diretamente** (não via Explore) — são documentos estruturados curtos, não código-fonte.

Essa fase garante que quando o `tlc-spec-driven` for usado para especificar a correção, o agente já tenha ciência do contexto de specs existente.

---

## Fase 5 — Relatório

Gere o relatório em `reports/` com o nome: `audit-[tipo]-[slug].md`

Exemplos:
- `audit-bug-race-condition-download.md`
- `audit-security-auth-token-exposure.md`
- `audit-performance-pipeline-bottleneck.md`
- `audit-architecture-coupling-translate-module.md`

### Estrutura do Relatório

```markdown
# Auditoria: [Título descritivo]

**Tipo:** Bug | Arquitetura | Segurança | Performance
**Severidade geral:** Crítico | Alto | Médio | Baixo
**Data:** [data]
**Problema reportado:** [resumo do que o usuário descreveu]

---

## Resumo Executivo

[2-3 parágrafos: síntese do diagnóstico, causa raiz principal, e recomendação de ação]

## Cadeia de Causalidade

```
Sintoma: [descrição]
  ↑
Causa imediata: [descrição]
  ↑
Causa raiz: [descrição]
```

## Evidências

### [Achado 1]
- **Arquivo(s):** [caminhos]
- **Severidade:** [nível]
- **Descrição:** [o que foi encontrado]
- **Evidência:** [trecho de código ou referência à linha]

### [Achado 2]
[...]

## Anti-Patterns Identificados

### [Anti-pattern 1]
- **Ocorrências:** [quantidade e locais]
- **Impacto:** [por que é problemático]
- **Padrão correto:** [o que deveria ser]

## Propostas de Correção

### Correção 1: [Nome]
- **Causa raiz endereçada:** [ref]
- **O que fazer:** [descrição]
- **Arquivos impactados:** [lista]
- **Risco:** [nível]
- **Complexidade:** [nível]

### Correção 2: [Nome]
[...]

**Ordem sugerida de implementação:** [sequência recomendada com justificativa]

## Impacto em Specs

### Specs Relacionadas
- `.specs/features/X/spec.md` — [relação com o problema e se precisa atualização]

### Novas Specs Necessárias
- [se a auditoria revela necessidade de spec nova]

## Handoff — tlc-spec-driven

**Comando sugerido (copie e cole, anexando o relatório com `#file:`):**
> [comando exato + `#file:reports/audit-[tipo]-[slug].md`]

**Contexto a passar para o tlc-spec-driven:**
- [ponto-chave 1 que deve entrar na spec]
- [ponto-chave 2]
- [ponto-chave 3]

**Specs existentes que o tlc-spec-driven deve consultar:**
- [lista de specs relevantes encontradas na Fase 4]
```

---

## Fase 6 — Handoff

Após gerar o relatório:

1. Apresente um **resumo executivo** ao usuário com os achados principais (3-5 bullet points)
2. Indique a **severidade geral** e a **causa raiz** em uma frase
3. Sugira o **tipo de spec** adequado para o `tlc-spec-driven`, incluindo referência explícita ao relatório:
   - Bug simples → `quick fix [slug]. Read reports/audit-[tipo]-[slug].md for full context.`
   - Bug complexo → `specify feature [slug-fix]. Read reports/audit-[tipo]-[slug].md for full context.`
   - Problema arquitetural → `specify feature [slug-refactoring]. Read reports/audit-[tipo]-[slug].md for full context.`
   - Problema de segurança → `specify feature [slug-security-fix]. Read reports/audit-[tipo]-[slug].md for full context.`
   - Problema de performance → `specify feature [slug-optimization]. Read reports/audit-[tipo]-[slug].md for full context.`
4. **Instrua o usuário a anexar o relatório** na mensagem ao tlc-spec-driven usando `#file:` para garantir que o agente receba o contexto completo. Exemplo:
   > `specify feature [slug-fix]. Read the audit report for full context: #file:reports/audit-[tipo]-[slug].md`
5. Liste o **contexto exato** que o usuário deve passar ao `tlc-spec-driven` ao criar a spec de correção — incluindo specs que têm relação
6. Se a auditoria identificou **achados críticos** que requerem ação imediata, destaque-os explicitamente
7. Referencie o relatório: "Relatório completo em `reports/audit-[tipo]-[slug].md`"

---

## Princípios da Auditoria

1. **Evidência sobre opinião.** Toda afirmação do relatório deve ser sustentada por referência ao código, log, ou comportamento observado. Sem achismos.
2. **Causa raiz, não sintoma.** Não pare na primeira explicação que parece plausível. Pergunte "por que isso acontece?" até chegar à raiz.
3. **Impacto transversal.** Se um anti-pattern existe em um lugar, provavelmente existe em outros. Sempre verifique.
4. **Correção proporcional.** A correção deve ser proporcional ao problema. Não proponha reescrever um módulo inteiro por um bug pontual.
5. **Contexto de specs.** Sempre cruze os achados com specs existentes do `tlc-spec-driven`. Isso cria continuidade entre auditoria e especificação.

## Troubleshooting

### Problema não reproduzível com as informações fornecidas
Peça ao usuário: logs, mensagens de erro exatas, passos para reproduzir, ou contexto de ambiente. Documente no relatório o que foi possível investigar e o que ficou inconclusivo.

### `.specs/` não existe no projeto
Registre no relatório e sugira no handoff que o usuário inicialize o `tlc-spec-driven` com `initialize project` antes de criar specs de correção.

### Causa raiz em dependência externa (lib, serviço)
Documente a causa raiz na dependência, verifique se há workaround no código do projeto, e sugira issue upstream se aplicável.

## Exemplos

### Example 1: Bug de runtime

User says: "O download de livros está falhando com timeout depois de 30 segundos"
Ações:
1. Intake: classificar como Bug/Erro, severidade inicial Alta
2. Explore: localizar onde o timeout é configurado e o fluxo de download
3. Explore: traçar o fluxo do request até a falha
4. Explore: verificar se o timeout é hardcoded ou configurável
5. Explore: buscar se o mesmo pattern de timeout existe em outros fluxos
6. Diagnóstico: cadeia causal (timeout fixo → request grande → sem retry/chunking)
7. Correlação: verificar se há spec de download em `.specs/features/`
8. Relatório: `reports/audit-bug-download-timeout.md`
9. Handoff: sugerir `quick fix download-timeout` com contexto dos achados

### Exemplo 2: Auditoria de segurança

Usuário diz: "Audita a segurança do módulo de autenticação"
Ações:
1. Intake: classificar como Segurança, mapear módulos de auth
2. Explore: mapear todos os endpoints e middleware de auth
3. Explore: verificar como tokens são gerados, armazenados e validados
4. Explore: buscar input boundaries sem sanitização
5. Explore: verificar se há segredos hardcoded ou expostos
6. Diagnóstico: classificar cada achado por severidade OWASP
7. Correlação: verificar specs de auth em `.specs/`
8. Relatório: `reports/audit-security-auth-module.md`
9. Handoff: sugerir `specify feature auth-security-fix` com achados críticos

### Exemplo 3: Auditoria de performance

Usuário diz: "A tradução de livros está muito lenta, demora mais de 10 minutos"
Ações:
1. Intake: classificar como Performance, coletar métricas se disponíveis
2. Explore: mapear o pipeline de tradução end-to-end
3. Explore: identificar operações síncronas bloqueantes e chamadas a LLMs
4. Explore: verificar estratégias de batching, paralelismo e caching
5. Explore: buscar gargalos em I/O (leitura/escrita de arquivos, DB)
6. Diagnóstico: mapear hot path com tempos estimados por etapa
7. Correlação: verificar specs de tradução em `.specs/`
8. Relatório: `reports/audit-performance-translation-pipeline.md`
9. Handoff: sugerir `specify feature translation-optimization` com gargalos identificados
