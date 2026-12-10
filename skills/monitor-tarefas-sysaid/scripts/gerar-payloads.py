#!/usr/bin/env python3
"""Gera payloads otimizados para MonitorDeTarefas (gsheets) e Microsoft Teams Web.

Fatia automaticamente a escrita no Google Sheets em chunks pequenos (<= ~1,1 KB
cada, 1 tarefa ou até 2 atividades por arquivo) para execução paralela sem
estourar MTU / TLS handshake timeout no WSL2, além de gerar o HTML do Teams.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path

SHEET_ID_TAREFAS = 2001604392
SHEET_ID_ATIVIDADES = 1956109376

VALID_PROJETOS = {
    "GLPI - APROJ",
    "GLPI - Central de Ajuda Harpya",
    "GLPI - Servicedesk",
    "GLPI - STA",
    "Harpya",
    "Portal INCQS - Projeto/Sustentação",
}

STATUS_NORMALIZATION = {
    "Pendente": " Pendente",
    "Reaberto pelo Solicitante": " Reaberto pelo Solicitante",
}

VALID_STATUS = {
    "Agendado",
    "Aguardando Aprovação",
    "Aguardando Fornecedor",
    "Aguardando Solicitante",
    "Aprovado",
    "Cancelado",
    "Cancelado pelo Solicitante",
    "Em Análise",
    "Em Atendimento",
    "Em Atendimento pelo Fornecedor",
    "Em Validação pelo Solicitante",
    "Encaminhado",
    "Encerrado",
    "Encerrado pelo Solicitante",
    " Pendente",
    " Reaberto pelo Solicitante",
    "Reprovado",
    "Resposta do Solicitante",
}

VALID_SERVICOS = {
    "Analisar Sistema (Funcional e/ou Não funcional)",
    "Analisar, Criar e/ou Alterar Código/Scripts",
    "Analisar, Criar e/ou Atualizar Documentação",
    "Analisar, Tratar e/ou Extrair Dados",
    "Apoiar Equipe ou Fornecedor",
    "Atualizar Ambientes/Versionamento",
    "Participar de Reunião Técnica",
    "Realizar Atualização Tecnológica",
    "Realizar Pesquisas e/ou Estudo de Viabilidade",
    "Realizar Testes em Sistemas",
    "Criar/Atualizar/Remover Funcionalidade em Sistema",
}

HOLIDAYS_2026 = {
    "01/01/2026": "Ano Novo",
    "20/01/2026": "Dia de São Sebastião",
    "16/02/2026": "Carnaval (ponto facultativo)",
    "17/02/2026": "Carnaval (feriado estadual)",
    "18/02/2026": "Quarta-feira de Cinzas (ponto facultativo)",
    "03/04/2026": "Sexta-Feira Santa",
    "20/04/2026": "Ponto facultativo",
    "21/04/2026": "Tiradentes",
    "23/04/2026": "Dia de São Jorge",
    "01/05/2026": "Dia do Trabalho",
    "04/06/2026": "Corpus Christi",
    "07/09/2026": "Independência do Brasil",
    "12/10/2026": "Nossa Senhora Aparecida",
    "02/11/2026": "Finados",
    "15/11/2026": "Proclamação da República",
    "20/11/2026": "Dia da Consciência Negra",
    "24/12/2026": "Véspera de Natal",
    "25/12/2026": "Natal",
}

PROJETO_TEAMS_LABEL = {
    "GLPI - Servicedesk": "GLPI ServiceDesk",
    "GLPI - Central de Ajuda Harpya": "GLPI Ajuda Harpya",
}


def parse_dt(value: str) -> datetime:
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Data/hora inválida (use DD/MM/AAAA HH:MM[:SS]): {value!r}")


def format_dt(dt: datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M:%S")


def validate_activity_slot(date_str: str, ini_dt: datetime, fim_dt: datetime) -> None:
    if fim_dt <= ini_dt:
        raise ValueError(f"Horário final <= inicial em {date_str}: {ini_dt} -> {fim_dt}")
    if ini_dt.minute != 0 or ini_dt.second != 0 or fim_dt.minute != 0 or fim_dt.second != 0:
        raise ValueError(f"Horas devem ser redondas (sem minutos): {ini_dt} -> {fim_dt}")
    if ini_dt.hour < 8 or fim_dt.hour > 17:
        raise ValueError(f"Horário fora da jornada 08:00-17:00: {ini_dt} -> {fim_dt}")
    if ini_dt.hour < 13 and fim_dt.hour > 12:
        raise ValueError(f"Atividade cruza horário de almoço (12:00-13:00): {ini_dt} -> {fim_dt}")
    if ini_dt.weekday() >= 5:
        raise ValueError(f"Atividade cai em fim de semana: {date_str}")
    if date_str in HOLIDAYS_2026:
        raise ValueError(f"Atividade cai em feriado ({HOLIDAYS_2026[date_str]}): {date_str}")


def build_teams_html(projeto: str, tarefas: list[dict]) -> str:
    proj_label = html.escape(PROJETO_TEAMS_LABEL.get(projeto, projeto))
    if len(tarefas) == 1:
        intro = f"<p>Favor criar o <strong>chamado/tarefa</strong> abaixo para {proj_label}:</p>"
    else:
        intro = f"<p>Favor criar os <strong>chamados/tarefas</strong> abaixo para {proj_label}:</p>"

    blocks = [intro]
    for idx, t in enumerate(tarefas, start=1):
        servico = html.escape(t["servico_atividade"])
        titulo = html.escape(t["titulo"])
        desc = html.escape(t["descricao"])
        blocks.append(
            "<p><br></p>"
            f"<p><strong>Tarefa {idx:02d}</strong><br>"
            f"<strong>Serviço/Atividade:</strong> {servico}<br>"
            f"<strong>Título:</strong> {titulo}<br>"
            f"<strong>Descrição detalhada:</strong> {desc}</p>"
        )
    return "\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera payloads JSON para gsheets (raw-batch, batch, verify) e HTML do Teams."
    )
    parser.add_argument("--input", "-i", help="Arquivo JSON de entrada (se omitido, lê stdin).")
    parser.add_argument("--out-dir", "-o", required=True, help="Diretório de saída dos payloads.")
    args = parser.parse_args()

    raw_input = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    spec = json.loads(raw_input)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    last_tarefa_row = int(spec["last_tarefa_row"])
    last_tarefa_id = int(spec["last_tarefa_id"])
    next_sysaid_prov = int(spec["next_sysaid_prov"])
    last_atividade_row = int(spec["last_atividade_row"])
    last_atividade_id = int(spec["last_atividade_id"])

    default_projeto = spec["projeto"]
    if default_projeto not in VALID_PROJETOS:
        raise ValueError(f"Projeto inválido: {default_projeto!r}")

    default_status = STATUS_NORMALIZATION.get(spec["status"], spec["status"])
    if default_status not in VALID_STATUS:
        raise ValueError(f"Status inválido: {default_status!r}")

    default_servico = spec["servico_atividade"]
    if default_servico not in VALID_SERVICOS:
        raise ValueError(f"Serviço/Atividade inválido: {default_servico!r}")

    tarefas_in = spec["tarefas"]
    if not tarefas_in:
        raise ValueError("Lista 'tarefas' não pode estar vazia.")

    tarefas_am_rows: list[list] = []
    tarefas_p_rows: list[list] = []
    atividades_rows: list[list] = []
    teams_tarefas: list[dict] = []

    cur_tarefa_id = last_tarefa_id
    cur_sysaid = next_sysaid_prov
    cur_ativ_id = last_atividade_id

    for t in tarefas_in:
        cur_tarefa_id += 1
        sysaid_val = int(t.get("id_sysaid", cur_sysaid))
        if "id_sysaid" not in t:
            cur_sysaid += 1

        projeto = t.get("projeto", default_projeto)
        status = STATUS_NORMALIZATION.get(t.get("status", default_status), t.get("status", default_status))
        servico = t.get("servico_atividade", default_servico)

        if projeto not in VALID_PROJETOS:
            raise ValueError(f"Projeto inválido na tarefa: {projeto!r}")
        if status not in VALID_STATUS:
            raise ValueError(f"Status inválido na tarefa: {status!r}")
        if servico not in VALID_SERVICOS:
            raise ValueError(f"Serviço/Atividade inválido na tarefa: {servico!r}")

        p_ini = format_dt(parse_dt(t["periodo_ini"]))
        p_fim = format_dt(parse_dt(t["periodo_fim"]))

        dt_sol = t.get("dt_solicitacao", "")
        dt_mod = t.get("dt_modificacao", "")
        dt_enc = t.get("dt_encerramento", "")
        dt_sla = t.get("dt_prazo_sla", "")

        tarefas_am_rows.append(
            [
                cur_tarefa_id,
                sysaid_val,
                dt_sol,
                dt_mod,
                dt_enc,
                dt_sla,
                projeto,
                status,
                servico,
                t["titulo"].strip(),
                t["descricao"].strip(),
                p_ini,
                p_fim,
            ]
        )
        tarefas_p_rows.append(["Sim"])
        teams_tarefas.append(
            {
                "id_sysaid": sysaid_val,
                "servico_atividade": servico,
                "titulo": t["titulo"].strip(),
                "descricao": t["descricao"].strip(),
            }
        )

        for a in t["atividades"]:
            cur_ativ_id += 1
            ini_dt = parse_dt(a["ini"])
            fim_dt = parse_dt(a["fim"])
            date_str = a.get("data", ini_dt.strftime("%d/%m/%Y"))
            validate_activity_slot(date_str, ini_dt, fim_dt)
            atividades_rows.append(
                [
                    cur_ativ_id,
                    sysaid_val,
                    date_str,
                    a["descricao"].strip(),
                    format_dt(ini_dt),
                    format_dt(fim_dt),
                ]
            )

    n_tarefas = len(tarefas_am_rows)
    n_ativ = len(atividades_rows)
    first_t_row = last_tarefa_row + 1
    last_new_t_row = last_tarefa_row + n_tarefas
    first_a_row = last_atividade_row + 1
    last_new_a_row = last_atividade_row + n_ativ

    raw_batch_prepare = {
        "requests": [
            {
                "copyPaste": {
                    "source": {
                        "sheetId": SHEET_ID_TAREFAS,
                        "startRowIndex": last_tarefa_row - 1,
                        "endRowIndex": last_tarefa_row,
                        "startColumnIndex": 0,
                        "endColumnIndex": 18,
                    },
                    "destination": {
                        "sheetId": SHEET_ID_TAREFAS,
                        "startRowIndex": last_tarefa_row,
                        "endRowIndex": last_tarefa_row + n_tarefas,
                        "startColumnIndex": 0,
                        "endColumnIndex": 18,
                    },
                    "pasteType": "PASTE_NORMAL",
                }
            },
            {
                "copyPaste": {
                    "source": {
                        "sheetId": SHEET_ID_ATIVIDADES,
                        "startRowIndex": last_atividade_row - 1,
                        "endRowIndex": last_atividade_row,
                        "startColumnIndex": 0,
                        "endColumnIndex": 6,
                    },
                    "destination": {
                        "sheetId": SHEET_ID_ATIVIDADES,
                        "startRowIndex": last_atividade_row,
                        "endRowIndex": last_atividade_row + n_ativ,
                        "startColumnIndex": 0,
                        "endColumnIndex": 6,
                    },
                    "pasteType": "PASTE_FORMAT",
                }
            },
        ]
    }

    # Fatia automaticamente a escrita em chunks pequenos (<= ~1.1 KB por arquivo)
    # para evitar TLS handshake timeout / MTU blackhole em POSTs grandes no WSL2.
    write_chunk_files: list[str] = []
    chunk_idx = 0

    def emit_chunk(ops: list[dict]) -> None:
        nonlocal chunk_idx
        chunk_idx += 1
        fname = out_dir / f"batch_write_{chunk_idx:02d}.json"
        fname.write_text(json.dumps(ops, ensure_ascii=False), encoding="utf-8")
        write_chunk_files.append(str(fname))

    # 1 tarefa por chunk (A:M + P)
    for idx, (t_row, p_row) in enumerate(zip(tarefas_am_rows, tarefas_p_rows)):
        row_num = first_t_row + idx
        emit_chunk(
            [
                {"op": "write", "range": f"Tarefas!A{row_num}:M{row_num}", "data": [t_row]},
                {"op": "write", "range": f"Tarefas!P{row_num}:P{row_num}", "data": [p_row]},
            ]
        )

    # Atividades em grupos de ate 2 linhas por chunk (~600 bytes cada)
    for start in range(0, n_ativ, 2):
        end = min(start + 2, n_ativ)
        r_start = first_a_row + start
        r_end = first_a_row + end - 1
        emit_chunk(
            [
                {
                    "op": "write",
                    "range": f"Atividades!A{r_start}:F{r_end}",
                    "data": atividades_rows[start:end],
                }
            ]
        )

    batch_verify = [
        {"op": "read", "range": f"Tarefas!A{first_t_row}:R{last_new_t_row}"},
        {"op": "read", "range": f"Atividades!A{first_a_row}:F{last_new_a_row}"},
    ]

    teams_html = build_teams_html(default_projeto, teams_tarefas)

    (out_dir / "raw_batch_prepare.json").write_text(
        json.dumps(raw_batch_prepare, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "batch_verify.json").write_text(
        json.dumps(batch_verify, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "teams_body.html").write_text(teams_html, encoding="utf-8")

    summary = {
        "tarefas_range": f"Tarefas!A{first_t_row}:R{last_new_t_row}",
        "atividades_range": f"Atividades!A{first_a_row}:F{last_new_a_row}",
        "tarefas_count": n_tarefas,
        "atividades_count": n_ativ,
        "ids_sysaid": [t["id_sysaid"] for t in teams_tarefas],
        "raw_batch_prepare": str(out_dir / "raw_batch_prepare.json"),
        "write_chunks": write_chunk_files,
        "batch_verify": str(out_dir / "batch_verify.json"),
        "teams_body_html": str(out_dir / "teams_body.html"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
