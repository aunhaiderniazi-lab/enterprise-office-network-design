# Enterprise Small Office Network Design (Cisco Packet Tracer)

**Author:** Aun Haider Niazi  
**Program:** BS Information Technology — Computer Networking Technologies  
**Institution:** Foundation University Islamabad (Rawalpindi Campus)

## Overview
An enterprise-grade multi-department office network simulated in **Cisco Packet Tracer**. Upgrading a basic static-routed topology, this architecture implements **OSPF dynamic routing**, **automatic WAN link failover**, **802.1Q VLAN segmentation (Router-on-a-Stick)**, **centralized DHCP relay (`ip helper-address`)**, **internal DNS/HTTP services**, **Extended ACL guest isolation**, **Switch Port Security**, and **SSHv2 remote management**.

![Network Topology](./son.png)

---

## Key Architectural Upgrades
* **RFC 1918 Private Addressing:** Replaced non-standard public addressing (`1.0.0.0`) in the Server Room with structured private subnets (`192.168.10.0/24`) and `/30` point-to-point WAN links.
* **Dynamic Routing & High Availability (OSPF Area 0):** Replaced manual static routes with single-area OSPF across dual serial WAN links (`10.0.0.0/30` primary and `10.0.0.4/30` backup) for sub-second automatic failover.
* **VLAN Segmentation & Guest Isolation:** Added a dedicated **Guest Wi-Fi (`VLAN 99`)** on the Chairman/Lobby switch using 802.1Q trunking and Router-on-a-Stick sub-interfaces.
* **Centralized Network Services:** Configured `Server0` (`192.168.10.2`) as a central DHCP, DNS, and Intranet HTTP server (`http://intranet.office.local`) serving all departments via router DHCP relay.
* **Defense-in-Depth Security:**
  * **Extended ACL (`BLOCK_GUEST_INTERNAL`):** Prevents wireless guests from accessing internal departmental LANs and servers while allowing DNS and Intranet portal access.
  * **Port Security:** Sticky MAC address binding (`maximum 1`, `violation restrict`) on executive and server access ports.
  * **SSHv2:** Encrypted CLI management replacing unencrypted Telnet.

---

## IP Addressing & VLAN Plan

| Department / Link | VLAN | Subnet & CIDR | Subnet Mask | Default Gateway | Host / Service Assignment |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Server Room** | `10` | `192.168.10.0/24` | `255.255.255.0` | `192.168.10.1` (`Main-Router Gi0/1`) | `.2` (`Server0` DHCP/DNS/Web), `.3` (`Admin Laptop`) |
| **Computer Dept** | `20` | `192.168.3.0/24` | `255.255.255.0` | `192.168.3.1` (`Main-Router Gi0/0`) | `.10–.100` (DHCP PCs), `.6` (Network Printer) |
| **IT Dept** | `30` | `192.168.2.0/24` | `255.255.255.0` | `192.168.2.1` (`Router-1 Gi0/0`) | `.10–.100` (DHCP PCs), `.5` (Network Printer) |
| **Chairman Room** | `40` | `192.168.1.0/24` | `255.255.255.0` | `192.168.1.1` (`Router-1 Gi0/1.40`) | `.2` (`Chairman PC`), `.3` (`VC PC`) |
| **Guest Wi-Fi** | `99` | `192.168.99.0/24` | `255.255.255.0` | `192.168.99.1` (`Router-1 Gi0/1.99`) | `.10–.100` (DHCP Wireless Clients) |
| **WAN Link 1 (Primary)** | — | `10.0.0.0/30` | `255.255.255.252` | `.1` (`Main Se0/0/0`) ↔ `.2` (`R1 Se0/0/0`) | Primary Serial Link (`clock rate 64000`) |
| **WAN Link 2 (Backup)** | — | `10.0.0.4/30` | `255.255.255.252` | `.5` (`Main Se0/0/1`) ↔ `.6` (`R1 Se0/0/1`) | Redundant OSPF Failover Link |

---

## Repository Structure
```text
├── SmallOfficeNetwork.pkt          # Cisco Packet Tracer simulation file
├── son.png                         # Network topology diagram
├── configs/
│   ├── main-router.cfg             # Main-Router OSPF, DHCP relay, & SSHv2 config
│   ├── router-1.cfg                # Router-1 ROAS, OSPF, & Extended ACL config
│   └── chairman-switch.cfg         # Chairman-SW 802.1Q trunk & Port Security config
├── LICENSE.txt                     # MIT License
└── README.md                       # Architecture & verification documentation
```

---

## Verification & Testing
1. **OSPF Neighbor & Route Table Check:** Run `show ip ospf neighbor` and `show ip route ospf` on both routers to verify full `FULL` adjacency across both WAN links.
2. **Cross-Router DHCP Relay:** Switch employee PCs in Computer Dept (`192.168.3.0/24`) and IT Dept (`192.168.2.0/24`) to **DHCP** and verify lease allocation from `192.168.10.2`.
3. **DNS & Intranet Resolution:** Open any internal browser and navigate to `http://intranet.office.local`.
4. **Guest ACL Enforcement:** From a Guest Wi-Fi client (`192.168.99.x`), confirm `ping 192.168.1.2` fails (`Destination host unreachable`) while `http://intranet.office.local` remains reachable.
5. **Live Link Failover:** Run continuous `ping -t 192.168.10.2` from `Chairman PC` (`192.168.1.2`), disconnect `Serial0/0/0`, and observe OSPF automatic reconvergence over `Serial0/0/1`.

## License
Licensed under the MIT License — see [LICENSE.txt](./LICENSE.txt) for details.