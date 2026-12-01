from tools.lab_topology import setup_pair_arp, single_switch


topology = single_switch()


def setup(net):
    setup_pair_arp(net)
