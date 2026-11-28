-- Defina os filtros (NULL = visão consolidada) e execute o restante:
SET VARIABLE p_campus = NULL;   -- ex.: 'Campus Recife'
SET VARIABLE p_centro = NULL;   -- ex.: 'CIn'
SET VARIABLE p_curso  = NULL;   -- ex.: 'Ciência da Computação'

-- ============================================================================
-- CONSULTAS ANALÍTICAS (OLAP) - DATA WAREHOUSE EDUCACIONAL
-- Modelo: Esquema Estrela (Fato Única: fato_disciplina)
-- ============================================================================
-- Filtros Hierárquicos (Campus -> Centro -> Curso) via variáveis de sessão do DuckDB:
--   Execute os SET VARIABLE abaixo (NULL = visão consolidada) antes das consultas.
--   Ex.: SET VARIABLE p_campus = 'Campus Recife';
-- ============================================================================


-- ----------------------------------------------------------------------------
-- CONSULTA 1 [Gráfico G1 - Série Histórica de Evasão e Diplomação]
-- Origem: fato_disciplina, dim_data, dim_aluno, dim_curso
-- Regra: Considera todos os alunos matriculados no semestre (inclusive trancamentos)
--        e calcula o percentual de saídas por evasão e por conclusão no período.
-- ----------------------------------------------------------------------------
WITH base_semestral AS (
    SELECT
        dt.semestre,
        a.sk_dim_aluno,
        a.status,
        a.semestre_ingresso,
        a.semestre_saida
    FROM fato_disciplina f
    JOIN dim_data dt  ON dt.sk_dim_data = f.sk_dim_data
    JOIN dim_aluno a  ON a.sk_dim_aluno = f.sk_dim_aluno
    JOIN dim_curso c  ON c.sk_dim_curso = f.sk_dim_curso
    WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
      AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
      AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
    GROUP BY dt.semestre, a.sk_dim_aluno, a.status, a.semestre_ingresso, a.semestre_saida
)
SELECT
    semestre,
    COUNT(DISTINCT sk_dim_aluno)                                                AS total_matriculados,
    COUNT(DISTINCT sk_dim_aluno) FILTER (WHERE semestre_ingresso = semestre)    AS ingressantes,
    COUNT(DISTINCT sk_dim_aluno) FILTER (
        WHERE semestre_saida = semestre
          AND status IN ('Evadido', 'Desligado', 'Cancelado')
    )                                                                           AS evadidos,
    COUNT(DISTINCT sk_dim_aluno) FILTER (
        WHERE semestre_saida = semestre
          AND status = 'Concluído'
    )                                                                           AS concluidos,
    ROUND(
        100.0 * COUNT(DISTINCT sk_dim_aluno) FILTER (
            WHERE semestre_saida = semestre
              AND status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT sk_dim_aluno), 0),
        2
    )                                                                           AS taxa_evasao_pct,
    ROUND(
        100.0 * COUNT(DISTINCT sk_dim_aluno) FILTER (
            WHERE semestre_saida = semestre
              AND status = 'Concluído'
        ) / NULLIF(COUNT(DISTINCT sk_dim_aluno), 0),
        2
    )                                                                           AS taxa_diplomacao_pct
FROM base_semestral
GROUP BY semestre
ORDER BY semestre;


