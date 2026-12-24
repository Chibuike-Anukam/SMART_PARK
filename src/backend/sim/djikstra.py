import math
import copy

from src.backend.sim.node import Node


def djikstra(starting_node_id: int, nodes: dict[int, Node]):
    unvisted_nodes: dict[int, Node] = copy.deepcopy(nodes)
    visted_nodes: dict[int, Node] = {}

    # Node ID: [Shortest Distance, Previous Node ID]
    table: dict[int, list[float | int]] = {}

    for id, node in unvisted_nodes.items():
        table[id] = [math.inf, -1]  # -1 = nill

    table[starting_node_id][0] = 0

    curr_node_id = starting_node_id

    while len(unvisted_nodes):
        # Update relative shortest distance
        for nid, dis in unvisted_nodes[curr_node_id].n.items():
            new_dis = table[curr_node_id][0] + dis
            if new_dis < table[nid][0]:
                table[nid][0] = new_dis
                table[nid][1] = curr_node_id
        visted_nodes[curr_node_id] = unvisted_nodes.pop(curr_node_id)

        # Find next node to go to
        shortest_dis = math.inf
        for id, col in table.items():
            if id in unvisted_nodes:
                if col[0] < shortest_dis:
                    curr_node_id = id
                    shortest_dis = col[0]

    # print(table)
    return table
