from app.models import Grade, Materia, Professor, Disponibilidade, AulaAlocada
from app import db
import random

# Constantes baseadas nas regras de negócio (Corrigidas)
DIAS_SEMANA = ['Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira']
HORARIOS_AULA = ['19:00', '20:00', '21:00', '22:00']

def gerar_grade_automatica(grade_id):
    """
    Algoritmo heurístico para tentar gerar uma grade horária automática.
    Implementa balanceamento de carga, priorizando professores com menos aulas alocadas.
    """
    grade = Grade.query.get(grade_id)
    if not grade:
        return False, "Grade não encontrada."

    # 1. Limpa as aulas existentes da grade
    AulaAlocada.query.filter_by(grade_id=grade.id).delete()
    db.session.commit()

    # 2. Coleta dados e prepara estruturas
    todos_professores = Professor.query.all()
    disponibilidades = {p.id: {(d.dia_semana, d.horario) for d in p.disponibilidades} for p in todos_professores}
    competencias = {p.id: {m.id for m in p.materias} for p in todos_professores}
    materias_map = {m.id: m for m in Materia.query.all()}
    
    # 3. Monta a lista de "demanda" de aulas
    demanda_aulas = []
    for materia in Materia.query.all():
        for _ in range(materia.demanda_semanal):
            demanda_aulas.append(materia.id)
    
    random.shuffle(demanda_aulas)

    # 4. Prepara estruturas de controle de estado da grade
    slots_ocupados = set() # Guarda tuplas (dia, horario) já usadas
    aulas_alocadas_prof = {prof.id: set() for prof in todos_professores} # Guarda slots (dia, horario) de cada professor
    
    aulas_para_salvar = []
    aulas_nao_alocadas = []

    # 5. Tenta alocar cada aula da demanda
    for materia_id_requerida in demanda_aulas:
        materia_requerida = materias_map.get(materia_id_requerida)
        if not materia_requerida:
            continue

        alocada = False
        
        professores_aptos = [p for p in todos_professores if materia_requerida.id in competencias[p.id]]
        
        # --- MELHORIA DE BALANCEAMENTO DE CARGA ---
        professores_aptos.sort(key=lambda p: len(aulas_alocadas_prof[p.id]))

        slots_potenciais = []
        for prof in professores_aptos:
            for dia, horario in disponibilidades.get(prof.id, set()):
                if (dia, horario) not in slots_ocupados and (dia, horario) not in aulas_alocadas_prof[prof.id]:
                    slots_potenciais.append({'dia': dia, 'horario': horario, 'professor': prof})
        
        slots_potenciais.sort(key=lambda s: HORARIOS_AULA.index(s['horario']))

        for slot in slots_potenciais:
            professor = slot['professor']
            slot_chave = (slot['dia'], slot['horario'])

            nova_aula = AulaAlocada(
                grade_id=grade.id,
                professor_id=professor.id,
                materia_id=materia_requerida.id,
                dia_semana=slot['dia'],
                horario=slot['horario']
            )
            aulas_para_salvar.append(nova_aula)
            
            slots_ocupados.add(slot_chave)
            aulas_alocadas_prof[professor.id].add(slot_chave)
            
            alocada = True
            break 

        if not alocada:
            aulas_nao_alocadas.append(materia_requerida.nome)

    # 6. Salva os resultados no banco de dados
    if aulas_para_salvar:
        db.session.bulk_save_objects(aulas_para_salvar)
        db.session.commit()
    
    # 7. Prepara a mensagem de feedback
    total_alocadas = len(aulas_para_salvar)
    total_demandadas = len(demanda_aulas)
    mensagem = f"Grade gerada com {total_alocadas} de {total_demandadas} aulas possíveis alocadas."
    
    if aulas_nao_alocadas:
        aulas_faltantes = sorted(list(set(aulas_nao_alocadas)))
        mensagem += f" Não foi possível alocar: {', '.join(aulas_faltantes)}."
        return True, mensagem

    return True, mensagem