-- ============================================================================
-- DDL - DATA WAREHOUSE EDUCACIONAL (ESQUEMA 2)
-- Fato agregada (Fato Rendimento Disciplina), sem dimensão de aluno,
-- ============================================================================

DROP TABLE IF EXISTS fato_rendimento_disciplina;
DROP TABLE IF EXISTS bridge_grupo_professor;
DROP TABLE IF EXISTS bridge_curso_disciplina;
DROP TABLE IF EXISTS dim_turma_disciplina;
DROP TABLE IF EXISTS dim_professor;
DROP TABLE IF EXISTS dim_data;
DROP TABLE IF EXISTS dim_disciplina;
DROP TABLE IF EXISTS dim_curso;

DROP SEQUENCE IF EXISTS seq_fato_id;
DROP SEQUENCE IF EXISTS seq_grupo_professor_id;
DROP SEQUENCE IF EXISTS seq_professor_id;
DROP SEQUENCE IF EXISTS seq_turma_disciplina_id;
DROP SEQUENCE IF EXISTS seq_data_id;
DROP SEQUENCE IF EXISTS seq_disciplina_id;
DROP SEQUENCE IF EXISTS seq_curso_id;

CREATE SEQUENCE seq_curso_id START 1;
CREATE SEQUENCE seq_disciplina_id START 1;
CREATE SEQUENCE seq_data_id START 1;
CREATE SEQUENCE seq_turma_disciplina_id START 1;
CREATE SEQUENCE seq_professor_id START 1;
CREATE SEQUENCE seq_grupo_professor_id START 1;
CREATE SEQUENCE seq_fato_id START 1;

-- ----------------------------------------------------------------------------
-- Curso
-- ----------------------------------------------------------------------------
CREATE TABLE dim_curso (
    sk_dim_curso        INTEGER PRIMARY KEY DEFAULT nextval('seq_curso_id'),
    codigo              VARCHAR(20)  NOT NULL UNIQUE,
    nome                VARCHAR(100) NOT NULL,
    duracao             INTEGER      NOT NULL,  -- duração padrão em semestres
    modalidade_curso    VARCHAR(30),
    modalidade_ingresso VARCHAR(40),
    turno               VARCHAR(20)  NOT NULL,
    ch_total            INTEGER      NOT NULL,
    semestre_min        INTEGER      NOT NULL,  -- integralização mínima
    semestre_max        INTEGER      NOT NULL,  -- integralização máxima
    campus              VARCHAR(60)  NOT NULL,
    centro               VARCHAR(60)  NOT NULL,
    departamento        VARCHAR(80)  NOT NULL,
    curriculo           VARCHAR(30)
);

-- ----------------------------------------------------------------------------
-- Disciplina
-- ----------------------------------------------------------------------------
CREATE TABLE dim_disciplina (
    sk_dim_disciplina INTEGER PRIMARY KEY DEFAULT nextval('seq_disciplina_id'),
    codigo            VARCHAR(20)  NOT NULL UNIQUE,
    nome              VARCHAR(120) NOT NULL,
    creditos          INTEGER      NOT NULL,
    carga_horaria     INTEGER      NOT NULL
);

-- ----------------------------------------------------------------------------
-- Curso_Disciplina (ponte N:N entre Curso e Disciplina)
-- ----------------------------------------------------------------------------
CREATE TABLE bridge_curso_disciplina (
    sk_dim_curso      INTEGER NOT NULL REFERENCES dim_curso(sk_dim_curso),
    sk_dim_disciplina INTEGER NOT NULL REFERENCES dim_disciplina(sk_dim_disciplina),
    tipo              VARCHAR(20) NOT NULL,  -- 'Obrigatória' ou 'Eletiva'
    PRIMARY KEY (sk_dim_curso, sk_dim_disciplina)
);

-- ----------------------------------------------------------------------------
-- Professor
-- ----------------------------------------------------------------------------
CREATE TABLE dim_professor (
    sk_professor     INTEGER PRIMARY KEY DEFAULT nextval('seq_professor_id'),
    nome             VARCHAR(150) NOT NULL,
    cpf              VARCHAR(14)  NOT NULL UNIQUE,
    data_contratacao DATE         NOT NULL,
    salario          DECIMAL(10,2),
    titulo           VARCHAR(40)
);

