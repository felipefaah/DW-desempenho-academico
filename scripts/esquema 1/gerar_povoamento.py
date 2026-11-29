# -*- coding: utf-8 -*-
"""
Gerador de Povoamento Sintético (DML) para o Data Warehouse Educacional
Esquema Estrela (Fato Única: fato_disciplina)
Compatível com DuckDB. Uso: python gerar_povoamento.py [saida.sql]
"""

import random
import sys
from datetime import date, timedelta

random.seed(42)

SEMESTRES = [
    "2021.1", "2021.2",
    "2022.1", "2022.2",
    "2023.1", "2023.2",
    "2024.1", "2024.2",
    "2025.1", "2025.2",
    "2026.1", "2026.2",
]

DATAS_SEMESTRE = {
    "2021.1": date(2021, 5, 10),
    "2021.2": date(2021, 10, 18),
    "2022.1": date(2022, 4, 11),
    "2022.2": date(2022, 9, 26),
    "2023.1": date(2023, 3, 20),
    "2023.2": date(2023, 8, 28),
    "2024.1": date(2024, 3, 18),
    "2024.2": date(2024, 8, 26),
    "2025.1": date(2025, 3, 17),
    "2025.2": date(2025, 8, 25),
    "2026.1": date(2026, 3, 16),
    "2026.2": date(2026, 8, 24),
}

# Hierarquia Institucional: (codigo, nome, campus, centro, departamento, grau, modalidade)
CURSOS = [
    ("CC01", "Ciência da Computação", "Campus Recife", "CIn", "Departamento de Ciência da Computação", "Bacharelado", "Presencial"),
    ("EC02", "Engenharia da Computação", "Campus Recife", "CIn", "Departamento de Engenharia da Computação", "Bacharelado", "Presencial"),
    ("SI03", "Sistemas de Informação", "Campus Recife", "CIn", "Departamento de Sistemas de Informação", "Bacharelado", "Presencial"),
    ("CV04", "Engenharia Civil", "Campus Recife", "CTG", "Departamento de Engenharia Civil", "Bacharelado", "Presencial"),
    ("EM05", "Engenharia Mecânica", "Campus Recife", "CTG", "Departamento de Engenharia Mecânica", "Bacharelado", "Presencial"),
    ("MT06", "Matemática", "Campus Recife", "CCEN", "Departamento de Matemática", "Licenciatura", "Presencial"),
    ("FS07", "Física", "Campus Recife", "CCEN", "Departamento de Física", "Bacharelado", "Presencial"),
    ("AD08", "Administração", "Campus Recife", "CCSA", "Departamento de Ciências Administrativas", "Bacharelado", "Presencial"),
    ("EC09", "Ciências Econômicas", "Campus Recife", "CCSA", "Departamento de Economia", "Bacharelado", "Presencial"),
    ("EP10", "Engenharia de Produção", "Campus Agreste", "CAA", "Núcleo de Tecnologia", "Bacharelado", "Presencial"),
    ("DS11", "Design", "Campus Agreste", "CAA", "Núcleo de Design e Comunicação", "Bacharelado", "Presencial"),
    ("LF12", "Licenciatura em Física", "Campus Agreste", "CAA", "Núcleo de Formação Docente", "Licenciatura", "Presencial"),
    ("NT13", "Nutrição", "Campus Vitória", "CAV", "Núcleo de Nutrição", "Bacharelado", "Presencial"),
    ("EF14", "Educação Física", "Campus Vitória", "CAV", "Núcleo de Educação Física e Ciências do Esporte", "Licenciatura", "Presencial"),
]

# Atributos de oferta do curso (por código):
# (modalidade_ingresso, turno, duracao, ch_total, semestre_min, semestre_max, curriculo)
# Todos 'Semestral': há ingressantes em .1 e .2 em todos os cursos.
# semestre_min <= 8 porque os concluintes da base levam de 8 a 10 semestres.
CURSOS_OFERTA = {
    "CC01": ("Semestral", "Integral", 9, 3240, 8, 14, "2019"),
    "EC02": ("Semestral", "Integral", 10, 3720, 8, 15, "2018"),
    "SI03": ("Semestral", "Noturno", 8, 3000, 7, 12, "2020"),
    "CV04": ("Semestral", "Integral", 10, 3960, 8, 15, "2017"),
    "EM05": ("Semestral", "Integral", 10, 3900, 8, 15, "2017"),
    "MT06": ("Semestral", "Noturno", 8, 3200, 7, 12, "2019"),
    "FS07": ("Semestral", "Integral", 8, 2880, 7, 12, "2016"),
    "AD08": ("Semestral", "Noturno", 8, 3000, 7, 12, "2018"),
    "EC09": ("Semestral", "Integral", 8, 3000, 7, 12, "2015"),
    "EP10": ("Semestral", "Integral", 10, 3720, 8, 15, "2019"),
    "DS11": ("Semestral", "Integral", 8, 2760, 7, 12, "2021"),
    "LF12": ("Semestral", "Noturno", 9, 3300, 8, 14, "2019"),
    "NT13": ("Semestral", "Integral", 9, 3600, 8, 14, "2018"),
    "EF14": ("Semestral", "Noturno", 8, 3240, 7, 12, "2020"),
}

