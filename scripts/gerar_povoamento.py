# -*- coding: utf-8 -*-
"""
Gerador de Povoamento Sintético (DML) para o Data Warehouse Educacional
Esquema Estrela (Fato Única: fato_disciplina)
Compatível com DuckDB. Uso: python gerar_povoamento.py [saida.sql]
"""

import random
import sys
from datetime import date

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
        linhas.append(
            f"INSERT INTO dim_curso (sk_dim_curso, codigo, nome, campus, centro, departamento, grau_academico, modalidade_ensino) "
            f"VALUES ({idx}, {esc(cod)}, {esc(nome)}, {esc(campus)}, {esc(centro)}, {esc(depto)}, {esc(grau)}, {esc(mod)});"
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

    # 6. dim_aluno e fato_disciplina
    linhas.append("-- 6. Povoamento dim_aluno e fato_disciplina")
    num_alunos = 620
    sk_fato = 1
    fato_inserts = []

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

        linhas.append(
            f"INSERT INTO dim_aluno (sk_dim_aluno, matricula, nome, cpf, genero, raca_etnia, escola_em, forma_ingresso, tipo_cota, semestre_ingresso, semestre_saida, status) "
            f"VALUES ({idx_aluno}, {esc(matricula)}, {esc(nome)}, {esc(cpf)}, {esc(genero)}, {esc(raca)}, {esc(escola_em)}, {esc(forma_ing)}, {esc(tipo_cota)}, {esc(sem_ingresso)}, {esc(sem_saida)}, {esc(status)});"
        )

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

                fato_inserts.append(
                    f"INSERT INTO fato_disciplina (sk_fato, sk_dim_aluno, sk_dim_disciplina, sk_dim_curso, sk_dim_turma_disciplina, sk_dim_data, nota_final, falta, situacao_disciplina) "
                    f"VALUES ({sk_fato}, {idx_aluno}, {sk_disc}, {sk_curso}, {sk_turma_esc}, {sk_data}, {nota:.2f}, {falta}, {esc(situacao)});"
                )
                sk_fato += 1
    linhas.append("-- 7. Povoamento fato_disciplina")
    linhas.extend(fato_inserts)
    linhas.append("COMMIT;\n")

    destino = sys.argv[1] if len(sys.argv) > 1 else "dml_povoamento.sql"
    with open(destino, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print(f"{destino} gerado com sucesso: {num_alunos} alunos, {sk_turma - 1} turmas, {len(bridge_rows)} vínculos turma-professor, {sk_fato - 1} registros na fato_disciplina.")


if __name__ == "__main__":
    main()
