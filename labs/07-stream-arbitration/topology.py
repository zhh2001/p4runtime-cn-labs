from tools.lab_topology import setup_pair_arp, single_switch


topology = single_switch(subnet=0)


def setup(net):
    for host in net.hosts.values():
        host.exec(["sysctl", "-qw", "net.ipv6.conf.all.disable_ipv6=1"])
    setup_pair_arp(net)