# Disciplinas: (codigo, nome, creditos, carga_horaria, taxa_reprovacao_base, prop_falta)
DISCIPLINAS = [
    ("MAT101", "Cálculo Diferencial e Integral 1", 4, 60, 0.36, 0.25),
    ("MAT102", "Álgebra Linear", 4, 60, 0.28, 0.22),
    ("INF101", "Algoritmos e Estruturas de Dados", 4, 60, 0.31, 0.20),
    ("INF102", "Banco de Dados", 4, 60, 0.16, 0.30),
    ("INF103", "Engenharia de Software", 4, 60, 0.12, 0.35),
    ("FIS101", "Física Geral 1", 4, 60, 0.34, 0.28),
    ("EST101", "Probabilidade e Estatística", 4, 60, 0.27, 0.24),
    ("INF104", "Redes de Computadores", 4, 60, 0.15, 0.32),
    ("INF105", "Sistemas Operacionais", 4, 60, 0.22, 0.26),
    ("ADM101", "Fundamentos de Gestão e Economia", 4, 60, 0.11, 0.45),
    ("MET101", "Metodologia Científica", 2, 30, 0.08, 0.55),
    ("INF106", "Inteligência Artificial", 4, 60, 0.14, 0.25),
    ("QUI101", "Química Geral", 4, 60, 0.25, 0.30),
    ("BIO101", "Biologia Celular e Molecular", 4, 60, 0.18, 0.33),
    ("TCC101", "Trabalho de Conclusão de Curso", 6, 90, 0.06, 0.40),
]

NOMES_PROPRIOS = [
    "Ana", "Bruno", "Carlos", "Daniela", "Eduardo", "Fernanda", "Gabriel", "Helena",
    "Igor", "Juliana", "Lucas", "Mariana", "Nathan", "Olívia", "Pedro", "Rafaela",
    "Samuel", "Tatiana", "Vinícius", "Yasmin", "Arthur", "Beatriz", "Caio", "Larissa",
    "Matheus", "Camila", "Felipe", "Letícia", "Guilherme", "Isabela", "Rodrigo", "Bianca",
    "Thiago", "Natália", "Gustavo", "Amanda", "Henrique", "Clara", "Diego", "Sofia"
]

SOBRENOMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira",
    "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes",
    "Soares", "Fernandes", "Vieira", "Barbosa", "Rocha", "Dias", "Nascimento", "Andrade",
    "Moreira", "Nunes", "Marques", "Machado", "Mendes", "Freitas", "Cardoso", "Ramos"
]

TURNOS_HORARIOS = [
    ("Manhã", "SEG/QUA 08:00-10:00"),
    ("Manhã", "TER/QUI 10:00-12:00"),
    ("Tarde", "SEG/QUA 14:00-16:00"),
    ("Tarde", "TER/QUI 16:00-18:00"),
    ("Noite", "SEG/QUA 19:00-21:00"),
    ("Noite", "TER/QUI 21:00-22:40"),
]

GENEROS = ["Feminino", "Masculino", "Não-binário"]
PESOS_GENERO = [0.47, 0.51, 0.02]

RACAS = ["Parda", "Branca", "Preta", "Amarela", "Indígena"]
PESOS_RACA = [0.44, 0.38, 0.14, 0.02, 0.02]

ESCOLAS_EM = ["Pública", "Privada"]
PESOS_ESCOLA = [0.54, 0.46]

FORMAS_INGRESSO = ["SISU", "Vestibular", "Transferência", "Portador de Diploma"]
PESOS_INGRESSO = [0.78, 0.12, 0.06, 0.04]

COTAS_PUBLICA = [
    "L1 - Baixa Renda",
    "L2 - Baixa Renda + PPI",
    "L5 - Independente de Renda",
    "L6 - Independente de Renda + PPI",
    "PcD - Pessoa com Deficiência",
]

