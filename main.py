#!/usr/bin/env python3
"""Agent Tool-Integration Audit Replay."""
import argparse, json, sys, subprocess, tempfile; from pathlib import Path; from datetime import datetime, UTC

def main():
  p = argparse.ArgumentParser(description="Audit tool integration via ledger replay"); p.add_argument('--contract', required=True); p.add_argument('--ledger', required=True); p.add_argument('--agent-id'); p.add_argument('--run-ids', nargs='+'); p.add_argument('--time-window'); p.add_argument('--mode', choices=['dry-run','execute-sandbox'], default='dry-run'); p.add_argument('--output', default='audit_report.json')
  a = p.parse_args()
  try:
    l = json.loads(Path(a.ledger).read_text()); c = json.loads(Path(a.contract).read_text())
    if not l or not c: print("Failed to load inputs", file=sys.stderr); return 1
    calls = l.get("tool_calls", l.get("calls", []))
    if a.agent_id or a.run_ids or a.time_window:
      f = []
      for c0 in calls:
        if a.agent_id and c0.get("metadata",{}).get("agent_id") != a.agent_id: continue
        if a.run_ids and c0.get("run_id") not in a.run_ids: continue
        if a.time_window and c0.get("timestamp"):
          try: dt = datetime.fromisoformat(c0["timestamp"].replace("Z","+00:00")); s,e = [datetime.fromisoformat(x.replace("Z","+00:00")) for x in a.time_window.split("/")]
          except: pass
          else:
            if not (s <= dt <= e): continue
        f.append(c0)
      calls = f
    if not calls: print("No calls match filters"); return 1
    tools = c.get("tools") or (c.get("name") and {c["name"]:c}) or {k:v for k,v in c.items() if isinstance(v,dict) and "name" in v}
    r = []; p_cnt = f_cnt = 0
    for c0 in calls:
      n = c0.get("tool_name")
      if n not in tools: r.append({"call_id":c0.get("call_id"),"tool":n,"status":"failed","error":"missing","error_type":"missing_contract"}); f_cnt += 1; continue
      s = tools[n]; req = s.get("parameters",{}).get("required",[]); pr = s.get("parameters",{}).get("properties",{}); errs = [f for f in req if f not in c0.get("arguments", {})]
      for k,v in c0.get("arguments", {}).items():
        if k in pr and (t:=pr[k].get("type")) and not isinstance(v, {"string":str,"integer":int,"number":(int,float),"boolean":bool,"object":dict,"array":list}.get(t, str)): errs.append(f"{k}: expected {t}")
      if errs: r.append({"call_id":c0.get("call_id"),"tool":n,"status":"failed","error":"validation","validation_errors":errs,"error_type":"schema"}); f_cnt += 1
      else: r.append({"call_id":c0.get("call_id"),"tool":n,"status":"passed"}); p_cnt += 1
    rep = {"metadata":{"generated_at":datetime.now(UTC).isoformat(),"total_calls":len(calls),"contract_tools":len(tools),"dry_run":a.mode=='dry-run'},"summary":{"total":len(calls),"passed":p_cnt,"failed":f_cnt,"violations":f_cnt},"results":r}
    if a.mode == 'execute-sandbox':
      rp = Path('../create-a-tool-call-sandbox-replayer-for/main.py')
      if rp.exists():
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp: json.dump({"calls":calls,"contract":c}, tmp); tp = tmp.name
        ro = tempfile.mktemp(suffix='.json'); rs = subprocess.run(['python3', str(rp), '--trace', tp, '--report', ro], capture_output=True, text=True)
        if rs.returncode == 0 and Path(ro).exists():
          with open(ro) as f: rep = json.load(f); rep["audit_metadata"] = {"audit_mode":"execute-sandbox","generated_at":datetime.now(UTC).isoformat()}
        else: print("[WARN] Sandbox failed; using validation", file=sys.stderr)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True); Path(a.output).write_text(json.dumps(rep, indent=2))
    s = rep.get('summary', {}); print(f"✓ Report: {a.output} ({s.get('passed',0)}/{s.get('total',0)} passed)")
    return 0 if s.get('failed',0)==0 else 1
  except Exception as e: print(f"✗ Error: {e}", file=sys.stderr); return 2

if __name__ == "__main__": sys.exit(main())