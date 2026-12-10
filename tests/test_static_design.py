"""Dependency-free static regression checks; not a Cisco runtime test."""
from __future__ import annotations

import ipaddress
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "configs/main-router.cfg").read_text(encoding="utf-8")
ROUTER1 = (ROOT / "configs/router-1.cfg").read_text(encoding="utf-8")
SWITCH = (ROOT / "configs/chairman-switch.cfg").read_text(encoding="utf-8")
BOTH_ROUTERS = (MAIN, ROUTER1)


def interface(config: str, name: str) -> str:
    """Return an interface block from Cisco IOS configuration."""
    lines = config.replace("\r\n", "\n").splitlines()
    start = lines.index(f"interface {name}")
    result: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("interface ") or line == "end" or line.startswith("! ---"):
            break
        result.append(line)
    return "\n".join(result)


def acl_lines() -> list[str]:
    match = re.search(r"(?m)^ip access-list extended BLOCK_GUEST_INTERNAL\s*\n(.*?)^!", ROUTER1.replace("\r\n", "\n"), re.S)
    if not match:
        # The repo currently terminates ACL with a bare `exit`, followed by OSPF comment.
        match = re.search(
            r"(?m)^ip access-list extended BLOCK_GUEST_INTERNAL\s*\n(.*?)^(?:!\s*--- OSPF|exit\s*\n\s*\n!\s*--- OSPF)",
            ROUTER1.replace("\r\n", "\n") + "\n! --- OSPF",
            re.S,
        )
    if not match:
        raise AssertionError("BLOCK_GUEST_INTERNAL not found")
    return [line.strip() for line in match.group(1).splitlines() if line.strip() and not line.strip().startswith("!")]