-- ----------------------------------------------------------------------------
-- CONSULTA 2 [Gráfico G2 - Ranking Institucional por Campus, Centro e Curso]
-- Origem: fato_disciplina, dim_curso, dim_aluno
-- Regra: Taxa de evasão calculada sobre o total de discentes distintos do curso
--        (sem excluir trancamentos); taxa de reprovação calculada sobre matrículas
--        avaliadas (excluindo 'Trancado').
-- ----------------------------------------------------------------------------
SELECT
    c.campus,
    c.centro,
    c.codigo                                                                    AS codigo_curso,
    c.nome                                                                      AS curso,
    COUNT(DISTINCT a.sk_dim_aluno)                                              AS total_alunos,
    COUNT(DISTINCT a.sk_dim_aluno) FILTER (WHERE a.status = 'Ativo')            AS alunos_ativos,
    COUNT(DISTINCT a.sk_dim_aluno) FILTER (WHERE a.status = 'Concluído')        AS alunos_concluidos,
    COUNT(DISTINCT a.sk_dim_aluno) FILTER (
        WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
    )                                                                           AS alunos_evadidos,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT a.sk_dim_aluno) FILTER (
            WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT a.sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_evasao_pct,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_aluno a ON a.sk_dim_aluno = f.sk_dim_aluno
JOIN dim_curso c ON c.sk_dim_curso = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY c.campus, c.centro, c.codigo, c.nome
ORDER BY taxa_evasao_pct DESC, alunos_evadidos DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 3 [Gráfico G3a - Desempenho e Evasão por Escola de Origem (EM)]
-- Origem: fato_disciplina, dim_aluno, dim_disciplina, dim_curso
-- Regra: Coeficiente de Rendimento (CR) ponderado pelos créditos (sem trancados);
--        taxa de evasão calculada sobre o total de alunos distintos de cada grupo.
-- ----------------------------------------------------------------------------
SELECT
    a.escola_em,
    COUNT(DISTINCT a.sk_dim_aluno)                                              AS total_alunos,
    COUNT(DISTINCT a.sk_dim_aluno) FILTER (
        WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
    )                                                                           AS alunos_evadidos,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT a.sk_dim_aluno) FILTER (
            WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT a.sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_evasao_pct,
    ROUND(CAST(
        SUM(f.nota_final * d.creditos) FILTER (WHERE f.situacao_disciplina <> 'Trancado')
        / NULLIF(SUM(d.creditos) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0)
        AS NUMERIC
    ), 2)                                                                       AS cr_ponderado,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_aluno a      ON a.sk_dim_aluno      = f.sk_dim_aluno
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY a.escola_em
ORDER BY taxa_evasao_pct DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 4 [Gráfico G3b - Desempenho e Evasão por Forma de Ingresso e Cota]
-- Origem: fato_disciplina, dim_aluno, dim_disciplina, dim_curso
-- Regra: Agrupa por forma_ingresso e tipo_cota para avaliar permanência e CR.
-- ----------------------------------------------------------------------------
SELECT
    a.forma_ingresso,
    a.tipo_cota,
    COUNT(DISTINCT a.sk_dim_aluno)                                              AS total_alunos,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT a.sk_dim_aluno) FILTER (
            WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT a.sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_evasao_pct,
    ROUND(CAST(
        SUM(f.nota_final * d.creditos) FILTER (WHERE f.situacao_disciplina <> 'Trancado')
        / NULLIF(SUM(d.creditos) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0)
        AS NUMERIC
    ), 2)                                                                       AS cr_ponderado,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_aluno a      ON a.sk_dim_aluno      = f.sk_dim_aluno
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY a.forma_ingresso, a.tipo_cota
ORDER BY total_alunos DESC, taxa_evasao_pct DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 5 [Perfil Demográfico - Gênero e Raça/Etnia]
-- Origem: fato_disciplina, dim_aluno, dim_curso
-- Regra: Avalia distribuição discente, taxa de evasão e média de notas por recorte.
-- ----------------------------------------------------------------------------
SELECT
    a.genero,
    a.raca_etnia,
    COUNT(DISTINCT a.sk_dim_aluno)                                              AS total_alunos,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT a.sk_dim_aluno) FILTER (
            WHERE a.status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT a.sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_evasao_pct,
    ROUND(CAST(
        AVG(f.nota_final) FILTER (WHERE f.situacao_disciplina <> 'Trancado') AS NUMERIC
    ), 2)                                                                       AS media_notas
FROM fato_disciplina f
JOIN dim_aluno a ON a.sk_dim_aluno = f.sk_dim_aluno
JOIN dim_curso c ON c.sk_dim_curso = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY a.genero, a.raca_etnia
HAVING COUNT(DISTINCT a.sk_dim_aluno) >= 5
ORDER BY total_alunos DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 6 [Gráfico G4 - Curva de Risco por Período Relativo do Curso]
-- Origem: fato_disciplina, dim_turma_disciplina, dim_aluno, dim_curso
-- Regra: Ordena cronologicamente os semestres cursados por cada aluno (1º, 2º, 3º...)
--        via DENSE_RANK() e identifica em qual período relativo ocorreu a saída
--        dos evadidos versus a taxa de reprovação naquele período.
-- ----------------------------------------------------------------------------
WITH semestres_aluno AS (
    SELECT
        f.sk_dim_aluno,
        a.status,
        td.periodo_disciplina,
        DENSE_RANK() OVER (
            PARTITION BY f.sk_dim_aluno
            ORDER BY td.periodo_disciplina
        ) AS periodo_relativo,
        MAX(td.periodo_disciplina) OVER (
            PARTITION BY f.sk_dim_aluno
        ) AS ultimo_semestre_ativo
    FROM fato_disciplina f
    JOIN dim_turma_disciplina td ON td.sk_dim_turma_disciplina = f.sk_dim_turma_disciplina
    JOIN dim_aluno a             ON a.sk_dim_aluno             = f.sk_dim_aluno
    JOIN dim_curso c             ON c.sk_dim_curso             = f.sk_dim_curso
    WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
      AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
      AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
    GROUP BY f.sk_dim_aluno, a.status, td.periodo_disciplina
),
metricas_disciplina_periodo AS (
    SELECT
        sa.periodo_relativo,
        COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado')             AS matriculas_avaliadas,
        COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')         AS reprovacoes
    FROM fato_disciplina f
    JOIN dim_turma_disciplina td ON td.sk_dim_turma_disciplina = f.sk_dim_turma_disciplina
    JOIN semestres_aluno sa      ON sa.sk_dim_aluno            = f.sk_dim_aluno
                                AND sa.periodo_disciplina      = td.periodo_disciplina
    GROUP BY sa.periodo_relativo
)
SELECT
    sa.periodo_relativo                                                         AS periodo_curso,
    COUNT(DISTINCT sa.sk_dim_aluno)                                             AS alunos_no_periodo,
    COUNT(DISTINCT sa.sk_dim_aluno) FILTER (
        WHERE sa.status IN ('Evadido', 'Desligado', 'Cancelado')
          AND sa.periodo_disciplina = sa.ultimo_semestre_ativo
    )                                                                           AS evadidos_neste_periodo,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT sa.sk_dim_aluno) FILTER (
            WHERE sa.status IN ('Evadido', 'Desligado', 'Cancelado')
              AND sa.periodo_disciplina = sa.ultimo_semestre_ativo
        ) / NULLIF(COUNT(DISTINCT sa.sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_evasao_periodo_pct,
    ROUND(CAST(
        100.0 * mdp.reprovacoes / NULLIF(mdp.matriculas_avaliadas, 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_periodo_pct
FROM semestres_aluno sa
JOIN metricas_disciplina_periodo mdp ON mdp.periodo_relativo = sa.periodo_relativo
WHERE sa.periodo_relativo <= 10
GROUP BY sa.periodo_relativo, mdp.reprovacoes, mdp.matriculas_avaliadas
ORDER BY sa.periodo_relativo;


-- ----------------------------------------------------------------------------
-- CONSULTA 7 [Gráfico G5a - Top 10 Disciplinas Gargalo (Ranking Geral)]
-- Origem: fato_disciplina, dim_disciplina, dim_curso
-- Regra: Ranqueia as disciplinas com maior taxa de reprovação entre matrículas
--        avaliadas (excluindo trancamentos).
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado')                 AS matriculas_avaliadas,
    COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')             AS total_reprovacoes,
    ROUND(CAST(
        AVG(f.nota_final) FILTER (WHERE f.situacao_disciplina <> 'Trancado') AS NUMERIC
    ), 2)                                                                       AS nota_media,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
HAVING COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado') >= 15
ORDER BY taxa_reprovacao_pct DESC, total_reprovacoes DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 8 [Gráfico G5b - Diagnóstico de Gargalos: Reprovação por Nota vs. Falta]
-- Origem: fato_disciplina, dim_disciplina, dim_curso
-- Regra: Decompõe as reprovações das Top 10 disciplinas entre dificuldade
--        acadêmica (LIKE '%nota%') e absenteísmo/abandono (LIKE '%falta%').
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')             AS total_reprovacoes,
    COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE '%nota%')                 AS reprov_nota,
    COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE '%falta%')                AS reprov_falta,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE '%nota%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%'), 0) AS NUMERIC
    ), 2)                                                                       AS pct_reprov_nota,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE '%falta%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%'), 0) AS NUMERIC
    ), 2)                                                                       AS pct_reprov_falta
