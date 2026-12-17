import os

# Futoshiki solver: bitmask domains, queue propagation, MRV branching.
# Domain of a cell is an int whose bit v (1..N) is set iff v is still possible.

PEERS = {}
UNITS = {}
POP = [bin(i).count("1") for i in range(512)]


def build_tables(n):
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            base = r * n
            for cc in range(n):
                if cc != c:
                    ps.append(base + cc)
            for rr in range(n):
                if rr != r:
                    ps.append(rr * n + c)
            peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(range(r * n, r * n + n)))
    for c in range(n):
        units.append(tuple(rr * n + c for rr in range(n)))
    PEERS[n] = peers
    UNITS[n] = units
    return peers, units


def propagate(dom, stack, peers, units, smaller, greater, m):
    """Shrink domains in place to a fixed point. False on contradiction.

    Rules applied, driven by a stack of cells whose domain just shrank:
    - a singleton value leaves every row/column peer;
    - for a < b: b keeps only values above min(a), a only values below max(b);
    - hidden singles: a value that fits in one cell of a row/column goes there.
    """
    inq = bytearray(m)
    for i in stack:
        inq[i] = 1
    while True:
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        nd = pd ^ d
                        if nd == 0:
                            return False
                        dom[p] = nd
                        if not inq[p]:
                            inq[p] = 1
                            stack.append(p)
            gt = greater[i]
            if gt:
                # neighbours above i must exceed min(i)
                keep = ~((1 << ((d & -d).bit_length())) - 1)
                for g in gt:
                    gd = dom[g]
                    nd = gd & keep
                    if nd != gd:
                        if nd == 0:
                            return False
                        dom[g] = nd
                        if not inq[g]:
                            inq[g] = 1
                            stack.append(g)
            sm = smaller[i]
            if sm:
                # neighbours below i must stay under max(i)
                keep = (1 << (d.bit_length() - 1)) - 1
                for s in sm:
                    sd = dom[s]
                    nd = sd & keep
                    if nd != sd:
                        if nd == 0:
                            return False
                        dom[s] = nd
                        if not inq[s]:
                            inq[s] = 1
                            stack.append(s)
        # Hidden singles and naked pairs scan.
        forced = None
        for unit in units:
            once = 0
            twice = 0
            pair_masks = []
            dup_masks = []
            for i in unit:
                d = dom[i]
                twice |= once & d
                once |= d
                if 2 == POP[d]:
                    if d in pair_masks:
                        if d not in dup_masks:
                            dup_masks.append(d)
                    else:
                        pair_masks.append(d)
            hidden = once & ~twice
            if hidden:
                for i in unit:
                    d = dom[i]
                    h = d & hidden
                    if h and h != d:
                        if forced is None:
                            forced = []
                        forced.append((i, h))
            for pm in dup_masks:
                for i in unit:
                    d = dom[i]
                    if d != pm and d & pm:
                        if forced is None:
                            forced = []
                        forced.append((i, d & ~pm))
        if not forced:
            return True
        for i, h in forced:
            d = dom[i]
            nh = d & h
            if nh == 0:
                return False
            if d != nh:
                dom[i] = nh
                if not inq[i]:
                    inq[i] = 1
                    stack.append(i)


def search(dom, peers, units, smaller, greater, m, degree):
    # Branch on the open cell with fewest values (ties: most inequalities).
    best = -1
    best_key = 99
    for i in range(m):
        d = dom[i]
        if d & (d - 1):
            key = (POP[d] << 4) - degree[i]
            if key < best_key:
                best_key = key
                best = i
                if key <= 32 - 8:
                    pass
    if best < 0:
        return dom
    # Largest value first: it is the most constrained by inequalities
    # pointing up from this cell, so wrong guesses fail sooner.
    d = dom[best]
    while d:
        bit = 1 << (d.bit_length() - 1)
        d ^= bit
        child = dom[:]
        child[best] = bit
        if propagate(child, [best], peers, units, smaller, greater, m):
            got = search(child, peers, units, smaller, greater, m, degree)
            if got is not None:
                return got
    return None


def solve_one(n, givens, ineqs):
    m = n * n
    peers = PEERS.get(n)
    if peers is None:
        peers, units = build_tables(n)
    else:
        units = UNITS[n]
    full = (1 << (n + 1)) - 2
    dom = [full] * m
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << v
    smaller = [[] for _ in range(m)]
    greater = [[] for _ in range(m)]
    degree = [0] * m
    for a, b in ineqs:
        greater[a].append(b)
        smaller[b].append(a)
        degree[a] += 1
        degree[b] += 1
    smaller = [tuple(x) for x in smaller]
    greater = [tuple(x) for x in greater]
    if not propagate(dom, list(range(m)), peers, units, smaller, greater, m):
        return dom
    got = search(dom, peers, units, smaller, greater, m, degree)
    return got if got is not None else dom


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    name = names[0]
    for cand in names:
        if cand.endswith(".in"):
            name = cand
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    pos = 0
    total = nums[pos]
    pos += 1
    lines = []
    for _ in range(total):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        givens = nums[pos:pos + m]
        pos += m
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, ineqs)
        vals = [str(d.bit_length() - 1) for d in dom]
        for r in range(n):
            lines.append(" ".join(vals[r * n:(r + 1) * n]))
    stem = name.rsplit(".", 1)[0] if "." in name else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(lines))
        fh.write("\n")


if __name__ == "__main__":
    main()
