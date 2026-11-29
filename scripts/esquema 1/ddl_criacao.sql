-- ============================================================================
-- DATA WAREHOUSE EDUCACIONAL - ESQUEMA ESTRELA (FATO ÚNICA) - DuckDB
-- ============================================================================
-- Compatível com DuckDB (>= 1.1). Execução: duckdb dw.duckdb < ddl_criacao.sql
-- Características da Modelagem:
--   1. Esquema Estrela puro com uma única tabela fato (fato_disciplina).
--   2. Hierarquia institucional completa em dim_curso: Campus -> Centro -> Curso.
--   3. Marcos temporais do vínculo discente em dim_aluno (semestre_ingresso, semestre_saida,
--      semestre_evasao, ano_evasao) e perfil socioeconômico/demográfico do aluno.
--   4. Ponte de professores vinculada à turma (dim_turma_disciplina <-> bridge_turma_professor <-> dim_professor).
--   5. Coorte de ingresso (dim_turma_aluno) referenciada por dim_aluno, com prazos de conclusão.
--   6. dim_aluno referencia o curso do aluno (dim_curso) e a coorte (dim_turma_aluno).
--   7. Matriz curricular: ponte curso <-> disciplina (bridge_curso_disciplina) com o tipo
--      da disciplina no curso ('Obrigatória' ou 'Eletiva').
-- Ordem de criação respeita as FKs: dim_curso e dim_turma_aluno antes de dim_aluno.
-- ============================================================================

-- Ordem de remoção: tabelas que referenciam vêm antes das referenciadas.
DROP TABLE IF EXISTS fato_disciplina;
DROP TABLE IF EXISTS bridge_turma_professor;
DROP TABLE IF EXISTS bridge_curso_disciplina;
DROP TABLE IF EXISTS dim_aluno;
DROP TABLE IF EXISTS dim_turma_aluno;
DROP TABLE IF EXISTS dim_professor;
DROP TABLE IF EXISTS dim_data;
DROP TABLE IF EXISTS dim_turma_disciplina;
DROP TABLE IF EXISTS dim_disciplina;
DROP TABLE IF EXISTS dim_curso;

DROP SEQUENCE IF EXISTS seq_fato_disciplina_id;
DROP SEQUENCE IF EXISTS seq_professor_id;
DROP SEQUENCE IF EXISTS seq_data_id;
DROP SEQUENCE IF EXISTS seq_turma_disciplina_id;
DROP SEQUENCE IF EXISTS seq_disciplina_id;
DROP SEQUENCE IF EXISTS seq_aluno_id;
DROP SEQUENCE IF EXISTS seq_turma_aluno_id;
DROP SEQUENCE IF EXISTS seq_curso_id;

-- ----------------------------------------------------------------------------
-- Dimensão Curso (Hierarquia: Campus -> Centro -> Departamento -> Curso)
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_curso_id START 1;
CREATE TABLE dim_curso (
    sk_dim_curso       INTEGER PRIMARY KEY DEFAULT nextval('seq_curso_id'),
    codigo             VARCHAR(20) NOT NULL UNIQUE,
    nome               VARCHAR(100) NOT NULL,
    campus             VARCHAR(60) NOT NULL,
    centro             VARCHAR(60) NOT NULL,
    departamento       VARCHAR(80) NOT NULL,
    grau_academico     VARCHAR(30),
    modalidade_ensino  VARCHAR(30),
    modalidade_ingresso VARCHAR(20),  -- 'Semestral', 'Anual'
    turno              VARCHAR(20),   -- 'Integral', 'Noturno'
    duracao            INTEGER,       -- semestres previstos na matriz (ex.: 8 a 10)
    ch_total           INTEGER,       -- carga horária total do curso (horas)
    semestre_min       INTEGER,       -- prazo mínimo de conclusão (semestres)
    semestre_max       INTEGER,       -- prazo máximo de conclusão (semestres)
    curriculo          VARCHAR(10)    -- ano da matriz curricular (ex.: '2019')
);