FROM fato_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
HAVING COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%') > 0
ORDER BY total_reprovacoes DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 9 [Gráfico G6a - Comparativo de Desempenho por Turno]
-- Origem: fato_disciplina, dim_turma_disciplina, dim_curso
-- Regra: Compara taxa de aprovação, reprovação e nota média entre Manhã, Tarde e Noite.
-- ----------------------------------------------------------------------------
SELECT
    td.turno,
    COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado')                 AS matriculas_avaliadas,
    ROUND(CAST(
        AVG(f.nota_final) FILTER (WHERE f.situacao_disciplina <> 'Trancado') AS NUMERIC
    ), 2)                                                                       AS nota_media,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina = 'Aprovado')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(*) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_turma_disciplina td ON td.sk_dim_turma_disciplina = f.sk_dim_turma_disciplina
JOIN dim_curso c             ON c.sk_dim_curso             = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY td.turno
ORDER BY taxa_aprovacao_pct DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 10 [Gráfico G6b - Indicadores por Professor e Titulação]
-- Origem: fato_disciplina -> dim_turma_disciplina <- bridge_turma_professor -> dim_professor
-- Regra: Navega pela ponte à esquerda (via dim_turma_disciplina) e utiliza
--        COUNT(DISTINCT f.sk_fato) para evitar dupla contagem em turmas com
--        mais de um professor.
-- ----------------------------------------------------------------------------
SELECT
    p.nome                                                                      AS professor,
    p.titulo                                                                    AS titulacao,
    COUNT(DISTINCT td.sk_dim_turma_disciplina)                                  AS turmas_ministradas,
    COUNT(DISTINCT f.sk_fato) FILTER (WHERE f.situacao_disciplina <> 'Trancado') AS matriculas_avaliadas,
    ROUND(CAST(
        AVG(f.nota_final) FILTER (WHERE f.situacao_disciplina <> 'Trancado') AS NUMERIC
    ), 2)                                                                       AS media_notas,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT f.sk_fato) FILTER (WHERE f.situacao_disciplina LIKE 'Reprovado%')
              / NULLIF(COUNT(DISTINCT f.sk_fato) FILTER (WHERE f.situacao_disciplina <> 'Trancado'), 0)
        AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_disciplina f
