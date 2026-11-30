from tools.lab_topology import set_arp, single_switch


topology = single_switch(subnet=0, host_count=3)


def setup(net):
    set_arp(net.host("h1"), "10.0.0.100", "00:aa:00:00:00:64")
    for name in ("h2", "h3"):
        backend = net.host(name)
        backend.exec(["ip", "addr", "add", "10.0.0.100/32", "dev", "lo"])
        set_arp(backend, "10.0.0.1", "00:00:00:00:00:01")
