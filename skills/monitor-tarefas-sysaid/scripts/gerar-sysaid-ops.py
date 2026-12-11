#!/usr/bin/env python3
"""Gerador determinístico (Script-First) para operações rápidas no SYSAID REST API v1
e sincronização em chunks <= 1,1 KB na planilha MonitorDeTarefas.

Subcomandos:
  list-js      Gera snippet JS pronto para listar chamados recentes no SYSAID (< 0,5s).
  exec-js      Gera snippet JS pronto com epoch ms pré-calculados para POST /activity
               + PUT /sr/{id} + GET /sr/{id} em 1 único evaluate_script (~2s).
  sync-sheets  Gera chunks JSON <= 1,1 KB para atualizar MonitorDeTarefas em paralelo.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

TZ_SP = timezone(timedelta(hours=-3))

SYSAID_USER_ID_DEFAULT = 25422

STATUS_NAME_TO_ID = {
    "Agendado": 100,
    "Aguardando Aprovação": 101,
    "Aguardando Fornecedor": 102,
    "Aguardando Solicitante": 103,
    "Aprovado": 104,
    "Cancelado": 105,
    "Cancelado pelo Solicitante": 106,
    "Em Análise": 107,
    "Em Atendimento": 108,
    "Em Atendimento pelo Fornecedor": 109,
    "Em Validação pelo Solicitante": 110,
    "Encaminhado": 111,
    "Encerrado": 112,
    "Encerrado pelo Solicitante": 113,
    "Pendente": 115,
    " Pendente": 115,
    "Reaberto pelo Solicitante": 116,
    " Reaberto pelo Solicitante": 116,
    "Reprovado": 117,
    "Resposta do Solicitante": 118,
    "Aguardando Validação": 121,
}

SHEETS_STATUS_NORMALIZATION = {
    "Pendente": " Pendente",
    "Reaberto pelo Solicitante": " Reaberto pelo Solicitante",
}


def parse_dt_to_epoch_ms(value: str) -> int:
    s = value.strip()
    for fmt in (
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %H:%M",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y %H:%M",
        "%Y-%m-%dT%H:%M:%S",
    ):
        try:
            dt = datetime.strptime(s, fmt).replace(tzinfo=TZ_SP)
            return int(dt.timestamp() * 1000)
        except ValueError:
            continue
    # ISO com offset explícito (ex.: 2026-12-09T08:00:00-03:00)
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ_SP)
        return int(dt.timestamp() * 1000)
    except ValueError as exc:
        raise ValueError(f"Data/hora inválida: {value!r}") from exc


def normalize_sysaid_caption_to_sheets(value: str | None) -> str:
    if not value:
        return ""
    s = value.strip()
    if not s:
        return ""
    for fmt in ("%d-%m-%Y %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(s, fmt).strftime("%d/%m/%Y %H:%M:%S")
        except ValueError:
            continue
    raise ValueError(f"Formato de data SYSAID não reconhecido: {value!r}")


def resolve_status_id(status: int | str | None) -> int | None:
    if status is None or status == "":
        return None
    if isinstance(status, int):
        return status
    s = str(status).strip()
    if s.isdigit():
        return int(s)
    if s in STATUS_NAME_TO_ID:
        return STATUS_NAME_TO_ID[s]
    raise ValueError(f"Status SYSAID desconhecido: {status!r}")


def cmd_list_js(args: argparse.Namespace) -> int:
    user_id = int(args.user_id)
    limit = int(args.limit)
    js = (
        "async () => {"
        f"const r=await fetch('/api/v1/sr?responsibility={user_id}&limit={limit}"
        "&fields=title,status,insert_time,update_time,close_time,due_date,description',{credentials:'include'});"
        "if(!r.ok)return{ok:false,status:r.status};"
        "const list=await r.json();"
        "return{ok:true,items:list.map(sr=>{"
        "const m=Object.fromEntries((sr.info||[]).map(x=>[x.key,x]));"
        "return{id:sr.id,title:m.title?.valueCaption||m.title?.value||'',"
        "statusId:m.status?.value,status:(m.status?.valueCaption||'').trim(),"
        "insert_time:m.insert_time?.valueCaption||'',update_time:m.update_time?.valueCaption||'',"
        "close_time:m.close_time?.valueCaption||'',due_date:m.due_date?.valueCaption||'',"
        "description:(m.description?.value||'').slice(0,400)};})};"
        "}"
    )
    if args.out:
        Path(args.out).write_text(js, encoding="utf-8")
        print(json.dumps({"out": args.out, "bytes": len(js.encode("utf-8"))}, ensure_ascii=False))
    else:
        print(js)
    return 0


def build_ticket_cfg(item: dict) -> dict:
    sr_id = str(item["sr_id"]).strip()
    user_id = int(item.get("user_id", SYSAID_USER_ID_DEFAULT))
    status_id = resolve_status_id(item.get("status"))
    solution = item.get("solution")

    acts_payload: list[dict] = []
    for a in item.get("atividades", []):
        from_ms = parse_dt_to_epoch_ms(a["ini"])
        to_ms = parse_dt_to_epoch_ms(a["fim"])
        if to_ms <= from_ms:
            raise ValueError(f"Atividade com fim <= início no chamado {sr_id}: {a!r}")
        acts_payload.append(
            {
                "userId": user_id,
                "fromTime": from_ms,
                "toTime": to_ms,
                "description": a["descricao"].strip(),
            }
        )

    put_info: list[dict] = []
    if status_id is not None:
        put_info.append({"key": "status", "value": str(status_id)})
    if solution is not None:
        put_info.append({"key": "solution", "value": str(solution)})

    return {
        "srId": sr_id,
        "activities": acts_payload,
        "putBody": {"id": sr_id, "info": put_info} if put_info else None,
        "_meta": {
            "sr_id": sr_id,
            "activities_count": len(acts_payload),
            "status_id": status_id,
            "has_solution": solution is not None,
        },
    }


def cmd_exec_js(args: argparse.Namespace) -> int:
    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    spec = json.loads(raw)

    # Aceita tanto 1 chamado ({sr_id, ...}) quanto lote ({tickets: [{sr_id, ...}, ...]})
    # para executar múltiplos chamados em 1 único evaluate_script (evita prompts concorrentes).
    raw_items = spec["tickets"] if isinstance(spec.get("tickets"), list) else [spec]
    if not raw_items:
        raise ValueError("Lista 'tickets' não pode estar vazia.")

    built = [build_ticket_cfg(item) for item in raw_items]
    metas = [b.pop("_meta") for b in built]
    cfg_json = json.dumps(built, ensure_ascii=False)

    js = (
        f"async () => {{"
        f"const tickets={cfg_json};"
        "const tAll=performance.now();const results=[];"
        "for(const cfg of tickets){"
        "const t0=performance.now();const actResults=[];let failed=null;"
        "for(const a of cfg.activities){"
        "const r=await fetch(`/api/v1/sr/${cfg.srId}/activity`,{method:'POST',credentials:'include',"
        "headers:{'Content-Type':'application/json'},body:JSON.stringify(a)});"
        "const txt=await r.text();actResults.push({status:r.status,ok:r.ok,body:txt.slice(0,120)});"
        "if(!r.ok){failed={ok:false,srId:cfg.srId,step:'activity',actResults};break;}"
        "}"
        "if(failed){results.push(failed);continue;}"
        "let putStatus=null;"
        "if(cfg.putBody){"
        "const pr=await fetch(`/api/v1/sr/${cfg.srId}`,{method:'PUT',credentials:'include',"
        "headers:{'Content-Type':'application/json'},body:JSON.stringify(cfg.putBody)});"
        "putStatus=pr.status;"
        "if(!pr.ok){results.push({ok:false,srId:cfg.srId,step:'put',putStatus,body:(await pr.text()).slice(0,200),actResults});continue;}"
        "}"
        "const gr=await fetch(`/api/v1/sr/${cfg.srId}`,{credentials:'include'});"
        "const sr=await gr.json();"
        "const m=Object.fromEntries((sr.info||[]).map(x=>[x.key,x]));"
        "results.push({ok:true,elapsedMs:Math.round(performance.now()-t0),actResults,putStatus,"
        "final:{id:sr.id,statusId:m.status?.value,status:(m.status?.valueCaption||'').trim(),"
        "insert_time:m.insert_time?.valueCaption||'',update_time:m.update_time?.valueCaption||'',"
        "close_time:m.close_time?.valueCaption||'',due_date:m.due_date?.valueCaption||'',"
        "solutionLen:(m.solution?.value||'').length}});"
        "}"
        "return{ok:results.every(x=>x.ok),totalElapsedMs:Math.round(performance.now()-tAll),results};"
        "}"
    )

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(js, encoding="utf-8")
        print(
            json.dumps(
                {
                    "out": str(out_path),
                    "tickets_count": len(metas),
                    "tickets": metas,
                    "bytes": len(js.encode("utf-8")),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(js)
    return 0


def cmd_sync_sheets(args: argparse.Namespace) -> int:
    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    spec = json.loads(raw)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    items = spec.get("updates", [])
    if not items:
        raise ValueError("Lista 'updates' não pode estar vazia.")

    chunk_files: list[str] = []
    for idx, item in enumerate(items, start=1):
        sr_id = int(item["sr_id"])
        t_row = int(item["tarefa_row"])
        dt_sol = normalize_sysaid_caption_to_sheets(item.get("insert_time"))
        dt_mod = normalize_sysaid_caption_to_sheets(item.get("update_time"))
        dt_enc = normalize_sysaid_caption_to_sheets(item.get("close_time"))
        dt_sla = normalize_sysaid_caption_to_sheets(item.get("due_date"))
        raw_status = str(item["status"]).strip()
        sheets_status = SHEETS_STATUS_NORMALIZATION.get(raw_status, raw_status)

        ops: list[dict] = [
            {
                "op": "write",
                "range": f"Tarefas!B{t_row}:F{t_row}",
                "data": [[sr_id, dt_sol, dt_mod, dt_enc, dt_sla]],
            },
            {
                "op": "write",
                "range": f"Tarefas!H{t_row}:H{t_row}",
                "data": [[sheets_status]],
            },
        ]

        a_start = item.get("atividades_start_row")
        a_end = item.get("atividades_end_row")
        if a_start is not None and a_end is not None:
            a_start_i = int(a_start)
            a_end_i = int(a_end)
            if a_end_i < a_start_i:
                raise ValueError(f"Range de atividades inválido: {a_start_i}..{a_end_i}")
            ops.append(
                {
                    "op": "write",
                    "range": f"Atividades!B{a_start_i}:B{a_end_i}",
                    "data": [[sr_id] for _ in range(a_start_i, a_end_i + 1)],
                }
            )

        out_path = out_dir / f"sync_sheets_{idx:02d}.json"
        out_path.write_text(json.dumps(ops, ensure_ascii=False), encoding="utf-8")
        chunk_files.append(str(out_path))

    print(json.dumps({"sync_chunks": chunk_files}, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gerador Script-First para SYSAID REST API v1 e sync em chunks MonitorDeTarefas."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list-js", help="Gera snippet JS para listar chamados recentes no SYSAID.")
    p_list.add_argument("--user-id", type=int, default=SYSAID_USER_ID_DEFAULT)
    p_list.add_argument("--limit", type=int, default=10)
    p_list.add_argument("--out", "-o", help="Arquivo .js de saída (opcional; default stdout).")
    p_list.set_defaults(func=cmd_list_js)

    p_exec = sub.add_parser("exec-js", help="Gera snippet JS pronto para POST /activity + PUT /sr + GET /sr.")
    p_exec.add_argument("--input", "-i", help="Arquivo JSON de entrada (se omitido, lê stdin).")
    p_exec.add_argument("--out", "-o", help="Arquivo .js de saída (opcional; default stdout).")
    p_exec.set_defaults(func=cmd_exec_js)

    p_sync = sub.add_parser("sync-sheets", help="Gera chunks <= 1.1KB para sincronizar MonitorDeTarefas.")
    p_sync.add_argument("--input", "-i", help="Arquivo JSON de entrada (se omitido, lê stdin).")
    p_sync.add_argument("--out-dir", "-o", required=True, help="Diretório de saída dos chunks.")
    p_sync.set_defaults(func=cmd_sync_sheets)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