TITULOS_PROF = ["Doutor", "Mestre", "Especialista"]
PESOS_TITULO = [0.72, 0.23, 0.05]

# Matriz curricular (bridge_curso_disciplina)
# Disciplinas de base: obrigatórias em todos os cursos.
DISCIPLINAS_BASE = {"MAT101", "MAT102", "INF101", "FIS101", "EST101", "MET101", "TCC101"}
# Demais disciplinas: obrigatórias apenas nos cursos listados; eletivas nos outros.
OBRIGATORIA_EM = {
    "INF102": {"CC01", "EC02", "SI03", "EP10"},
    "INF103": {"CC01", "EC02", "SI03"},
    "INF104": {"CC01", "EC02", "SI03"},
    "INF105": {"CC01", "EC02"},
    "INF106": {"CC01"},
    "ADM101": {"AD08", "EC09", "EP10", "SI03", "CV04", "EM05"},
    "QUI101": {"CV04", "EM05", "FS07", "LF12", "NT13"},
    "BIO101": {"NT13", "EF14"},
}

# Perfil do aluno (atributos adicionados ao diagrama do esquema 1)
NOMES_FEMININOS = [
    "Maria", "Ana", "Rosângela", "Cláudia", "Sandra", "Patrícia", "Márcia", "Luciana",
    "Adriana", "Fernanda", "Juliana", "Helena", "Tatiana", "Daniela", "Simone", "Vera",
    "Josefa", "Cristina", "Elaine", "Fátima",
]
NOMES_MASCULINOS = [
    "José", "João", "Antônio", "Francisco", "Paulo", "Marcos", "Sérgio", "Roberto",
    "Carlos", "Eduardo", "Rodrigo", "Fernando", "Luiz", "Ricardo", "Severino", "Jorge",
    "Manoel", "Alexandre", "Fábio", "Gilberto",
]

FAIXAS_ETARIAS = ["Até 20", "21 a 24", "25 a 29", "30 ou mais"]

ESTADOS_CIVIS = ["Solteiro(a)", "União estável", "Casado(a)", "Divorciado(a)"]
PESOS_ESTADO_CIVIL = {  # por faixa etária no ingresso
    "Até 20": [0.97, 0.02, 0.01, 0.00],
    "21 a 24": [0.90, 0.06, 0.04, 0.00],
    "25 a 29": [0.68, 0.14, 0.16, 0.02],
    "30 ou mais": [0.35, 0.17, 0.38, 0.10],
}

NATURALIDADES_POR_CAMPUS = {
    "Campus Recife": (
        ["Recife/PE", "Olinda/PE", "Jaboatão dos Guararapes/PE", "Paulista/PE", "Camaragibe/PE",
         "Caruaru/PE", "Petrolina/PE", "João Pessoa/PB", "Maceió/AL", "Natal/RN", "Fortaleza/CE",
         "Salvador/BA", "São Paulo/SP"],
        [0.42, 0.10, 0.10, 0.06, 0.04, 0.04, 0.03, 0.05, 0.04, 0.03, 0.03, 0.03, 0.03],
    ),
    "Campus Agreste": (
        ["Caruaru/PE", "Garanhuns/PE", "Santa Cruz do Capibaribe/PE", "Toritama/PE", "Bezerros/PE",
         "Gravatá/PE", "Belo Jardim/PE", "Recife/PE", "Campina Grande/PB"],
        [0.45, 0.10, 0.10, 0.06, 0.07, 0.06, 0.06, 0.06, 0.04],
    ),
    "Campus Vitória": (
        ["Vitória de Santo Antão/PE", "Pombos/PE", "Gravatá/PE", "Escada/PE", "Chã Grande/PE",
         "Moreno/PE", "Recife/PE", "Jaboatão dos Guararapes/PE"],
        [0.48, 0.08, 0.08, 0.07, 0.07, 0.07, 0.10, 0.05],
    ),
}
# Estrangeiros: 'Cidade/código do país'
NATURALIDADES_ESTRANGEIRAS = ["Luanda/AO", "Maputo/MZ", "Praia/CV", "Bissau/GW", "Porto Príncipe/HT", "Caracas/VE"]

