import random
import signal
import sys


def parse_graph(data):
    lines = data.split(b'\n')
    n = int(lines[0].split()[0])
    adj = [list(map(int, line.split())) for line in lines[1:n + 1]]
    adj += [[] for _ in range(n - len(adj))]
    return n, adj


def is_acyclic_without(n, graph, removed):
    nplus = n + 1
    vertices_to_delete = [False] * nplus
    for vert in removed:
        vertices_to_delete[vert] = True

    in_degrees = [0] * nplus
    for vert in range(1, nplus):
        if vertices_to_delete[vert]:
            continue
        for adj_v in graph[vert - 1]:
            if not vertices_to_delete[adj_v]:
                in_degrees[adj_v] += 1

    stack = []
    for vert in range(1, nplus):
        if not vertices_to_delete[vert] and in_degrees[vert] == 0:
            stack.append(vert)

    visited_count = 0
    while stack:
        curr = stack.pop()
        visited_count += 1
        for adj_v in graph[curr - 1]:
            if vertices_to_delete[adj_v]:
                continue
            in_degrees[adj_v] -= 1
            if in_degrees[adj_v] == 0:
                stack.append(adj_v)

    left_count = n - sum(vertices_to_delete)
    return visited_count == left_count


WHITE = 0
GRAY = 1
BLACK = 2


def find_back_edges(n, graph, vertices_to_delete, order):
    nplus = n + 1
    color = [WHITE] * nplus
    parent = [0] * nplus
    weights = [0] * nplus
    next_vertices = [0] * nplus
    back_edges = []

    def has_unchecked_neighbours(vert):
        return next_vertices[vert] < len(graph[vert - 1])

    def take_next_neighbour(vert):
        adj_vert = graph[vert - 1][next_vertices[vert]]
        next_vertices[vert] += 1
        return adj_vert

    for s in order:
        if color[s] != WHITE or vertices_to_delete[s]:
            continue
        color[s] = GRAY
        stack = [s]
        while stack:
            curr = stack[-1]
            if has_unchecked_neighbours(curr):
                adj_v = take_next_neighbour(curr)
                if vertices_to_delete[adj_v]:
                    continue
                if color[adj_v] == WHITE:
                    color[adj_v] = GRAY
                    parent[adj_v] = curr
                    weights[adj_v] = weights[curr] + 1
                    stack.append(adj_v)
                elif color[adj_v] == GRAY:
                    back_edges.append((curr, adj_v))
            else:
                color[curr] = BLACK
                stack.pop()
    return back_edges, parent, weights


def solve_inner(n, graph, order, should_stop=lambda: False):
    to_delete = [False] * (n + 1)
    back_edges, parent, weights = find_back_edges(n, graph, to_delete, order)
    while len(back_edges) > 0:
        if should_stop():
            return None
        back_edges.sort(key=lambda e: weights[e[1]], reverse=True)
        for u, v in back_edges:
            x = u
            while x != v and not to_delete[x]:
                x = parent[x]
            if not to_delete[x]:
                to_delete[v] = True
        back_edges, parent, weights = find_back_edges(n, graph, to_delete, order)
    return to_delete


def solve(n, graph, should_stop=lambda: False):
    order = list(range(1, n + 1))
    to_delete = solve_inner(n, graph, order)
    clean(n, graph, to_delete, should_stop)
    best = deleted_vertices(n, to_delete)

    while not should_stop():
        random.shuffle(order)
        for neighbours in graph:
            random.shuffle(neighbours)
        to_delete = solve_inner(n, graph, order, should_stop)
        if to_delete is None:
            break
        clean(n, graph, to_delete, should_stop)
        candidate = deleted_vertices(n, to_delete)
        if len(candidate) < len(best):
            best = candidate
    return best


def deleted_vertices(n, to_delete):
    return [v for v in range(1, n + 1) if to_delete[v]]


def clean(n, graph, to_delete, should_stop):
    for vert in range(1, n + 1):
        if not to_delete[vert]:
            continue
        if should_stop():
            break
        to_delete[vert] = False
        if not is_acyclic_without(n, graph, deleted_vertices(n, to_delete)):
            to_delete[vert] = True


def format_answer(answer):
    return ''.join(f'{v}\n' for v in answer)


_stop = False


def _on_sigterm(signum, frame):
    global _stop
    _stop = True


def main():
    signal.signal(signal.SIGTERM, _on_sigterm)
    n, graph = parse_graph(sys.stdin.buffer.read())
    best = solve(n, graph, should_stop=lambda: _stop)
    sys.stdout.write(format_answer(best))
    sys.stdout.flush()


if __name__ == '__main__':
    main()