JOIN dim_curso c              ON c.sk_dim_curso             = f.sk_dim_curso
JOIN dim_turma_disciplina td  ON td.sk_dim_turma_disciplina = f.sk_dim_turma_disciplina
JOIN bridge_turma_professor b ON b.sk_dim_turma_disciplina  = td.sk_dim_turma_disciplina
JOIN dim_professor p          ON p.sk_professor             = b.sk_professor
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY p.sk_professor, p.nome, p.titulo
HAVING COUNT(DISTINCT f.sk_fato) FILTER (WHERE f.situacao_disciplina <> 'Trancado') >= 20
ORDER BY taxa_reprovacao_pct DESC, media_notas ASC;


-- ----------------------------------------------------------------------------
-- CONSULTA 11 [Impacto do Absenteísmo no Desempenho e Aprovação]
-- Origem: fato_disciplina, dim_disciplina, dim_curso
-- Regra: Calcula o percentual de faltas sobre a carga horária da disciplina e
--        agrupa em faixas de frequência.
-- ----------------------------------------------------------------------------
WITH faltas_pct AS (
    SELECT
        f.nota_final,
        f.situacao_disciplina,
        (100.0 * f.falta / NULLIF(d.carga_horaria, 0)) AS pct_faltas
    FROM fato_disciplina f
    JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
    JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
    WHERE f.situacao_disciplina <> 'Trancado'
      AND (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
      AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
      AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
)
SELECT
    CASE
        WHEN pct_faltas <= 10 THEN '1. Baixo Absenteísmo (0% - 10%)'
        WHEN pct_faltas <= 25 THEN '2. Absenteísmo Moderado (11% - 25%)'
        ELSE                       '3. Acima do Limite Legal (> 25%)'
    END                                                                         AS faixa_absenteismo,
    COUNT(*)                                                                    AS total_matriculas,
    ROUND(CAST(AVG(nota_final) AS NUMERIC), 2)                                  AS nota_media,
    ROUND(CAST(
        100.0 * COUNT(*) FILTER (WHERE situacao_disciplina = 'Aprovado') / NULLIF(COUNT(*), 0)
        AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct
FROM faltas_pct
GROUP BY 1
ORDER BY 1;


-- ----------------------------------------------------------------------------
-- CONSULTA 12 [Carga de Créditos Semestral vs. Desempenho e Evasão]
-- Origem: fato_disciplina, dim_disciplina, dim_data, dim_aluno, dim_curso
-- Regra: Soma os créditos matriculados por aluno/semestre e compara o rendimento
--        entre sobrecarga, carga regular e baixa carga de créditos.
-- ----------------------------------------------------------------------------
WITH carga_semestral AS (
    SELECT
        f.sk_dim_aluno,
        a.status,
        dt.semestre,
        SUM(d.creditos)                                                         AS creditos_semestre,
        AVG(f.nota_final) FILTER (WHERE f.situacao_disciplina <> 'Trancado')    AS media_semestre
    FROM fato_disciplina f
    JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
    JOIN dim_data dt      ON dt.sk_dim_data      = f.sk_dim_data
    JOIN dim_aluno a      ON a.sk_dim_aluno      = f.sk_dim_aluno
    JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
    WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
      AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
      AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
    GROUP BY f.sk_dim_aluno, a.status, dt.semestre
)
SELECT
    CASE
        WHEN creditos_semestre <= 12 THEN '1. Carga Reduzida (até 12 créditos)'
        WHEN creditos_semestre <= 16 THEN '2. Carga Regular (13 a 16 créditos)'
        ELSE                              '3. Carga Elevada (> 16 créditos)'
    END                                                                         AS faixa_creditos,
    COUNT(*)                                                                    AS aluno_semestres,
    ROUND(CAST(AVG(media_semestre) AS NUMERIC), 2)                              AS media_notas,
    ROUND(CAST(
        100.0 * COUNT(DISTINCT sk_dim_aluno) FILTER (
            WHERE status IN ('Evadido', 'Desligado', 'Cancelado')
        ) / NULLIF(COUNT(DISTINCT sk_dim_aluno), 0) AS NUMERIC
    ), 2)                                                                       AS pct_alunos_evadidos_no_grupo
FROM carga_semestral
GROUP BY 1
ORDER BY 1;
