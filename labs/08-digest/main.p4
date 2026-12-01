#include <core.p4>
#include <v1model.p4>

const bit<16> ETHERTYPE_IPV4 = 0x0800;
const bit<9> H1_PORT = 1;
const bit<9> H2_PORT = 2;

header ethernet_t {
    bit<48> dst_addr;
    bit<48> src_addr;
    bit<16> ether_type;
}

struct headers_t {
    ethernet_t ethernet;
}

struct metadata_t { }

struct source_seen_t {
    bit<48> src_mac;
    bit<9> ingress_port;
}

parser PacketParser(
    packet_in packet,
    out headers_t hdr,
    inout metadata_t meta,
    inout standard_metadata_t standard_meta)
{
    state start {
        packet.extract(hdr.ethernet);
        transition accept;
    }
}

control VerifyPacketChecksum(
    inout headers_t hdr,
    inout metadata_t meta)
{
    apply { }
}

control IngressPipe(
    inout headers_t hdr,
    inout metadata_t meta,
    inout standard_metadata_t standard_meta)
{
    apply {
        if (!hdr.ethernet.isValid()) {
            mark_to_drop(standard_meta);
        } else if (standard_meta.ingress_port == H1_PORT) {
            if (hdr.ethernet.ether_type == ETHERTYPE_IPV4) {
                digest<source_seen_t>(1, {hdr.ethernet.src_addr, standard_meta.ingress_port});
            }
            standard_meta.egress_spec = H2_PORT;
        } else if (standard_meta.ingress_port == H2_PORT) {
            standard_meta.egress_spec = H1_PORT;
        } else {
            mark_to_drop(standard_meta);
        }
    }
}

control EgressPipe(
    inout headers_t hdr,
    inout metadata_t meta,
    inout standard_metadata_t standard_meta)
{
    apply { }
}

control ComputePacketChecksum(
    inout headers_t hdr,
    inout metadata_t meta)
{
    apply { }
}

control PacketDeparser(packet_out packet, in headers_t hdr) {
    apply {
        packet.emit(hdr.ethernet);
    }
}

@pkginfo(
    name = "p4runtime-cn-labs/08-digest",
    version = "0.1.0"
)
V1Switch(
    PacketParser(),
    VerifyPacketChecksum(),
    IngressPipe(),
    EgressPipe(),
    ComputePacketChecksum(),
    PacketDeparser()
) main;
