# Scripts do Data Warehouse

Scripts SQL (DuckDB) e o gerador de dados sintéticos, separados por esquema.

```
scripts/
├── esquema 1/               Esquema estrela com fato única (fato_disciplina)
│   ├── ddl_criacao.sql      Criação das tabelas, sequências e índices
│   ├── dml_povoamento.sql   Carga de dados sintéticos (gerada pelo script abaixo)
│   ├── gerar_povoamento.py  Gerador do dml_povoamento.sql (random.seed(42))
│   └── consultas.sql        12 consultas analíticas (OLAP)
└── esquema 2/                         Esquema estrela com fato agregada (fato_rendimento_disciplina)
    ├── ddl_criacao_esquema2.sql       Criação das tabelas, sequências e índices
    ├── dml_povoamento_esquema2.sql    Carga de dados sintéticos (gerada pelo script abaixo)
    ├── gerar_povoamento_esquema2.py   Gerador do dml_povoamento_esquema2.sql (random.seed(42))
    └── consultas_esquema2.sql         10 consultas analíticas (OLAP) sem dependência de aluno
```

## Esquema 1

Tabela fato: `fato_disciplina`. Grão: matrícula de um aluno em uma turma de disciplina em um semestre.

| Tabela | Conteúdo |
|---|---|
| `fato_disciplina` | Nota final, faltas e situação (Aprovado, Reprovado por nota, Reprovado por falta, Trancado) |
| `dim_aluno` | Perfil do aluno, vínculo (ingresso, saída, status, evasão) e indicadores (trancamentos, CH integralizada) |
| `dim_turma_aluno` | Coorte de ingresso (ano/semestre) e prazos de conclusão |
| `dim_curso` | Hierarquia Campus → Centro → Departamento → Curso e dados da oferta (turno, duração, CH total, prazos, currículo) |
| `dim_disciplina` | Código, nome, créditos e carga horária |
| `dim_turma_disciplina` | Turma ofertada: período, horário e turno |
| `dim_data` | Data de registro e semestre |
| `dim_professor` | Professor, titulação, data de contratação e salário |
| `bridge_turma_professor` | Ponte turma ↔ professor (turmas com mais de um professor) |
| `bridge_curso_disciplina` | Matriz curricular: disciplina 'Obrigatória' ou 'Eletiva' em cada curso |

Volume da carga sintética: 14 cursos, 15 disciplinas, 48 professores, 144 turmas, 11 coortes, 620 alunos e 14.695 linhas na fato (semestres de 2021.1 a 2026.2).

### Como executar

Os arquivos são referenciados pelo nome, então rode os comandos de dentro da pasta do esquema, nesta ordem:

```sh
cd "scripts/esquema 1"
duckdb dw.duckdb < ddl_criacao.sql
duckdb dw.duckdb < dml_povoamento.sql
duckdb dw.duckdb < consultas.sql
```

O `ddl_criacao.sql` apaga e recria todas as tabelas, então pode ser executado de novo sobre um banco já povoado.

Sem o executável `duckdb`, dá para usar o pacote Python (`pip install duckdb`):

```python
import duckdb
con = duckdb.connect("dw.duckdb")
for arquivo in ("ddl_criacao.sql", "dml_povoamento.sql"):
    con.execute(open(arquivo, encoding="utf-8").read())
```

### Filtros das consultas

O início do `consultas.sql` define três variáveis de sessão que filtram todas as consultas pela hierarquia institucional. `NULL` mostra a visão consolidada:

```sql
SET VARIABLE p_campus = 'Campus Recife';
SET VARIABLE p_centro = 'CIn';
SET VARIABLE p_curso  = 'Ciência da Computação';
```

### Regerar a carga de dados

```sh
cd "scripts/esquema 1"
python gerar_povoamento.py              # sobrescreve dml_povoamento.sql
python gerar_povoamento.py saida.sql    # grava em outro arquivo
```

A semente é fixa (`random.seed(42)`), então o arquivo gerado é sempre o mesmo. Os atributos de perfil do aluno são sorteados só depois da fato, de modo que alterá-los não muda notas, faltas nem situações. Campos derivados (`qtd_trancamentos`, `ch_integralizada`, `semestre_evasao`, `meio_ingresso`, a coorte do aluno e a ponte curso-disciplina) são calculados a partir dos próprios dados gerados.

## Esquema 2

Tabela fato: `fato_rendimento_disciplina`. Grão: turma × disciplina × curso × semestre, já agregado (sem aluno). Não há trancamentos: `qtd_matriculados = qtd_aprovacoes_nota + qtd_reprovacoes_nota + qtd_reprovacoes_faltas`.

| Tabela | Conteúdo |
|---|---|
| `fato_rendimento_disciplina` | Contagens da oferta (matriculados, aprovações, reprovações por nota e por falta), menor/maior/mediana/média das notas, média de faltas e quantidade de alunos por faixa de nota (`qtd_nota_*`) |
| `dim_curso` | Hierarquia Campus → Centro → Departamento → Curso e dados da oferta (turno, duração, CH total, prazos, currículo) |
| `dim_disciplina` | Código, nome, créditos e carga horária |
| `dim_turma_disciplina` | Turma ofertada: período, horário e turno |
| `dim_data` | Data de registro e semestre |
| `dim_professor` | Professor, titulação, data de contratação e salário |
| `bridge_grupo_professor` | Ponte grupo ↔ professor; a fato guarda `sk_grupo_professor` (sem FK direta) e a ponte resolve os professores de cada grupo |
| `bridge_curso_disciplina` | Matriz curricular: disciplina 'Obrigatória' ou 'Eletiva' em cada curso |

Volume da carga sintética: 14 cursos, 15 disciplinas, 48 professores, 144 turmas (143 com oferta registrada), 60 grupos de professores (68 linhas na ponte), 41 pares curso-disciplina e 631 linhas na fato, somando 20.374 matrículas agregadas (semestres de 2021.1 a 2026.2).

### Como executar

Rode de dentro da pasta do esquema, nesta ordem:

```sh
cd "scripts/esquema 2"
duckdb dw2.duckdb < ddl_criacao_esquema2.sql
duckdb dw2.duckdb < dml_povoamento_esquema2.sql
duckdb dw2.duckdb < consultas_esquema2.sql
```

O `ddl_criacao_esquema2.sql` também apaga e recria todas as tabelas. Com o pacote Python:

```python
import duckdb
con = duckdb.connect("dw2.duckdb")
for arquivo in ("ddl_criacao_esquema2.sql", "dml_povoamento_esquema2.sql"):
    con.execute(open(arquivo, encoding="utf-8").read())
```

### Consultas

O `consultas_esquema2.sql` usa os mesmos filtros `p_campus`, `p_centro` e `p_curso` do esquema 1, e mais `p_disciplina` (nome da disciplina), usado só na consulta de evolução temporal de uma disciplina. Taxas são calculadas como soma das contagens sobre a soma de `qtd_matriculados`, médias são ponderadas por `qtd_matriculados` e menor/maior nota usam `MIN`/`MAX`. A `mediana_notas` não é agregável, então só vale no nível do grão. Perguntas que dependem do aluno (escola de origem, cota, gênero, raça, evasão, coorte) ficam no esquema 1.

### Regerar a carga de dados

```sh
cd "scripts/esquema 2"
python gerar_povoamento_esquema2.py              # sobrescreve dml_povoamento_esquema2.sql
python gerar_povoamento_esquema2.py saida.sql    # grava em outro arquivo
```
