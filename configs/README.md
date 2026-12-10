# Deployment notes

- Replace every `REPLACE_WITH_STRONG_*` placeholder with a unique, strong secret before using these configs; `enable secret 9` + `username admin ... secret 9` expect a **Type 9 scrypt hash**, not plaintext. Generate Type 9 hashes on a trusted machine; replace `REPLACE_WITH_STRONG_ENABLE_SECRET` + `REPLACE_WITH_STRONG_ADMIN_SECRET` with those hashes. Never reuse secrets.
- SSH uses 2048-bit RSA keys. Generate keys on the device and never copy private keys between routers.
- The guest ACL now blocks both internal LANs and the two WAN /30 transit networks.
- OSPF costs make the primary serial link preferred (10) and the backup link a true standby (100) instead of an equal-cost path.
- Serial `clock rate` belongs only on the DCE side of each back-to-back link; in this topology that is Main-Router.