-- ----------------------------------------------------------------------------
-- Dimensão Turma Aluno (Coorte de Ingresso)
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_turma_aluno_id START 1;
CREATE TABLE dim_turma_aluno (
    sk_dim_turma_aluno    INTEGER PRIMARY KEY DEFAULT nextval('seq_turma_aluno_id'),
    ano_ingresso          INTEGER NOT NULL,
    semestre_ingresso     INTEGER NOT NULL,              -- 1 ou 2
    ano_semestre_ingresso VARCHAR(10) NOT NULL UNIQUE,   -- ex.: '2023.1'
    tempo_min             INTEGER NOT NULL,              -- prazo mínimo para concluir (semestres)
    tempo_max             INTEGER NOT NULL               -- prazo máximo para concluir (semestres)
);

-- ----------------------------------------------------------------------------
-- Dimensão Aluno
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_aluno_id START 1;
CREATE TABLE dim_aluno (
    sk_dim_aluno       INTEGER PRIMARY KEY DEFAULT nextval('seq_aluno_id'),
    matricula          VARCHAR(20) NOT NULL UNIQUE,
    nome               VARCHAR(150) NOT NULL,
    cpf                VARCHAR(14) NOT NULL UNIQUE,
    genero             VARCHAR(20),
    raca_etnia         VARCHAR(30),
    escola_em          VARCHAR(30),
    forma_ingresso     VARCHAR(40),
    tipo_cota          VARCHAR(50),
    semestre_ingresso  VARCHAR(10) NOT NULL,
    semestre_saida     VARCHAR(10),
    status             VARCHAR(30) NOT NULL, -- 'Ativo', 'Concluído', 'Evadido', 'Desligado', 'Cancelado'
    sk_dim_curso       INTEGER NOT NULL REFERENCES dim_curso(sk_dim_curso),
    sk_dim_turma_aluno INTEGER NOT NULL REFERENCES dim_turma_aluno(sk_dim_turma_aluno),
    data_nascimento    DATE NOT NULL,
    faixa_etaria       VARCHAR(20),          -- idade no ingresso: 'Até 20', '21 a 24', '25 a 29', '30 ou mais'
    estado_civil       VARCHAR(20),          -- 'Solteiro(a)', 'Casado(a)', 'União estável', 'Divorciado(a)'
    nacionalidade      VARCHAR(20),          -- 'Brasileira', 'Estrangeira'
    naturalidade       VARCHAR(60),          -- 'Cidade/UF' (ex.: 'Recife/PE')
    bairro_residencia  VARCHAR(60),
    nome_mae           VARCHAR(150) NOT NULL,
    nome_pai           VARCHAR(150) NOT NULL, -- 'Não declarado' quando ausente
    faixa_economica    VARCHAR(20),          -- 'Até 1 SM', '1 a 3 SM', '3 a 5 SM', 'Acima de 5 SM'
    deficiencia        VARCHAR(20),          -- 'Nenhuma', 'Física', 'Visual', 'Auditiva', 'Intelectual'
    ano_conclusao_em   INTEGER,              -- ano de conclusão do ensino médio (anterior ao ingresso)
    nivel_ensino       VARCHAR(20),          -- 'Graduação'
    meio_ingresso      VARCHAR(30),          -- 'Ampla concorrência', 'Reserva de vagas'
    semestre_evasao    VARCHAR(10),          -- preenchido apenas quando status = 'Evadido'
    ano_evasao         INTEGER,              -- preenchido apenas quando status = 'Evadido'
    qtd_trancamentos   INTEGER NOT NULL DEFAULT 0, -- matrículas com situação 'Trancado'
    ch_integralizada   INTEGER NOT NULL DEFAULT 0  -- carga horária das disciplinas aprovadas
);

-- ----------------------------------------------------------------------------
-- Dimensão Disciplina
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_disciplina_id START 1;
CREATE TABLE dim_disciplina (
    sk_dim_disciplina INTEGER PRIMARY KEY DEFAULT nextval('seq_disciplina_id'),
    codigo            VARCHAR(20) NOT NULL UNIQUE,
    nome              VARCHAR(120) NOT NULL,
    creditos          INTEGER NOT NULL,
    carga_horaria     INTEGER NOT NULL
);