class EnterpriseDesignStaticTests(unittest.TestCase):
    def test_every_dhcp_client_vlan_has_relay(self) -> None:
        client_interfaces = [
            (MAIN, "GigabitEthernet0/0"),
            (ROUTER1, "GigabitEthernet0/0"),
            (ROUTER1, "GigabitEthernet0/1.40"),
            (ROUTER1, "GigabitEthernet0/1.99"),
        ]
        for config, name in client_interfaces:
            with self.subTest(interface=name):
                self.assertRegex(interface(config, name), r"(?m)^ ip helper-address 192\.168\.10\.2\s*$")

    def test_type9_ssh_access_no_telnet(self) -> None:
        for router in BOTH_ROUTERS:
            self.assertIn("enable secret 9 REPLACE_WITH_STRONG_ENABLE_SECRET", router)
            self.assertIn("username admin privilege 15 secret 9 REPLACE_WITH_STRONG_ADMIN_SECRET", router)
            self.assertIn("transport input ssh", router)
            self.assertNotIn("transport input telnet", router)
            self.assertRegex(router, r"(?m)^ip ssh version 2\s*$")
            self.assertRegex(router, r"(?m)^crypto key generate rsa modulus 2048\s*$")

    def test_guest_vlan_trunk_and_acl(self) -> None:
        body = interface(ROUTER1, "GigabitEthernet0/1.99")
        self.assertIn("encapsulation dot1Q 99", body)
        self.assertIn("ip address 192.168.99.1 255.255.255.0", body)
        self.assertIn("ip access-group BLOCK_GUEST_INTERNAL in", body)
        self.assertIn("vlan 99", SWITCH)
        self.assertIn("name Guest_WiFi", SWITCH)
        self.assertIn("switchport access vlan 99", SWITCH)
        self.assertIn("switchport trunk allowed vlan 40,99", SWITCH)
        self.assertIn("description Trunk_to_Router1_Gi0/1", SWITCH)

    def test_chairman_vlan_and_port_security(self) -> None:
        self.assertIn("encapsulation dot1Q 40", interface(ROUTER1, "GigabitEthernet0/1.40"))
        self.assertIn("ip address 192.168.1.1 255.255.255.0", interface(ROUTER1, "GigabitEthernet0/1.40"))
        self.assertIn("vlan 40", SWITCH)
        self.assertIn("name Chairman_Room", SWITCH)
        self.assertIn("switchport access vlan 40", SWITCH)
        self.assertIn("switchport port-security maximum 1", SWITCH)
        self.assertIn("switchport port-security mac-address sticky", SWITCH)
        self.assertIn("switchport port-security violation restrict", SWITCH)

    def test_ospf_links_costs_and_primary_backup(self) -> None:
        main_primary = interface(MAIN, "Serial0/0/0")
        router_primary = interface(ROUTER1, "Serial0/0/0")
        main_backup = interface(MAIN, "Serial0/0/1")
        router_backup = interface(ROUTER1, "Serial0/0/1")
        self.assertIn("10.0.0.1 255.255.255.252", main_primary)
        self.assertIn("10.0.0.2 255.255.255.252", router_primary)
        self.assertIn("10.0.0.5 255.255.255.252", main_backup)
        self.assertIn("10.0.0.6 255.255.255.252", router_backup)
        self.assertIn("ip ospf cost 10", main_primary)
        self.assertIn("ip ospf cost 10", router_primary)
        self.assertIn("ip ospf cost 100", main_backup)
        self.assertIn("ip ospf cost 100", router_backup)
        self.assertIn("router ospf 1", MAIN + ROUTER1)
        self.assertIn("network 10.0.0.0 0.0.0.3 area 0", MAIN + ROUTER1)
        self.assertIn("network 10.0.0.4 0.0.0.3 area 0", MAIN + ROUTER1)

    def test_ip_subnets_do_not_overlap_and_routed_lans_match(self) -> None:
        networks = [ipaddress.ip_network(s) for s in ("192.168.1.0/24", "192.168.2.0/24", "192.168.3.0/24", "192.168.10.0/24", "192.168.99.0/24", "10.0.0.0/30", "10.0.0.4/30")]
        for index, left in enumerate(networks):
            for right in networks[index + 1 :]:
                self.assertFalse(left.overlaps(right), (left, right))
        self.assertIn("192.168.1.1 255.255.255.0", interface(ROUTER1, "GigabitEthernet0/1.40"))
        self.assertIn("192.168.2.1 255.255.255.0", interface(ROUTER1, "GigabitEthernet0/0"))
        self.assertIn("192.168.3.1 255.255.255.0", interface(MAIN, "GigabitEthernet0/0"))
        self.assertIn("192.168.10.1 255.255.255.0", interface(MAIN, "GigabitEthernet0/1"))

    def test_guest_acl_order_permits_dns_intranet_before_denies(self) -> None:
        lines = acl_lines()
        permit_dns = lines.index("permit udp any host 192.168.10.2 eq domain")
        permit_web = lines.index("permit tcp any host 192.168.10.2 eq www")
        final_permit = lines.index("permit ip any any")
        denies = [
            "deny ip 192.168.99.0 0.0.0.255 192.168.1.0 0.0.0.255",
            "deny ip 192.168.99.0 0.0.0.255 192.168.2.0 0.0.0.255",
            "deny ip 192.168.99.0 0.0.0.255 192.168.3.0 0.0.0.255",
            "deny ip 192.168.99.0 0.0.0.255 192.168.10.0 0.0.0.255",
            "deny ip 192.168.99.0 0.0.0.255 10.0.0.0 0.0.0.3",
            "deny ip 192.168.99.0 0.0.0.255 10.0.0.4 0.0.0.3",
        ]
        for deny in denies:
            self.assertIn(deny, lines)
            self.assertLess(permit_dns, lines.index(deny))
            self.assertLess(permit_web, lines.index(deny))
            self.assertLess(lines.index(deny), final_permit)
        self.assertLess(permit_dns, final_permit)
        self.assertLess(permit_web, final_permit)

    def test_repo_inventory_and_no_missing_local_readme_links(self) -> None:
        required = ["LICENSE.txt", "README.md", "configs/main-router.cfg", "configs/router-1.cfg", "configs/chairman-switch.cfg", "configs/README.md"]
        for name in required:
            self.assertTrue((ROOT / name).is_file(), name)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("![Network Topology](./son.png)", readme)
        self.assertNotIn("- `SmallOfficeNetwork.pkt`: the Packet Tracer file", readme)
        for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", readme):
            if target.startswith(("http://", "https://", "#")):
                continue
            self.assertTrue((ROOT / target).exists(), target)


if __name__ == "__main__":
    unittest.main(verbosity=2)
