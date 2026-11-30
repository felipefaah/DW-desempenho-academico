-- Defina os filtros (NULL = visão consolidada) e execute o restante:
SET VARIABLE p_campus = NULL;   -- ex.: 'Campus Recife'
SET VARIABLE p_centro = NULL;   -- ex.: 'CIn'
SET VARIABLE p_curso  = NULL;   -- ex.: 'Ciência da Computação'
SET VARIABLE p_disciplina = NULL;   -- usado só na consulta 10; ex.: 'Cálculo Diferencial e Integral 1'

-- ============================================================================
-- CONSULTAS ANALÍTICAS (OLAP) - DATA WAREHOUSE EDUCACIONAL (ESQUEMA 2)
-- Modelo: Esquema Estrela com fato agregada (fato_rendimento_disciplina)
-- Grão: turma × disciplina × curso × semestre (sem aluno)
-- ============================================================================
-- Filtros Hierárquicos (Campus -> Centro -> Curso) via variáveis de sessão do DuckDB:
--   Execute os SET VARIABLE acima (NULL = visão consolidada) antes das consultas.
--   Ex.: SET VARIABLE p_campus = 'Campus Recife';
--
-- Regras gerais de cálculo:
--   * Taxas = soma das contagens / soma de qtd_matriculados.
--     O esquema 2 não registra trancamentos:
--     qtd_matriculados = qtd_aprovacoes_nota + qtd_reprovacoes_nota + qtd_reprovacoes_faltas.
--   * Médias agregadas (media_notas, media_faltas) = média ponderada por
--     qtd_matriculados; nunca média simples das médias de cada linha.
--   * menor_nota / maior_nota agregam com MIN / MAX.
--   * mediana_notas não é agregável: só pode ser exibida no nível do grão,
--     por isso não aparece nas consultas agregadas abaixo.
--
-- Fora do escopo do esquema 2: perguntas que dependem do aluno (escola de
-- origem, cota/forma de ingresso, gênero, raça/etnia, evasão/diplomação,
-- coorte de ingresso e período relativo do aluno no curso). Essas perguntas
-- são respondidas pelo esquema 1 (scripts/esquema 1/consultas.sql).
-- ============================================================================


-- ----------------------------------------------------------------------------
-- CONSULTA 1 [Evolução Semestral das Taxas de Aprovação e Reprovação]
-- Origem: fato_rendimento_disciplina, dim_data, dim_curso
-- Regra: Soma aprovações e reprovações de todas as ofertas do semestre e divide
--        pela soma de qtd_matriculados; nota média ponderada por qtd_matriculados.
-- ----------------------------------------------------------------------------
SELECT
    dt.semestre,
    COUNT(*)                                                                    AS ofertas,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    SUM(f.qtd_aprovacoes_nota)                                                  AS aprovacoes,
    SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)                      AS reprovacoes,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)
              / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media
FROM fato_rendimento_disciplina f
JOIN dim_data dt ON dt.sk_dim_data  = f.sk_dim_data
JOIN dim_curso c ON c.sk_dim_curso  = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY dt.semestre
ORDER BY dt.semestre;


-- ----------------------------------------------------------------------------
-- CONSULTA 2 [Top 10 Disciplinas Gargalo (Volume Absoluto de Reprovações)]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_curso
-- Regra: Ranqueia pelo volume absoluto de reprovações (nota + falta), para que
--        disciplinas com poucos matriculados não dominem o ranking; a taxa é
--        exibida como apoio.
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)                      AS total_reprovacoes,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)
              / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
