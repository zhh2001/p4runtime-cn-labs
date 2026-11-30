"""Common switch, links, and host configuration for the tutorials."""

from __future__ import annotations

from p4net.network import Network, RunningHost
from p4net.topo import Topology


def single_switch(subnet: int = 1, host_count: int = 2) -> Topology:
    topology = Topology()
    switch = topology.add_switch("s1", device_id=1, grpc_port=9559, cpu_port=510)
    for port in range(1, host_count + 1):
        host = topology.add_host(
            f"h{port}",
            ip=f"10.0.{subnet}.{port}/24",
            mac=f"00:00:00:00:{subnet:02x}:{port:02x}",
        )
        topology.add_link(host, switch, port_a=0, port_b=port)
    return topology


def set_arp(host: RunningHost, ip: str, mac: str) -> None:
    interface = next(iter(host.interfaces))
    host.exec(["ip", "neigh", "replace", ip, "lladdr", mac, "dev", interface, "nud", "permanent"])


def setup_pair_arp(net: Network) -> None:
    h1, h2 = net.host("h1"), net.host("h2")
    for host, peer in ((h1, h2), (h2, h1)):
        ip = peer.primary_ip
        mac = peer.descriptor.mac
        assert ip is not None and mac is not None
        set_arp(host, ip, mac)