BAIRROS_POR_CAMPUS = {
    "Campus Recife": [
        "Boa Viagem", "Várzea", "Cidade Universitária", "Iputinga", "Casa Amarela", "Madalena",
        "Torre", "Afogados", "Imbiribeira", "Espinheiro", "Graças", "Ibura", "Engenho do Meio",
        "Cordeiro", "Boa Vista", "Jardim São Paulo", "Casa Forte", "Areias",
    ],
    "Campus Agreste": [
        "Maurício de Nassau", "Universitário", "Indianópolis", "Salgado", "Petrópolis",
        "Vassoural", "Divinópolis", "São Francisco", "Nova Caruaru", "Kennedy",
    ],
    "Campus Vitória": [
        "Matriz", "Livramento", "Lídia Queiroz", "Água Branca", "Bela Vista", "Cajá",
        "Mondé", "Redenção",
    ],
}

FAIXAS_ECONOMICAS = ["Até 1 SM", "1 a 3 SM", "3 a 5 SM", "Acima de 5 SM"]
PESOS_ECON_BAIXA_RENDA = [0.62, 0.38, 0.00, 0.00]   # cotas L1/L2
PESOS_ECON_PUBLICA = [0.25, 0.50, 0.18, 0.07]
PESOS_ECON_PRIVADA = [0.04, 0.24, 0.32, 0.40]

DEFICIENCIAS = ["Física", "Visual", "Auditiva", "Intelectual"]
PESOS_DEFICIENCIA = [0.38, 0.30, 0.22, 0.10]


def esc(val):
    if val is None:
        return "NULL"
    if isinstance(val, (int, float)):
        return str(val)
    return "'" + str(val).replace("'", "''") + "'"


def gerar_cpf(idx):
    base = 100000000 + idx * 7919
    s = f"{base:09d}"
    d1 = sum(int(s[i]) * (10 - i) for i in range(9)) * 10 % 11
    d1 = 0 if d1 == 10 else d1
    s2 = s + str(d1)
    d2 = sum(int(s2[i]) * (11 - i) for i in range(10)) * 10 % 11
    d2 = 0 if d2 == 10 else d2
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{d1}{d2}"


def gerar_nome():
    return f"{random.choice(NOMES_PROPRIOS)} {random.choice(SOBRENOMES)} {random.choice(SOBRENOMES)}"


def idade_em(nascimento, referencia):
    return referencia.year - nascimento.year - (
        (referencia.month, referencia.day) < (nascimento.month, nascimento.day)
    )


def faixa_etaria(idade):
    if idade <= 20:
        return "Até 20"
    if idade <= 24:
        return "21 a 24"
    if idade <= 29:
        return "25 a 29"
    return "30 ou mais"


def gerar_perfil_aluno(a):
    """Sorteia os atributos de perfil do aluno (data de nascimento, filiação, origem etc.).

    Chamada só depois que dim_aluno e fato_disciplina originais foram sorteadas,
    para não alterar a sequência do random.seed(42) que gera os dados já existentes.
    """
    campus = CURSOS[a["sk_curso"] - 1][2]
    data_ingresso = DATAS_SEMESTRE[a["sem_ingresso"]]
    ano_ingresso = data_ingresso.year

    # Idade no ingresso: portadores de diploma e transferidos tendem a ser mais velhos
    if a["forma_ingresso"] == "Portador de Diploma":
        idade_alvo = random.randint(23, 40)
    elif a["forma_ingresso"] == "Transferência":
        idade_alvo = random.randint(19, 30)
    else:
        faixa = random.choices([(17, 19), (20, 24), (25, 29), (30, 45)], weights=[0.52, 0.33, 0.10, 0.05], k=1)[0]
        idade_alvo = random.randint(*faixa)
    nascimento = date(ano_ingresso - idade_alvo, data_ingresso.month, data_ingresso.day) - timedelta(days=random.randint(0, 364))
    fx_etaria = faixa_etaria(idade_em(nascimento, data_ingresso))

    # Conclusão do ensino médio: por volta dos 17-18 anos, sempre antes do ano de ingresso
    ano_conclusao_em = min(nascimento.year + 17 + random.choice([0, 0, 1]), ano_ingresso - 1)

    estado_civil = random.choices(ESTADOS_CIVIS, weights=PESOS_ESTADO_CIVIL[fx_etaria], k=1)[0]

    if random.random() < 0.985:
        nacionalidade = "Brasileira"
        cidades, pesos = NATURALIDADES_POR_CAMPUS[campus]
        naturalidade = random.choices(cidades, weights=pesos, k=1)[0]
    else:
        nacionalidade = "Estrangeira"
        naturalidade = random.choice(NATURALIDADES_ESTRANGEIRAS)
    bairro = random.choice(BAIRROS_POR_CAMPUS[campus])

    # Filiação: mãe e pai herdam o 1º e o 2º sobrenome do aluno
    _, sobrenome_1, sobrenome_2 = a["nome"].split(" ")
    nome_mae = f"{random.choice(NOMES_FEMININOS)} {random.choice(SOBRENOMES)} {sobrenome_1}"
    if random.random() < 0.10:
        nome_pai = "Não declarado"
    else:
        nome_pai = f"{random.choice(NOMES_MASCULINOS)} {random.choice(SOBRENOMES)} {sobrenome_2}"

    if a["tipo_cota"].startswith(("L1", "L2")):
        pesos_econ = PESOS_ECON_BAIXA_RENDA
    elif a["escola_em"] == "Pública":
        pesos_econ = PESOS_ECON_PUBLICA
    else:
        pesos_econ = PESOS_ECON_PRIVADA
    faixa_economica = random.choices(FAIXAS_ECONOMICAS, weights=pesos_econ, k=1)[0]

    if a["tipo_cota"].startswith("PcD") or random.random() < 0.03:
        deficiencia = random.choices(DEFICIENCIAS, weights=PESOS_DEFICIENCIA, k=1)[0]
    else:
        deficiencia = "Nenhuma"

    return {
        "data_nascimento": nascimento.isoformat(),
        "faixa_etaria": fx_etaria,
        "estado_civil": estado_civil,
        "nacionalidade": nacionalidade,
        "naturalidade": naturalidade,
        "bairro_residencia": bairro,
        "nome_mae": nome_mae,
        "nome_pai": nome_pai,
        "faixa_economica": faixa_economica,
        "deficiencia": deficiencia,
        "ano_conclusao_em": ano_conclusao_em,
    }


