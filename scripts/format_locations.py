"""官方 locations 校验 + 规整为紧凑单行 JSON（与仓库现有格式一致）。"""
import json, sys

raw = json.load(open(sys.argv[1], encoding="utf-8"))
if not isinstance(raw, list):
    print("❌ 官方 locations 不是数组", file=sys.stderr); sys.exit(1)

out = [{"iata": r["iata"], "lat": r.get("lat", 0.0), "lon": r.get("lon", 0.0),
        "cca2": r.get("cca2", ""), "region": r.get("region", ""), "city": r.get("city", "")}
       for r in raw if r.get("iata")]

open(sys.argv[2], "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print(f"规整 {len(out)} 条（预期 ~290）")
