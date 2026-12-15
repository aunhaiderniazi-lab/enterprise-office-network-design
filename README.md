# Enterprise Small Office Network Design (Cisco Packet Tracer)

A small office network design for **Cisco Packet Tracer**. This repository contains extracted configuration snippets + documentation, **not a committed `.pkt` project or runnable application**.

**Author:** Aun Haider Niazi
**Program:** BS Information Engineering Technology, Foundation University Islamabad (FUSST)

![Static configuration checks passing](docs/screenshot.png)

## What it includes

- **OSPF** dynamic routing, single area, over two serial WAN links with primary cost `10` + backup cost `100`
- **Guest Wi-Fi VLAN99**, 802.1Q trunking + router-on-a-stick; included `Router-1 GigabitEthernet0/1.99`
- **Guest extended ACL** `BLOCK_GUEST_INTERNAL`: permits DNS + intranet web to `192.168.10.2`, denies VLAN99→internal + WAN, permits other traffic; internal-network blocking does **not** by itself restrict internet access
- **DHCP relay** on Main-Router + Router-1 toward `192.168.10.2`; central-server addressing for DHCP + DNS + intranet web; **server services + server-side configuration are not included**
- **Port security** on included `Chairman-SW` VLAN40 access ports `FastEthernet0/2-3` (one sticky MAC, restrict); check remaining access ports
- **SSHv2** `transport input ssh`, local login + SSH keys instead of Telnet; replace strong-secret placeholders; **Type 9 scrypt** preferred on supported Cisco devices
- **Provided devices:** `Main-Router`, `Router-1`, `Chairman-SW`; other access switches, server, Wi-Fi AP, PCs + Packet Tracer topology are not committed

## IP addressing

| Department / link | VLAN in included configs | Subnet | Gateway |
| :--- | :---: | :--- | :--- |
| Server Room | - / routed | 192.168.10.0/24 | 192.168.10.1 |
| Computer Dept | - / routed | 192.168.3.0/24 | 192.168.3.1 |
| IT Dept | - / routed | 192.168.2.0/24 | 192.168.2.1 |
| Chairman Room | 40 | 192.168.1.0/24 | 192.168.1.1 |
| Guest Wi-Fi | 99 | 192.168.99.0/24 | 192.168.99.1 |
| WAN link 1 (primary) | - | 10.0.0.0/30 | - |
| WAN link 2 (backup) | - | 10.0.0.4/30 | - |

`-` means no access VLAN is specified in included configs; routed LAN interfaces are present. Additional VLANs/trunks cannot be verified without `.pkt`.

## Files

- `configs/main-router.cfg`: Main-Router interfaces, DHCP relay, OSPF, SSH, secrets
- `configs/router-1.cfg`: Router-1 routed + VLAN40/VLAN99 interfaces, DHCP relay, ACL, OSPF, SSH, secrets
- `configs/chairman-switch.cfg`: VLAN40/VLAN99, trunk, VLAN40 port security, Guest AP port
- `configs/README.md`: deployment notes
- `LICENSE.txt`: MIT License

No `SmallOfficeNetwork.pkt`, `son.png`, full access-switch configs, server configs, secrets, or test output are committed.

## Get the files

```bash
git clone https://github.com/aunhaiderniazi-lab/enterprise-office-network-design.git
```

## Requirements + recreate

- **Cisco Packet Tracer** (version not pinned) or compatible Cisco IOS routers/switches + back-to-back serial links
- Replace every `REPLACE_WITH_STRONG_*` placeholder: `REPLACE_WITH_STRONG_ENABLE_SECRET`, `REPLACE_WITH_STRONG_ADMIN_SECRET`; `secret 9` expects **Type 9 scrypt hashes**, not plaintext; unique strong secrets
- Create Main-Router, Router-1, Chairman-SW + access switches; add server at `192.168.10.2`, Guest AP, PCs
- Connect Main `Serial0/0/0` ↔ Router-1 `Serial0/0/0` `10.0.0.0/30`; Main `Serial0/0/1` ↔ Router-1 `Serial0/0/1` `10.0.0.4/30`
- Addresses: Main `10.0.0.1`, Router-1 `10.0.0.2`, Main `10.0.0.5`, Router-1 `10.0.0.6`; identify DCE + apply `clock rate` only on DCE; intended topology names Main-Router DCE
- Connect Main `GigabitEthernet0/0` → Computer-Dept `192.168.3.0/24`; Main `GigabitEthernet0/1` → Server-Room + `192.168.10.2`; Router-1 `GigabitEthernet0/0` → IT `192.168.2.0/24`
- Connect Router-1 `GigabitEthernet0/1` trunk → `Chairman-SW FastEthernet0/1`, VLANs `40,99`; `FastEthernet0/2-3` → VLAN40 PCs; `FastEthernet0/4` → Guest AP VLAN99
- Server in `192.168.10.0/24`, gateway `192.168.10.1`, address `192.168.10.2`; matching access + DHCP pools `192.168.3.100-199`, `192.168.2.100-199`, `192.168.1.100-199`, `192.168.99.100-199`; matching subnets + router gateways + DNS `192.168.10.2`; exclude `.1` routers + `192.168.10.2` + other reserved addresses; Chairman gateway `192.168.1.1`, Guest gateway `192.168.99.1`, Computer gateway `192.168.3.1`, IT gateway `192.168.2.1`; DNS `intranet.office.local` → `192.168.10.2`; intranet web on `192.168.10.2`
- Apply configs in Privileged EXEC; generate keys per device; `write memory`; reload + verify

## How to check it

1. On both routers: `show ip ospf neighbor`, `show ip route ospf`, `show ip interface brief`, `show running-config`.
2. Set Computer-Dept + IT PCs to DHCP:
   - Computer Dept receives `192.168.3.x`, gateway `192.168.3.1`, DNS `192.168.10.2`
   - IT receives `192.168.2.x`, gateway `192.168.2.1`, DNS `192.168.10.2`
   - `192.168.10.2` is the **DHCP server address**, not the address a client should itself receive unless separately assigned
3. Open `http://intranet.office.local` internally; verify DNS + intranet.
4. From Guest `192.168.99.x`, verify ping to `192.168.1.2` fails + intranet `http://intranet.office.local` loads; verify Guest DHCP `192.168.99.x`, gateway `192.168.99.1`, DNS `192.168.10.2`.
5. `Chairman-SW`: `show port-security`, `show vlan brief`, `show interfaces trunk`; `Router-1`: `show access-lists`, `show ip interface`, `show ip ospf interface`.

## Static regression checks

Dependency-free checks for confirmed + core invariants; **not Cisco runtime tests**. From repository root:

```powershell
python tests\test_static_design.py -v
```

```bat
python tests\test_static_design.py -v
```

```bash
python3 tests/test_static_design.py -v
```

**Verification status:** repo/config static review + regression tests; Cisco Packet Tracer / IOS was not installed, no `.pkt` is present, no OSPF/DHCP/DNS/ACL/SSH/port-security runtime test was run. Uncommitted full-topology details cannot be verified.

## License

MIT License. See [LICENSE.txt](./LICENSE.txt).