-- ----------------------------------------------------------------------------
-- Grupo_Professor (ponte N:N — grupos de ensino, suporta coautoria/coensino)
-- ----------------------------------------------------------------------------
CREATE TABLE bridge_grupo_professor (
    sk_grupo_professor INTEGER NOT NULL,
    sk_professor        INTEGER NOT NULL REFERENCES dim_professor(sk_professor),
    PRIMARY KEY (sk_grupo_professor, sk_professor)
);

-- ----------------------------------------------------------------------------
-- Turma Disciplina
-- ----------------------------------------------------------------------------
CREATE TABLE dim_turma_disciplina (
    sk_dim_turma_disciplina INTEGER PRIMARY KEY DEFAULT nextval('seq_turma_disciplina_id'),
    periodo_disciplina      VARCHAR(10) NOT NULL,
    horario                 VARCHAR(30),
    turno                   VARCHAR(20) NOT NULL
);

-- ----------------------------------------------------------------------------
-- Data
-- ----------------------------------------------------------------------------
CREATE TABLE dim_data (
    sk_dim_data   INTEGER PRIMARY KEY DEFAULT nextval('seq_data_id'),
    data_registro DATE        NOT NULL UNIQUE,
    semestre      VARCHAR(10) NOT NULL
);

-- ----------------------------------------------------------------------------
-- Fato Rendimento Disciplina (grão agregado: uma linha por oferta de
-- disciplina em um curso/turma/grupo de professores, em um registro de data)
-- ----------------------------------------------------------------------------
CREATE TABLE fato_rendimento_disciplina (
    sk_fato                 INTEGER PRIMARY KEY DEFAULT nextval('seq_fato_id'),
    sk_dim_data             INTEGER NOT NULL REFERENCES dim_data(sk_dim_data),
    sk_dim_curso            INTEGER NOT NULL REFERENCES dim_curso(sk_dim_curso),
    sk_dim_turma_disciplina INTEGER NOT NULL REFERENCES dim_turma_disciplina(sk_dim_turma_disciplina),
    sk_dim_disciplina       INTEGER NOT NULL REFERENCES dim_disciplina(sk_dim_disciplina),
    sk_grupo_professor      INTEGER NOT NULL,  -- sem FK direta: chave de agrupamento resolvida via bridge_grupo_professor

    qtd_matriculados        INTEGER       NOT NULL,
    qtd_aprovacoes_nota     INTEGER       NOT NULL,
    qtd_reprovacoes_nota    INTEGER       NOT NULL,
    qtd_reprovacoes_faltas  INTEGER       NOT NULL,
    menor_nota              DECIMAL(4,2)  NOT NULL,
    maior_nota               DECIMAL(4,2)  NOT NULL,
    mediana_notas           DECIMAL(4,2)  NOT NULL,
    media_notas              DECIMAL(4,2)  NOT NULL,
    media_faltas             DECIMAL(5,2)  NOT NULL,

    qtd_nota_0_a_2_9        INTEGER NOT NULL,
    qtd_nota_3_a_6_9        INTEGER NOT NULL,
    qtd_nota_7_a_7_9        INTEGER NOT NULL,
    qtd_nota_8_a_8_9        INTEGER NOT NULL,
    qtd_nota_9_a_10         INTEGER NOT NULL
);

-- ----------------------------------------------------------------------------
-- Índices analíticos
-- ----------------------------------------------------------------------------
CREATE INDEX idx_fato_curso            ON fato_rendimento_disciplina(sk_dim_curso);
CREATE INDEX idx_fato_disciplina       ON fato_rendimento_disciplina(sk_dim_disciplina);
CREATE INDEX idx_fato_turma            ON fato_rendimento_disciplina(sk_dim_turma_disciplina);
CREATE INDEX idx_fato_data             ON fato_rendimento_disciplina(sk_dim_data);
CREATE INDEX idx_fato_grupo_professor  ON fato_rendimento_disciplina(sk_grupo_professor);
CREATE INDEX idx_bridge_gp_professor   ON bridge_grupo_professor(sk_professor);
CREATE INDEX idx_bridge_cd_disciplina  ON bridge_curso_disciplina(sk_dim_disciplina);
