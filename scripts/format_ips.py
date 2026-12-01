"""官方聚合段 → v4 全量展开 / v6 每段抽 120 个 /48，洗牌，xy_v4 前置。"""
import ipaddress, random, sys

V6_PER_SEGMENT = 120   # 每条官方 v6 聚合段抽取的 /48 数量

def load_official(path):
    return [ipaddress.ip_network(l.strip(), strict=False)
            for l in open(path) if l.strip() and not l.startswith('#')]

def load_unannounced(path):
    try:
        return [t for t in open(path).read().split() if t and not t.startswith('#')]
    except FileNotFoundError:
        return []          # v6 无 xy_v6 → 返回空（官方已全公告，无需筛选）

def expand_v6(net, n):
    """在聚合段内随机取 n 个 /48（按偏移直接算，不物化全部子网）"""
    count = 1 << (48 - net.prefixlen)
    base = int(net.network_address)
    out = set()
    for _ in range(min(n, count)):
        out.add(str(ipaddress.ip_network(base + (random.randrange(count) << 80))))
    return list(out)

def build(kind):
    official = load_official(f"/tmp/ips-v{kind}")

    # ---- 1. 官方展开 + 洗牌 ----
    expanded = []
    for net in official:
        if kind == 4:
            expanded += [str(s) for s in net.subnets(new_prefix=24)]   # v4 全量展开 /24
        else:
            expanded += expand_v6(net, V6_PER_SEGMENT)                 # v6 每段抽 120 个 /48
    random.shuffle(expanded)

    # ---- 2. xy_v4 未公告段（subnet_of 自动去重，防与官方区重复）----
    kept = set()
    for c in load_unannounced(f"xy_v{kind}"):
        try:
            n = ipaddress.ip_network(c, strict=False)
        except ValueError:
            print(f"⚠ 跳过无效段: {c}"); continue
        if not any(n.subnet_of(o) for o in official):
            kept.add(str(n))
    kept = sorted(kept)
    random.shuffle(kept)

    out = kept + expanded                    # ⭐ xy_v4 前置，防 MaxIps 截断丢失
    open(f"/tmp/ips-v{kind}_final", "w").write("\n".join(out) + "\n")
    print(f"v{kind}: xy前置 {len(kept)} + 官方展开 {len(expanded)} = {len(out)} 行")

build(int(sys.argv[1]))
