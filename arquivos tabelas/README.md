# Arquivos das tabelas (CSV)

Exportação em CSV de todas as tabelas dos dois esquemas do Data Warehouse, uma por arquivo, com cabeçalho e separador vírgula.

```
arquivos tabelas/
├── esquema 1/   Tabelas do esquema 1 (fato_disciplina, grão matrícula do aluno)
└── esquema 2/   Tabelas do esquema 2 (fato_rendimento_disciplina, agregada sem aluno)
```

| Pasta | Arquivos |
|---|---|
| `esquema 1/` | `fato_disciplina`, `dim_aluno`, `dim_turma_aluno`, `dim_curso`, `dim_disciplina`, `dim_turma_disciplina`, `dim_data`, `dim_professor`, `bridge_turma_professor`, `bridge_curso_disciplina` |
| `esquema 2/` | `fato_rendimento_disciplina`, `dim_curso`, `dim_disciplina`, `dim_turma_disciplina`, `dim_data`, `dim_professor`, `bridge_grupo_professor`, `bridge_curso_disciplina` |

## Origem

Os CSVs não são editados à mão: saem dos scripts em `scripts/`. Para regerar, rode o DDL e o DML de cada esquema no DuckDB e exporte cada tabela com `COPY`:

```sql
-- dentro de "scripts/esquema 1" (ou "scripts/esquema 2", com os arquivos *_esquema2.sql)
.read ddl_criacao.sql
.read dml_povoamento.sql
COPY (SELECT * FROM fato_disciplina ORDER BY 1)
  TO '../../arquivos tabelas/esquema 1/fato_disciplina.csv' (HEADER, DELIMITER ',');
-- repetir o COPY para cada tabela do esquema
```

Se o DDL ou o DML de um esquema mudar, gere de novo os CSVs da pasta correspondente.