-- ----------------------------------------------------------------------------
-- Dimensão Turma Disciplina
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_turma_disciplina_id START 1;
CREATE TABLE dim_turma_disciplina (
    sk_dim_turma_disciplina INTEGER PRIMARY KEY DEFAULT nextval('seq_turma_disciplina_id'),
    periodo_disciplina      VARCHAR(10) NOT NULL,
    horario                 VARCHAR(30),
    turno                   VARCHAR(20) NOT NULL
);

-- ----------------------------------------------------------------------------
-- Dimensão Data
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_data_id START 1;
CREATE TABLE dim_data (
    sk_dim_data   INTEGER PRIMARY KEY DEFAULT nextval('seq_data_id'),
    data_registro DATE NOT NULL UNIQUE,
    semestre      VARCHAR(10) NOT NULL
);

-- ----------------------------------------------------------------------------
-- Dimensão Professor
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_professor_id START 1;
CREATE TABLE dim_professor (
    sk_professor     INTEGER PRIMARY KEY DEFAULT nextval('seq_professor_id'),
    nome             VARCHAR(150) NOT NULL,
    cpf              VARCHAR(14) NOT NULL UNIQUE,
    data_contratacao DATE NOT NULL,
    salario          DECIMAL(10,2),
    titulo           VARCHAR(40)
);

-- ----------------------------------------------------------------------------
-- Tabela Ponte: Turma (TSK) <-> Professor (ProfSK)
-- ----------------------------------------------------------------------------
CREATE TABLE bridge_turma_professor (
    sk_dim_turma_disciplina INTEGER NOT NULL REFERENCES dim_turma_disciplina(sk_dim_turma_disciplina),
    sk_professor            INTEGER NOT NULL REFERENCES dim_professor(sk_professor),
    PRIMARY KEY (sk_dim_turma_disciplina, sk_professor)
);

-- ----------------------------------------------------------------------------
-- Tabela Ponte: Curso <-> Disciplina (Matriz Curricular)
-- ----------------------------------------------------------------------------
CREATE TABLE bridge_curso_disciplina (
    sk_dim_curso      INTEGER NOT NULL REFERENCES dim_curso(sk_dim_curso),
    sk_dim_disciplina INTEGER NOT NULL REFERENCES dim_disciplina(sk_dim_disciplina),
    tipo              VARCHAR(20) NOT NULL, -- 'Obrigatória' ou 'Eletiva'
    PRIMARY KEY (sk_dim_curso, sk_dim_disciplina)
);

-- ----------------------------------------------------------------------------
-- Tabela Fato Única: fato_disciplina
-- Grão: Matrícula de um aluno em uma turma de disciplina em um semestre
-- ----------------------------------------------------------------------------
CREATE SEQUENCE seq_fato_disciplina_id START 1;
CREATE TABLE fato_disciplina (
    sk_fato                 INTEGER PRIMARY KEY DEFAULT nextval('seq_fato_disciplina_id'),
    sk_dim_aluno            INTEGER NOT NULL REFERENCES dim_aluno(sk_dim_aluno),
    sk_dim_disciplina       INTEGER NOT NULL REFERENCES dim_disciplina(sk_dim_disciplina),
    sk_dim_curso            INTEGER NOT NULL REFERENCES dim_curso(sk_dim_curso),
    sk_dim_turma_disciplina INTEGER NOT NULL REFERENCES dim_turma_disciplina(sk_dim_turma_disciplina),
    sk_dim_data             INTEGER NOT NULL REFERENCES dim_data(sk_dim_data),
    nota_final              DECIMAL(4,2) NOT NULL,
    falta                   INTEGER NOT NULL,
    situacao_disciplina     VARCHAR(50) NOT NULL
);

-- ----------------------------------------------------------------------------
-- Índices Analíticos para Otimização das Consultas OLAP
-- ----------------------------------------------------------------------------
CREATE INDEX idx_fato_aluno      ON fato_disciplina(sk_dim_aluno);
CREATE INDEX idx_fato_curso      ON fato_disciplina(sk_dim_curso);
CREATE INDEX idx_fato_disciplina ON fato_disciplina(sk_dim_disciplina);
CREATE INDEX idx_fato_turma      ON fato_disciplina(sk_dim_turma_disciplina);
CREATE INDEX idx_fato_data       ON fato_disciplina(sk_dim_data);
CREATE INDEX idx_curso_hier      ON dim_curso(campus, centro, nome);