ORDER BY total_reprovacoes DESC, taxa_reprovacao_pct DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 3 [Composição da Reprovação: Nota vs. Falta, por Disciplina]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_curso
-- Regra: Separa as reprovações entre dificuldade acadêmica (qtd_reprovacoes_nota)
--        e absenteísmo/abandono (qtd_reprovacoes_faltas); percentuais calculados
--        sobre o total de reprovações da disciplina.
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)                      AS total_reprovacoes,
    SUM(f.qtd_reprovacoes_nota)                                                 AS reprov_nota,
    SUM(f.qtd_reprovacoes_faltas)                                               AS reprov_falta,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_nota)
              / NULLIF(SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas), 0) AS NUMERIC
    ), 2)                                                                       AS pct_reprov_nota,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_faltas)
              / NULLIF(SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas), 0) AS NUMERIC
    ), 2)                                                                       AS pct_reprov_falta
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
HAVING SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas) > 0
ORDER BY total_reprovacoes DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 4 [Desempenho por Turno da Oferta, Disciplina a Disciplina]
-- Origem: fato_rendimento_disciplina, dim_turma_disciplina, dim_disciplina, dim_curso
-- Regra: Compara, para cada disciplina, as taxas de aprovação/reprovação e a
--        nota média ponderada entre os turnos (Manhã, Tarde, Noite) da turma.
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    td.turno,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)
              / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_rendimento_disciplina f
JOIN dim_turma_disciplina td ON td.sk_dim_turma_disciplina = f.sk_dim_turma_disciplina
JOIN dim_disciplina d        ON d.sk_dim_disciplina        = f.sk_dim_disciplina
JOIN dim_curso c             ON c.sk_dim_curso             = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome, td.turno
ORDER BY d.codigo, taxa_aprovacao_pct DESC;


-- ----------------------------------------------------------------------------
-- CONSULTA 5 [Indicadores por Professor e Titulação]
-- Origem: fato_rendimento_disciplina -> bridge_grupo_professor -> dim_professor
-- Regra: A fato guarda sk_grupo_professor (sem FK direta), resolvido pela ponte.
--        Como a ponte tem chave (sk_grupo_professor, sk_professor), cada linha da
--        fato aparece uma única vez por professor; as somas por professor não
--        duplicam ofertas. Em grupos com mais de um professor, a mesma oferta
--        é atribuída a cada um deles.
-- ----------------------------------------------------------------------------
SELECT
    p.nome                                                                      AS professor,
    p.titulo                                                                    AS titulacao,
    COUNT(DISTINCT f.sk_dim_turma_disciplina)                                   AS turmas_ministradas,
    COUNT(DISTINCT f.sk_fato)                                                   AS ofertas,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS media_notas,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_nota + f.qtd_reprovacoes_faltas)
              / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprovacao_pct
FROM fato_rendimento_disciplina f
JOIN dim_curso c              ON c.sk_dim_curso       = f.sk_dim_curso
JOIN bridge_grupo_professor b ON b.sk_grupo_professor = f.sk_grupo_professor
JOIN dim_professor p          ON p.sk_professor       = b.sk_professor
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY p.sk_professor, p.nome, p.titulo
HAVING SUM(f.qtd_matriculados) >= 20
ORDER BY taxa_reprovacao_pct DESC, media_notas ASC;


