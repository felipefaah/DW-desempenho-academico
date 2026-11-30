# -*- coding: utf-8 -*-
"""
Gerador de Povoamento Sintético (DML) para o Data Warehouse Educacional
Esquema 2 - Fato Agregada (fato_rendimento_disciplina)
"""

import random
import statistics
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

# Hierarquia Institucional + campos de Curso exigidos pelo Diagrama 2:
# (codigo, nome, campus, centro, departamento, duracao_semestres,
#  modalidade_curso, modalidade_ingresso, turno, curriculo)
CURSOS = [
    ("CC01", "Ciência da Computação", "Campus Recife", "CIn", "Departamento de Ciência da Computação", 8, "Presencial", "SISU (ENEM)", "Integral", "2021.1"),
    ("EC02", "Engenharia da Computação", "Campus Recife", "CIn", "Departamento de Engenharia da Computação", 10, "Presencial", "SISU (ENEM)", "Integral", "2020.2"),
    ("SI03", "Sistemas de Informação", "Campus Recife", "CIn", "Departamento de Sistemas de Informação", 8, "Presencial", "SISU (ENEM)", "Noturno", "2019.1"),
    ("CV04", "Engenharia Civil", "Campus Recife", "CTG", "Departamento de Engenharia Civil", 10, "Presencial", "SISU (ENEM)", "Integral", "2018.2"),
    ("EM05", "Engenharia Mecânica", "Campus Recife", "CTG", "Departamento de Engenharia Mecânica", 10, "Presencial", "SISU (ENEM)", "Integral", "2018.2"),
    ("MT06", "Matemática", "Campus Recife", "CCEN", "Departamento de Matemática", 8, "Presencial", "SISU (ENEM) + Vestibular Próprio", "Noturno", "2017.1"),
    ("FS07", "Física", "Campus Recife", "CCEN", "Departamento de Física", 8, "Presencial", "SISU (ENEM)", "Vespertino", "2017.1"),
    ("AD08", "Administração", "Campus Recife", "CCSA", "Departamento de Ciências Administrativas", 8, "Presencial", "SISU (ENEM)", "Noturno", "2020.1"),
    ("EC09", "Ciências Econômicas", "Campus Recife", "CCSA", "Departamento de Economia", 8, "Presencial", "SISU (ENEM)", "Noturno", "2020.1"),
    ("EP10", "Engenharia de Produção", "Campus Agreste", "CAA", "Núcleo de Tecnologia", 10, "Presencial", "SISU (ENEM)", "Integral", "2019.2"),
    ("DS11", "Design", "Campus Agreste", "CAA", "Núcleo de Design e Comunicação", 8, "Presencial", "SISU (ENEM)", "Vespertino", "2019.2"),
    ("LF12", "Licenciatura em Física", "Campus Agreste", "CAA", "Núcleo de Formação Docente", 8, "Presencial", "SISU (ENEM) + Vestibular Próprio", "Noturno", "2017.2"),
    ("NT13", "Nutrição", "Campus Vitória", "CAV", "Núcleo de Nutrição", 8, "Presencial", "SISU (ENEM)", "Integral", "2021.1"),
    ("EF14", "Educação Física", "Campus Vitória", "CAV", "Núcleo de Educação Física e Ciências do Esporte", 8, "Presencial", "SISU (ENEM)", "Vespertino", "2019.1"),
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


def faixa_notas(notas):
    """Conta as notas nas faixas exigidas pelo Diagrama 2 (faixas não uniformes,
    exatamente como especificado: 0-2,9 / 3-6,9 / 7-7,9 / 8-8,9 / 9-10)."""
    f0, f1, f2, f3, f4 = 0, 0, 0, 0, 0
    for n in notas:
        if n < 3.0:
            f0 += 1
        elif n < 7.0:
            f1 += 1
        elif n < 8.0:
            f2 += 1
        elif n < 9.0:
            f3 += 1
        else:
            f4 += 1
    return f0, f1, f2, f3, f4


def simular_oferta(taxa_rep_disc, prop_falta, ch, ajuste_turno, qtd_matriculados):
    """Simula internamente o desempenho individual de uma turma de alunos
    para uma oferta de disciplina, apenas para computar as estatísticas
    agregadas exigidas pela fato (nenhum registro por aluno é persistido,
    pois este esquema não possui dim_aluno)."""
    notas = []
    faltas = []
    qtd_aprov = 0
    qtd_rep_nota = 0
    qtd_rep_falta = 0

    prob_rep_base = min(0.75, max(0.04, taxa_rep_disc + ajuste_turno))

    for _ in range(qtd_matriculados):
        if random.random() < prob_rep_base:
            if random.random() < prop_falta:
                nota = round(random.uniform(0.0, 5.5), 2)
                falta = random.randint(int(ch * 0.28), int(ch * 0.65))
                qtd_rep_falta += 1
            else:
                nota = round(random.uniform(1.5, 4.9), 2)
                falta = random.randint(0, int(ch * 0.22))
                qtd_rep_nota += 1
        else:
            nota = round(min(10.0, max(5.0, random.gauss(7.3, 1.3))), 2)
            falta = random.randint(0, int(ch * 0.20))
            qtd_aprov += 1

        notas.append(nota)
        faltas.append(falta)

    return {
        "qtd_matriculados": qtd_matriculados,
        "qtd_aprovacoes_nota": qtd_aprov,
        "qtd_reprovacoes_nota": qtd_rep_nota,
        "qtd_reprovacoes_faltas": qtd_rep_falta,
        "menor_nota": min(notas),
        "maior_nota": max(notas),
        "mediana_notas": round(statistics.median(notas), 2),
        "media_notas": round(statistics.mean(notas), 2),
        "media_faltas": round(statistics.mean(faltas), 2),
        "faixas": faixa_notas(notas),
    }


def main():
    linhas = []
    linhas.append("-- ============================================================================")
    linhas.append("-- POVOAMENTO DO DATA WAREHOUSE EDUCACIONAL (ESQUEMA 2 - FATO AGREGADA)")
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
        cod, nome, campus, centro, depto, duracao, mod_curso, mod_ingresso, turno, curriculo = c
        ch_total = duracao * 400
        sem_min = duracao
        sem_max = duracao + 4
        linhas.append(
            "INSERT INTO dim_curso (sk_dim_curso, codigo, nome, duracao, modalidade_curso, "
            "modalidade_ingresso, turno, ch_total, semestre_min, semestre_max, campus, centro, "
            "departamento, curriculo) VALUES ("
            f"{idx}, {esc(cod)}, {esc(nome)}, {duracao}, {esc(mod_curso)}, {esc(mod_ingresso)}, "
            f"{esc(turno)}, {ch_total}, {sem_min}, {sem_max}, {esc(campus)}, {esc(centro)}, "
            f"{esc(depto)}, {esc(curriculo)});"
        )

    # 3. dim_disciplina
    linhas.append("-- 3. Povoamento dim_disciplina")
    for idx, d in enumerate(DISCIPLINAS, start=1):
        cod, nome, cred, ch, _, _ = d
        linhas.append(
            f"INSERT INTO dim_disciplina (sk_dim_disciplina, codigo, nome, creditos, carga_horaria) "
            f"VALUES ({idx}, {esc(cod)}, {esc(nome)}, {cred}, {ch});"
        )

    # 4. bridge_curso_disciplina
    # Disciplinas "de formação geral" (índices 1-9, 1-based) aparecem em vários
    # cursos (majoritariamente como obrigatórias no curso "dono" e eletivas nos
    # demais). As demais (10-15) ficam concentradas em poucos cursos (Exatas/
    # Computação), representando disciplinas mais específicas.
    linhas.append("-- 4. Povoamento bridge_curso_disciplina")
    curso_disciplina_pairs = set()
    num_cursos = len(CURSOS)
    num_disciplinas = len(DISCIPLINAS)

    for sk_disc in range(1, num_disciplinas + 1):
        # toda disciplina pertence ao seu curso "dono" (índice espelhado, módulo)
        sk_curso_dono = ((sk_disc - 1) % num_cursos) + 1
        curso_disciplina_pairs.add((sk_curso_dono, sk_disc, "Obrigatória"))

        # disciplinas de formação geral (índices 1 a 9) também aparecem em mais
        # 2 a 4 cursos adicionais, como obrigatórias ou eletivas
        if sk_disc <= 9:
            qtd_extra = random.randint(2, 4)
            candidatos = [c for c in range(1, num_cursos + 1) if c != sk_curso_dono]
            extras = random.sample(candidatos, min(qtd_extra, len(candidatos)))
            for sk_c in extras:
                tipo = random.choices(["Obrigatória", "Eletiva"], weights=[0.65, 0.35], k=1)[0]
                curso_disciplina_pairs.add((sk_c, sk_disc, tipo))

    for sk_curso, sk_disc, tipo in sorted(curso_disciplina_pairs):
        linhas.append(
            f"INSERT INTO bridge_curso_disciplina (sk_dim_curso, sk_dim_disciplina, tipo) "
            f"VALUES ({sk_curso}, {sk_disc}, {esc(tipo)});"
        )

    disciplinas_por_curso = {c: [] for c in range(1, num_cursos + 1)}
    for sk_curso, sk_disc, _ in curso_disciplina_pairs:
        disciplinas_por_curso[sk_curso].append(sk_disc)

    # 5. dim_professor
    linhas.append("-- 5. Povoamento dim_professor")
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

    # 6. bridge_grupo_professor (grupos de ensino: a maioria com 1 professor,
    # uma fração com 2 professores em coensino)
    linhas.append("-- 6. Povoamento bridge_grupo_professor")
    num_grupos = 60
    grupos = []  # lista de listas de sk_professor por grupo
    for sk_grupo in range(1, num_grupos + 1):
        if random.random() < 0.22:
            membros = random.sample(range(1, num_professores + 1), 2)
        else:
            membros = [random.randint(1, num_professores)]
        grupos.append(membros)
        for sk_prof in membros:
            linhas.append(
                f"INSERT INTO bridge_grupo_professor (sk_grupo_professor, sk_professor) "
                f"VALUES ({sk_grupo}, {sk_prof});"
            )

    linhas.append("")

    # 7. dim_turma_disciplina
    linhas.append("-- 7. Povoamento dim_turma_disciplina")
    turmas_por_semestre = {sem: [] for sem in SEMESTRES}
    sk_turma = 1
    for sem in SEMESTRES:
        for turno, horario in TURNOS_HORARIOS:
            for _ in range(2):
                linhas.append(
                    f"INSERT INTO dim_turma_disciplina (sk_dim_turma_disciplina, periodo_disciplina, horario, turno) "
                    f"VALUES ({sk_turma}, {esc(sem)}, {esc(horario)}, {esc(turno)});"
                )
                turmas_por_semestre[sem].append((sk_turma, turno))
                sk_turma += 1

    linhas.append("")

    # 8. fato_rendimento_disciplina
    # Grão: uma linha por (data/semestre, curso, turma_disciplina, disciplina,
    # grupo_professor). Os indicadores são calculados a partir de uma
    # simulação interna de desempenho individual, nunca persistida.
    linhas.append("-- 8. Povoamento fato_rendimento_disciplina")
    sk_fato = 1
    fato_inserts = []

    risco_curso = {
        1: 0.24, 2: 0.29, 3: 0.22, 4: 0.26, 5: 0.30, 6: 0.38, 7: 0.41,
        8: 0.18, 9: 0.21, 10: 0.25, 11: 0.19, 12: 0.36, 13: 0.15, 14: 0.17
    }

    for sem in SEMESTRES:
        sk_data = semestre_to_sk_data[sem]
        turmas_sem = turmas_por_semestre[sem]

        for sk_curso in range(1, num_cursos + 1):
            discs_curso = disciplinas_por_curso[sk_curso]
            if not discs_curso:
                continue

            # cada curso oferta, no semestre, um subconjunto de suas disciplinas
            qtd_ofertadas = min(len(discs_curso), random.randint(3, 6))
            discs_ofertadas = random.sample(discs_curso, qtd_ofertadas)

            for sk_disc in discs_ofertadas:
                _, _, _, ch, taxa_rep_disc, prop_falta = DISCIPLINAS[sk_disc - 1]

                # 1 turma na maioria dos casos, 2 turmas (turnos diferentes)
                # quando a disciplina é de alta procura (créditos >= 4)
                qtd_turmas_oferta = 2 if (ch >= 60 and random.random() < 0.35) else 1
                turmas_escolhidas = random.sample(turmas_sem, qtd_turmas_oferta)

                for sk_turma_esc, turno_real in turmas_escolhidas:
                    sk_grupo = random.randint(1, num_grupos)
                    ajuste_turno = 0.10 if turno_real == "Noite" else -0.02
                    ajuste_curso = (risco_curso.get(sk_curso, 0.25) - 0.25) * 0.5
                    ajuste_total = ajuste_turno + ajuste_curso

                    qtd_matriculados = random.randint(18, 48)

                    stats = simular_oferta(
                        taxa_rep_disc=taxa_rep_disc,
                        prop_falta=prop_falta,
                        ch=ch,
                        ajuste_turno=ajuste_total,
                        qtd_matriculados=qtd_matriculados,
                    )
                    f0, f1, f2, f3, f4 = stats["faixas"]

                    fato_inserts.append(
                        "INSERT INTO fato_rendimento_disciplina (sk_fato, sk_dim_data, sk_dim_curso, "
                        "sk_dim_turma_disciplina, sk_dim_disciplina, sk_grupo_professor, qtd_matriculados, "
                        "qtd_aprovacoes_nota, qtd_reprovacoes_nota, qtd_reprovacoes_faltas, menor_nota, "
                        "maior_nota, mediana_notas, media_notas, media_faltas, qtd_nota_0_a_2_9, "
                        "qtd_nota_3_a_6_9, qtd_nota_7_a_7_9, qtd_nota_8_a_8_9, qtd_nota_9_a_10) VALUES ("
                        f"{sk_fato}, {sk_data}, {sk_curso}, {sk_turma_esc}, {sk_disc}, {sk_grupo}, "
                        f"{stats['qtd_matriculados']}, {stats['qtd_aprovacoes_nota']}, "
                        f"{stats['qtd_reprovacoes_nota']}, {stats['qtd_reprovacoes_faltas']}, "
                        f"{stats['menor_nota']:.2f}, {stats['maior_nota']:.2f}, {stats['mediana_notas']:.2f}, "
                        f"{stats['media_notas']:.2f}, {stats['media_faltas']:.2f}, "
                        f"{f0}, {f1}, {f2}, {f3}, {f4});"
                    )
                    sk_fato += 1

    linhas.extend(fato_inserts)
    linhas.append("COMMIT;\n")

    destino = sys.argv[1] if len(sys.argv) > 1 else "dml_povoamento_esquema2.sql"
    with open(destino, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print(
        f"{destino} gerado com sucesso: {num_cursos} cursos, {num_disciplinas} disciplinas, "
        f"{len(curso_disciplina_pairs)} vínculos curso-disciplina, {num_professores} professores, "
        f"{num_grupos} grupos de professores, {sk_turma - 1} turmas, "
        f"{sk_fato - 1} registros na fato_rendimento_disciplina."
    )


if __name__ == "__main__":
    main()
