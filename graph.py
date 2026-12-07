import sys

class Graph:
    def __init__(self):
        self.successors = {}
        self.predecessors = {}

    def add_node(self, node):
        self.successors.setdefault(node, set())
        self.predecessors.setdefault(node, set())

    def add_edge(self, begin, end):
        self.add_node(begin)
        self.add_node(end)

        self.successors[begin].add(end)
        self.predecessors[end].add(begin)

    def nodes(self):
        return self.successors.keys()


#
# 1. Построить граф на основе списков смежности
#
def read_graph(filename: str) -> Graph:
    graph = Graph()

    with open(filename, "r") as file:
        for line in file:
            nodes = list(map(int, line.split()))

            if not nodes:
                continue

            begin = nodes[0]
            graph.add_node(begin)

            for end in nodes[1:]:
                graph.add_edge(begin, end)

    return graph


#
# 2. Достроить узлы Start и End (связать все подграфы в единый граф)
#
START_NAME = "Start"
END_NAME = "End"

def add_start_end(graph: Graph) -> None:
    if not graph.nodes():
        graph.add_edge(START_NAME, END_NAME)
        return

    successors_empty = []
    predecessors_empty = []

    for node in graph.nodes():
        if not graph.successors[node]:
            successors_empty.append(node)
        if not graph.predecessors[node]:
            predecessors_empty.append(node)

    graph.add_node(START_NAME)
    graph.add_node(END_NAME)

    for node in predecessors_empty:
        graph.add_edge(START_NAME, node)

    for node in successors_empty:
        graph.add_edge(node, END_NAME)


#
# 3. Убедиться, что данный граф ациклический
#
def is_acyclic(graph: Graph) -> bool:
    WHITE = 0
    GRAY  = 1
    BLACK = 2

    colors = {node: WHITE for node in graph.nodes()}

    for root in graph.nodes():
        if colors[root] != WHITE:
            continue

        colors[root] = GRAY

        stack = [(root, iter(graph.successors[root]))]

        while stack:
            node, successors_iter = stack[-1]
            successor = next(successors_iter, None)
            if successor is None:
                colors[node] = BLACK
                stack.pop()
            elif colors[successor] == GRAY:
                return False
            elif colors[successor] == WHITE:
                colors[successor] = GRAY
                stack.append((successor, iter(graph.successors[successor])))
            # elif colors[successor] == BLACK:
            #    Already visited and marked as a part of graph without cycles

    return True


#
# 4. Провести топологическую сортировку данного графа.
#
def topological_sort(graph: Graph) -> list:
    in_degree = {node: len(graph.predecessors[node]) for node in graph.nodes()}
    result = []
    queue = [node for node in graph.nodes() if in_degree[node] == 0]

    while queue:
        node = queue.pop(0)
        result.append(node)

        for successor in graph.successors[node]:
            in_degree[successor] -= 1
            if in_degree[successor] == 0:
                queue.append(successor)

    return result


#
# 5. Построить дерево доминаторов данного графа
#

def _find_dominators(predecessors: dict, order: list) -> dict:
    dominators = {}

    for node in order:
        if not predecessors[node]:
            dominators[node] = {node}
            continue
        # domV is V and intersection of dominators of all predecessors
        # All predecessors dominators are known because of topological sequence
        dominators[node] = set.intersection(
                *(dominators[pred] for pred in predecessors[node])
            )
        dominators[node].add(node)

    return dominators

def _build_dominators_tree(predecessors: dict, order: list) -> Graph:
    dominators = _find_dominators(predecessors, order)
    tree = Graph()

    pos = {node: i for i, node in enumerate(order)}

    for node in order:
        tree.add_node(node)
        strict_dominators = dominators[node].copy()
        strict_dominators.remove(node)

        if not strict_dominators:
            continue

        # Самый близкий узел по топологической сортировке среди строгих доминаторов
        idom = max(strict_dominators, key=lambda node: pos[node])
        tree.add_edge(idom, node)

    return tree

def build_dominators_tree(graph: Graph, topological_sequence: list) -> Graph:
    return _build_dominators_tree(graph.predecessors, topological_sequence)

#
# 6. Построить дерево постдоминаторов данного графа
#

def build_postdominators_tree(graph: Graph, topological_sequence: list) -> Graph:
    return _build_dominators_tree(graph.successors, list(reversed(topological_sequence)))


#
# 
#

INITIAL_GRAPH_FILENAME       = "initial.dot"
START_END_GRAPH_FILENAME     = "start_and_end.dot"
DOMINATORS_TREE_FILENAME     = "dominators_tree.dot"
POSTDOMINATORS_TREE_FILENAME = "postdominators_tree.dot"

def to_dot(graph: Graph) -> str:
    lines = ["digraph G {"]

    for node in graph.nodes():
        lines.append(f'"{node}";')

    lines.append('')

    for begin, successors in graph.successors.items():
        for end in successors:
            lines.append(f'"{begin}" -> "{end}";')

    lines.append('}')

    return "\n".join(lines)

def output(graph: Graph, filename: str, description="") -> None:
    graph_str = to_dot(graph)
    with open(filename, "w") as output:
        output.write(graph_str)

    print(f"'{description}' is saved to file '{filename}'")

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <input_file>")
        exit(1)

    graph = read_graph(sys.argv[1])
    output(graph, INITIAL_GRAPH_FILENAME, "Initial graph")

    if not is_acyclic(graph):
        print("Graph has cycles, aborting")
        exit(1)
    print("Graph does not contain cycles")

    add_start_end(graph)
    output(graph, START_END_GRAPH_FILENAME, "Graph with Start and End")

    topological_sequence = topological_sort(graph)
    print(f"Topological sequence: {topological_sequence}")

    dominators_tree = build_dominators_tree(graph, topological_sequence)
    output(dominators_tree, DOMINATORS_TREE_FILENAME, "Dominators tree")

    postdominators_tree = build_postdominators_tree(graph, topological_sequence)
    output(postdominators_tree, POSTDOMINATORS_TREE_FILENAME, "Postdominators tree")

    return 0

if __name__ == "__main__":
    sys.exit(main())