def main():
    linhas = []
    linhas.append("-- ============================================================================")
    linhas.append("-- POVOAMENTO DO DATA WAREHOUSE EDUCACIONAL (ESQUEMA ESTRELA - FATO ÚNICA)")
    linhas.append("-- ============================================================================")
    linhas.append("BEGIN;\n")

    # 1. dim_data
    linhas.append("-- 1. Povoamento dim_data")
    semestre_to_sk_data = {}
    for idx, sem in enumerate(SEMESTRES, start=1):
        semestre_to_sk_data[sem] = idx
        dt_str = DATAS_SEMESTRE[sem].isoformat()
        linhas.append(
            f"INSERT INTO dim_data (sk_dim_data, data_registro, semestre) "
            f"VALUES ({idx}, {esc(dt_str)}, {esc(sem)});"
        )

    # 2. dim_curso
    linhas.append("-- 2. Povoamento dim_curso")
    for idx, c in enumerate(CURSOS, start=1):
        cod, nome, campus, centro, depto, grau, mod = c
        mod_ing, turno_c, duracao_c, ch_total, sem_min, sem_max, curriculo = CURSOS_OFERTA[cod]
        linhas.append(
            f"INSERT INTO dim_curso (sk_dim_curso, codigo, nome, campus, centro, departamento, grau_academico, modalidade_ensino, "
            f"modalidade_ingresso, turno, duracao, ch_total, semestre_min, semestre_max, curriculo) "
            f"VALUES ({idx}, {esc(cod)}, {esc(nome)}, {esc(campus)}, {esc(centro)}, {esc(depto)}, {esc(grau)}, {esc(mod)}, "
            f"{esc(mod_ing)}, {esc(turno_c)}, {duracao_c}, {ch_total}, {sem_min}, {sem_max}, {esc(curriculo)});"
        )

    # 3. dim_disciplina
    linhas.append("-- 3. Povoamento dim_disciplina")
    for idx, d in enumerate(DISCIPLINAS, start=1):
        cod, nome, cred, ch, _, _ = d
        linhas.append(
            f"INSERT INTO dim_disciplina (sk_dim_disciplina, codigo, nome, creditos, carga_horaria) "
            f"VALUES ({idx}, {esc(cod)}, {esc(nome)}, {cred}, {ch});"
        )

    # 4. dim_professor
    linhas.append("-- 4. Povoamento dim_professor")
    num_professores = 48
    for idx in range(1, num_professores + 1):
        nome = gerar_nome()
        cpf = gerar_cpf(5000 + idx)
        titulo = random.choices(TITULOS_PROF, weights=PESOS_TITULO, k=1)[0]
        ano_c = random.randint(2005, 2023)
        dt_c = date(ano_c, random.randint(2, 11), random.randint(1, 28)).isoformat()
        salario = round(
            random.uniform(13500, 21000) if titulo == "Doutor"
            else random.uniform(9500, 14000) if titulo == "Mestre"
            else random.uniform(6500, 9500),
            2
        )
        linhas.append(
            f"INSERT INTO dim_professor (sk_professor, nome, cpf, data_contratacao, salario, titulo) "
            f"VALUES ({idx}, {esc(nome)}, {esc(cpf)}, {esc(dt_c)}, {salario}, {esc(titulo)});"
        )

    # 5. dim_turma_disciplina & bridge_turma_professor (ligação pela esquerda)
    linhas.append("-- 5. Povoamento dim_turma_disciplina e bridge_turma_professor")
    turmas_por_semestre = {sem: [] for sem in SEMESTRES}
    sk_turma = 1
    bridge_rows = []

    for sem in SEMESTRES:
        for turno, horario in TURNOS_HORARIOS:
            for _ in range(2):
                linhas.append(
                    f"INSERT INTO dim_turma_disciplina (sk_dim_turma_disciplina, periodo_disciplina, horario, turno) "
                    f"VALUES ({sk_turma}, {esc(sem)}, {esc(horario)}, {esc(turno)});"
                )
                turmas_por_semestre[sem].append((sk_turma, turno))

                # 85% das turmas têm 1 professor; 15% têm 2 professores (co-docência)
                qtd_prof = 2 if random.random() < 0.15 else 1
                profs_escolhidos = random.sample(range(1, num_professores + 1), qtd_prof)
                for p_id in profs_escolhidos:
                    bridge_rows.append((sk_turma, p_id))

                sk_turma += 1

    for t_id, p_id in bridge_rows:
        linhas.append(
            f"INSERT INTO bridge_turma_professor (sk_dim_turma_disciplina, sk_professor) "
            f"VALUES ({t_id}, {p_id});"
        )
    linhas.append("")

    # 6. dim_aluno e fato_disciplina (sorteio; os INSERTs são emitidos depois)
    num_alunos = 620
    sk_fato = 1
    fato_inserts = []
    alunos = []
    pares_curso_disciplina = set()

    risco_curso = {
        1: 0.24, 2: 0.29, 3: 0.22, 4: 0.26, 5: 0.30, 6: 0.38, 7: 0.41,
        8: 0.18, 9: 0.21, 10: 0.25, 11: 0.19, 12: 0.36, 13: 0.15, 14: 0.17
    }

    for idx_aluno in range(1, num_alunos + 1):
        sk_curso = random.randint(1, len(CURSOS))
        idx_ing = random.randint(0, len(SEMESTRES) - 2)
        sem_ingresso = SEMESTRES[idx_ing]
        ano_ing = sem_ingresso.split(".")[0]
        per_ing = sem_ingresso.split(".")[1]
        matricula = f"{ano_ing}{per_ing}{sk_curso:02d}{idx_aluno:04d}"

        nome = gerar_nome()
        cpf = gerar_cpf(idx_aluno)
        genero = random.choices(GENEROS, weights=PESOS_GENERO, k=1)[0]
        raca = random.choices(RACAS, weights=PESOS_RACA, k=1)[0]
        escola_em = random.choices(ESCOLAS_EM, weights=PESOS_ESCOLA, k=1)[0]
        forma_ing = random.choices(FORMAS_INGRESSO, weights=PESOS_INGRESSO, k=1)[0]

        if escola_em == "Pública" and forma_ing in ("SISU", "Vestibular"):
            tipo_cota = random.choice(COTAS_PUBLICA)
        else:
            tipo_cota = "Ampla Concorrência"

        semestres_disponiveis = len(SEMESTRES) - idx_ing
        prob_evasao = risco_curso[sk_curso] + (0.05 if escola_em == "Pública" else 0.0)

        if semestres_disponiveis >= 8 and random.random() < 0.42:
            status = "Concluído"
            duracao = random.randint(8, min(10, semestres_disponiveis))
            sem_saida = SEMESTRES[idx_ing + duracao - 1]
        elif random.random() < prob_evasao:
            status = random.choices(["Evadido", "Desligado", "Cancelado"], weights=[0.65, 0.20, 0.15], k=1)[0]
            max_dur = min(semestres_disponiveis, 6)
            pesos_dur = [0.40, 0.28, 0.16, 0.08, 0.05, 0.03][:max_dur]
            duracao = random.choices(range(1, max_dur + 1), weights=pesos_dur, k=1)[0]
            sem_saida = SEMESTRES[idx_ing + duracao - 1]
        else:
            status = "Ativo"
            duracao = semestres_disponiveis
            sem_saida = None

        aluno = {
            "sk": idx_aluno, "matricula": matricula, "nome": nome, "cpf": cpf, "genero": genero,
            "raca": raca, "escola_em": escola_em, "forma_ingresso": forma_ing, "tipo_cota": tipo_cota,
            "sem_ingresso": sem_ingresso, "sem_saida": sem_saida, "status": status, "sk_curso": sk_curso,
            "qtd_trancamentos": 0, "ch_integralizada": 0,
        }
        alunos.append(aluno)

        turno_preferencial = random.choices(["Manhã", "Tarde", "Noite"], weights=[0.42, 0.28, 0.30], k=1)[0]
        base_afinidade = random.uniform(6.2, 8.8) if escola_em == "Privada" else random.uniform(5.6, 8.5)
        if status in ("Evadido", "Desligado", "Cancelado"):
            base_afinidade -= 1.3

        for offset in range(duracao):
            sem_atual = SEMESTRES[idx_ing + offset]
            sk_data = semestre_to_sk_data[sem_atual]
            eh_ultimo_sem_evadido = (offset == duracao - 1) and (status in ("Evadido", "Desligado", "Cancelado"))

            # 25% dos evadidos realizam trancamento total no último semestre antes da saída
            trancamento_total = eh_ultimo_sem_evadido and (random.random() < 0.25)

            qtd_disc = random.randint(3, 5)
            discs_sem = random.sample(range(1, len(DISCIPLINAS) + 1), qtd_disc)

            turmas_sem = turmas_por_semestre[sem_atual]
            turmas_turno = [t[0] for t in turmas_sem if t[1] == turno_preferencial]

            for sk_disc in discs_sem:
                _, _, _, ch, taxa_rep_disc, prop_falta = DISCIPLINAS[sk_disc - 1]
                sk_turma_esc = random.choice(turmas_turno if random.random() < 0.8 else [t[0] for t in turmas_sem])

                turno_real = next(t[1] for t in turmas_sem if t[0] == sk_turma_esc)
                ajuste_turno = -0.35 if turno_real == "Noite" else 0.0

                if trancamento_total or (random.random() < 0.04):
                    situacao = "Trancado"
                    nota = 0.00
                    falta = random.randint(0, 6)
                else:
                    prob_rep = min(0.75, max(0.04, taxa_rep_disc + (7.0 - base_afinidade) * 0.08 + (-ajuste_turno * 0.12)))
                    if random.random() < prob_rep:
                        if random.random() < prop_falta:
                            situacao = "Reprovado por falta"
                            falta = random.randint(int(ch * 0.28), int(ch * 0.65))
                            nota = round(random.uniform(0.0, 5.5), 2)
                        else:
                            situacao = "Reprovado por nota"
                            falta = random.randint(0, int(ch * 0.22))
                            nota = round(random.uniform(1.5, 4.9), 2)
                    else:
                        situacao = "Aprovado"
                        falta = random.randint(0, int(ch * 0.20))
                        nota = round(min(10.0, max(5.0, random.gauss(base_afinidade + ajuste_turno, 1.1))), 2)

                # Métricas derivadas da fato para dim_aluno (não consomem o random)
                if situacao == "Trancado":
                    aluno["qtd_trancamentos"] += 1
                elif situacao == "Aprovado":
                    aluno["ch_integralizada"] += ch
                pares_curso_disciplina.add((sk_curso, sk_disc))

                fato_inserts.append(
                    f"INSERT INTO fato_disciplina (sk_fato, sk_dim_aluno, sk_dim_disciplina, sk_dim_curso, sk_dim_turma_disciplina, sk_dim_data, nota_final, falta, situacao_disciplina) "
                    f"VALUES ({sk_fato}, {idx_aluno}, {sk_disc}, {sk_curso}, {sk_turma_esc}, {sk_data}, {nota:.2f}, {falta}, {esc(situacao)});"
                )
                sk_fato += 1

    # 6. dim_turma_aluno: uma coorte por semestre de ingresso presente nos alunos.
    # Prazos institucionais: o menor semestre_min e o maior semestre_max entre os cursos.
    linhas.append("-- 6. Povoamento dim_turma_aluno")
    tempo_min = min(o[4] for o in CURSOS_OFERTA.values())
    tempo_max = max(o[5] for o in CURSOS_OFERTA.values())
    sems_ingresso = sorted({a["sem_ingresso"] for a in alunos}, key=SEMESTRES.index)
    coorte_to_sk = {}
    for idx, sem in enumerate(sems_ingresso, start=1):
        coorte_to_sk[sem] = idx
        ano, per = sem.split(".")
        linhas.append(
            f"INSERT INTO dim_turma_aluno (sk_dim_turma_aluno, ano_ingresso, semestre_ingresso, ano_semestre_ingresso, tempo_min, tempo_max) "
            f"VALUES ({idx}, {int(ano)}, {int(per)}, {esc(sem)}, {tempo_min}, {tempo_max});"
        )

    # 7. dim_aluno (perfil sorteado só agora, após toda a geração original)
    linhas.append("-- 7. Povoamento dim_aluno")
    for a in alunos:
        p = gerar_perfil_aluno(a)
        meio_ingresso = "Ampla concorrência" if a["tipo_cota"] == "Ampla Concorrência" else "Reserva de vagas"
        if a["status"] == "Evadido":
            sem_evasao, ano_evasao = a["sem_saida"], int(a["sem_saida"].split(".")[0])
        else:
            sem_evasao, ano_evasao = None, None
        linhas.append(
            f"INSERT INTO dim_aluno (sk_dim_aluno, matricula, nome, cpf, genero, raca_etnia, escola_em, forma_ingresso, tipo_cota, semestre_ingresso, semestre_saida, status, "
            f"sk_dim_curso, sk_dim_turma_aluno, data_nascimento, faixa_etaria, estado_civil, nacionalidade, naturalidade, bairro_residencia, nome_mae, nome_pai, "
            f"faixa_economica, deficiencia, ano_conclusao_em, nivel_ensino, meio_ingresso, semestre_evasao, ano_evasao, qtd_trancamentos, ch_integralizada) "
            f"VALUES ({a['sk']}, {esc(a['matricula'])}, {esc(a['nome'])}, {esc(a['cpf'])}, {esc(a['genero'])}, {esc(a['raca'])}, {esc(a['escola_em'])}, "
            f"{esc(a['forma_ingresso'])}, {esc(a['tipo_cota'])}, {esc(a['sem_ingresso'])}, {esc(a['sem_saida'])}, {esc(a['status'])}, "
            f"{a['sk_curso']}, {coorte_to_sk[a['sem_ingresso']]}, {esc(p['data_nascimento'])}, {esc(p['faixa_etaria'])}, {esc(p['estado_civil'])}, "
            f"{esc(p['nacionalidade'])}, {esc(p['naturalidade'])}, {esc(p['bairro_residencia'])}, {esc(p['nome_mae'])}, {esc(p['nome_pai'])}, "
            f"{esc(p['faixa_economica'])}, {esc(p['deficiencia'])}, {p['ano_conclusao_em']}, 'Graduação', {esc(meio_ingresso)}, "
            f"{esc(sem_evasao)}, {esc(ano_evasao)}, {a['qtd_trancamentos']}, {a['ch_integralizada']});"
        )

    # 8. bridge_curso_disciplina: todo par (curso, disciplina) cursado na fato
    linhas.append("-- 8. Povoamento bridge_curso_disciplina")
    for sk_c, sk_d in sorted(pares_curso_disciplina):
        cod_curso = CURSOS[sk_c - 1][0]
        cod_disc = DISCIPLINAS[sk_d - 1][0]
        obrigatoria = cod_disc in DISCIPLINAS_BASE or cod_curso in OBRIGATORIA_EM.get(cod_disc, set())
        linhas.append(
            f"INSERT INTO bridge_curso_disciplina (sk_dim_curso, sk_dim_disciplina, tipo) "
            f"VALUES ({sk_c}, {sk_d}, {esc('Obrigatória' if obrigatoria else 'Eletiva')});"
        )

    linhas.append("-- 9. Povoamento fato_disciplina")
    linhas.extend(fato_inserts)
    linhas.append("COMMIT;\n")

    destino = sys.argv[1] if len(sys.argv) > 1 else "dml_povoamento.sql"
    with open(destino, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print(f"{destino} gerado com sucesso: {num_alunos} alunos, {len(sems_ingresso)} coortes de ingresso, {sk_turma - 1} turmas, "
          f"{len(bridge_rows)} vínculos turma-professor, {len(pares_curso_disciplina)} pares curso-disciplina, "
          f"{sk_fato - 1} registros na fato_disciplina.")


if __name__ == "__main__":
    main()
