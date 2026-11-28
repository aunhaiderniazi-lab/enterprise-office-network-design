# Enterprise Small Office Network Design (Cisco Packet Tracer)

A small office network design built in Cisco Packet Tracer.

**Author:** Aun Haider Niazi
**Program:** BS Information Engineering Technology, Foundation University Islamabad (FUSST)

![Network Topology](./son.png)

## What it includes

- OSPF dynamic routing (single area) over two serial WAN links, primary and backup
- A VLAN for guest Wi-Fi, using 802.1Q trunking and router-on-a-stick
- A central server for DHCP, DNS and an intranet web page, with a DHCP relay on the router
- An extended ACL that blocks guest access to internal networks
- Port security on access ports, and SSH instead of Telnet

## IP addressing

| Department / link | VLAN | Subnet | Gateway |
| :--- | :---: | :--- | :--- |
| Server Room | 10 | 192.168.10.0/24 | 192.168.10.1 |
| Computer Dept | 20 | 192.168.3.0/24 | 192.168.3.1 |
| IT Dept | 30 | 192.168.2.0/24 | 192.168.2.1 |
| Chairman Room | 40 | 192.168.1.0/24 | 192.168.1.1 |
| Guest Wi-Fi | 99 | 192.168.99.0/24 | 192.168.99.1 |
| WAN link 1 (primary) | - | 10.0.0.0/30 | - |
| WAN link 2 (backup) | - | 10.0.0.4/30 | - |

## Files

- `SmallOfficeNetwork.pkt`: the Packet Tracer file
- `configs/`: router and switch configuration files
- `LICENSE.txt`: MIT License

## How to check it

1. On both routers, run `show ip ospf neighbor` and `show ip route ospf`.
2. Set the Computer Dept and IT Dept PCs to DHCP and check they get an address from 192.168.10.2.
3. Open `http://intranet.office.local` from an internal PC.
4. From a guest PC (192.168.99.x), check that a ping to 192.168.1.2 fails and the intranet page still loads.

## License

MIT License. See [LICENSE.txt](./LICENSE.txt).