-- ----------------------------------------------------------------------------
-- CONSULTA 6 [Top 10 Disciplinas com Maior Média de Faltas]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_curso
-- Regra: Média de faltas por aluno ponderada por qtd_matriculados; o volume
--        total de faltas é reconstituído como SUM(media_faltas * qtd_matriculados).
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    d.carga_horaria,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(SUM(f.media_faltas * f.qtd_matriculados) AS NUMERIC), 0)         AS total_faltas,
    ROUND(CAST(
        SUM(f.media_faltas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS media_faltas,
    ROUND(CAST(
        100.0 * SUM(f.qtd_reprovacoes_faltas) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_reprov_falta_pct
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome, d.carga_horaria
ORDER BY media_faltas DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 7 [Top 10 Disciplinas com as Menores Médias de Nota]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_curso
-- Regra: Nota média ponderada por qtd_matriculados; menor e maior nota da
--        disciplina obtidas com MIN(menor_nota) e MAX(maior_nota).
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media,
    MIN(f.menor_nota)                                                           AS menor_nota,
    MAX(f.maior_nota)                                                           AS maior_nota,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
ORDER BY nota_media ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 8 [Top 10 Disciplinas com as Maiores Médias de Nota]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_curso
-- Regra: Mesmo cálculo da consulta 7, ordenado pela maior nota média.
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media,
    MIN(f.menor_nota)                                                           AS menor_nota,
    MAX(f.maior_nota)                                                           AS maior_nota,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_curso c      ON c.sk_dim_curso      = f.sk_dim_curso
WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
  AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
  AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
GROUP BY d.codigo, d.nome
ORDER BY nota_media DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CONSULTA 9 [Distribuição das Faixas de Nota]
-- Origem: fato_rendimento_disciplina, dim_curso
-- Regra: Soma as contagens qtd_nota_* de todas as ofertas; o percentual de cada
--        faixa é calculado sobre a soma de qtd_matriculados.
-- ----------------------------------------------------------------------------
WITH totais AS (
    SELECT
        SUM(f.qtd_matriculados)  AS matriculados,
        SUM(f.qtd_nota_0_a_2_9)  AS faixa_0_a_2_9,
        SUM(f.qtd_nota_3_a_6_9)  AS faixa_3_a_6_9,
        SUM(f.qtd_nota_7_a_7_9)  AS faixa_7_a_7_9,
        SUM(f.qtd_nota_8_a_8_9)  AS faixa_8_a_8_9,
        SUM(f.qtd_nota_9_a_10)   AS faixa_9_a_10
    FROM fato_rendimento_disciplina f
    JOIN dim_curso c ON c.sk_dim_curso = f.sk_dim_curso
    WHERE (getvariable('p_campus') IS NULL OR c.campus = getvariable('p_campus'))
      AND (getvariable('p_centro') IS NULL OR c.centro = getvariable('p_centro'))
      AND (getvariable('p_curso')  IS NULL OR c.nome   = getvariable('p_curso'))
)
SELECT
    faixa_nota,
    qtd_alunos,
    ROUND(CAST(100.0 * qtd_alunos / NULLIF(matriculados, 0) AS NUMERIC), 2)     AS pct_alunos
FROM (
    SELECT '1. 0 a 2,9'  AS faixa_nota, faixa_0_a_2_9 AS qtd_alunos, matriculados FROM totais
    UNION ALL
    SELECT '2. 3 a 6,9',                faixa_3_a_6_9,               matriculados FROM totais
    UNION ALL
    SELECT '3. 7 a 7,9',                faixa_7_a_7_9,               matriculados FROM totais
    UNION ALL
    SELECT '4. 8 a 8,9',                faixa_8_a_8_9,               matriculados FROM totais
    UNION ALL
    SELECT '5. 9 a 10',                 faixa_9_a_10,                matriculados FROM totais
) faixas
ORDER BY faixa_nota;


-- ----------------------------------------------------------------------------
-- CONSULTA 10 [Evolução Temporal do Desempenho de uma Disciplina Específica]
-- Origem: fato_rendimento_disciplina, dim_disciplina, dim_data
-- Regra: Para cada disciplina e semestre, taxa de aprovação = soma de
--        qtd_aprovacoes_nota / soma de qtd_matriculados e nota média ponderada
--        por qtd_matriculados. Filtra a disciplina pelo nome via p_disciplina
--        (NULL = todas as disciplinas). Os filtros p_campus / p_centro / p_curso
--        não se aplicam a esta consulta.
-- ----------------------------------------------------------------------------
SELECT
    d.codigo,
    d.nome                                                                      AS disciplina,
    dt.semestre,
    COUNT(*)                                                                    AS ofertas,
    SUM(f.qtd_matriculados)                                                     AS matriculados,
    ROUND(CAST(
        100.0 * SUM(f.qtd_aprovacoes_nota) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS taxa_aprovacao_pct,
    ROUND(CAST(
        SUM(f.media_notas * f.qtd_matriculados) / NULLIF(SUM(f.qtd_matriculados), 0) AS NUMERIC
    ), 2)                                                                       AS nota_media
FROM fato_rendimento_disciplina f
JOIN dim_disciplina d ON d.sk_dim_disciplina = f.sk_dim_disciplina
JOIN dim_data dt      ON dt.sk_dim_data      = f.sk_dim_data
WHERE (getvariable('p_disciplina') IS NULL OR d.nome = getvariable('p_disciplina'))
GROUP BY d.codigo, d.nome, dt.semestre
ORDER BY d.codigo, dt.semestre;
