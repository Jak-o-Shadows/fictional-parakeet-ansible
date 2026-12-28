# Agentic OpenWrt firewall

This role runs **on the dedicated OpenWrt VM**. It is separate from `firewall_vm`, which provisions OpenWrt guests on a Linux/libvirt hypervisor. The agentic OpenWrt VM and agent VM are expected to run under QEMU on the Windows host; QEMU networking is configured outside Ansible.

The role manages network, DHCP/DNS, and firewall configuration on the dedicated OpenWrt VM. It replaces `/etc/config/network` and `/etc/config/firewall`, and configures DHCP/DNS through UCI. It is not suitable as a normal household router. Keep the QEMU console available while applying the initial network configuration.

## Ansible runner

Ansible must already be installed on OpenWrt before this playbook can run; Ansible cannot bootstrap itself. The OpenWrt VM is both the Ansible control node and the local target, so it needs Python, `ansible-core` 2.20 or newer, and enough writable storage for Ansible, collections, and the project checkout. Install the collections from `configs/collections/requirements.yml` as well. This role uses `community.openwrt.init`, `community.openwrt.apk`, `community.openwrt.uci`, `community.openwrt.template`, `community.openwrt.command`, and `community.openwrt.service`; it installs `dnsmasq-full` for DNS-populated nftables sets.

The collection supplies the OpenWrt Ansible modules; the agent-specific policy is project configuration, not a policy preset from the collection. The OpenWrt firewall play configures OpenWrt only; it does not SSH into or provision the agent VM.

Run the unified `site.yml` as root on OpenWrt, using the `agentic_firewall` inventory alias
so only the OpenWrt firewall play matches:

```text
ansible-playbook -i agentic_firewall, -c local site.yml
```

The role defaults both Git host lists to empty. The current `agentic-vars.yml` explicitly allows `github.com` over SSH and HTTPS so the development VM can clone and push Git repositories. This is host-wide access, not repository-level filtering; GitHub credentials determine access to private repositories and push rights.

## QEMU network contract

- OpenWrt's first NIC (`eth0` by default) is WAN and uses QEMU user-mode networking.
- OpenWrt's second NIC (`eth1` by default) is the private LAN shared only with the agent VM.
- The agent VM has one NIC on that private LAN, with MAC `52:54:00:ac:10:02` by default. DHCP
  reserves `192.168.100.2` for it.
- Do not attach a user-mode, bridged, or other upstream NIC to the agent VM.
- To use VS Code Remote - SSH from Windows, forward host loopback TCP `6475` to the OpenWrt WAN
  address `10.0.2.15:6475` in QEMU. OpenWrt forwards that port to the agent VM. Bind the host
  forward to `127.0.0.1`, not all host interfaces.

The QEMU network options should follow this shape (include the corresponding `virtio-net-pci`
devices in the same order):

```text
OpenWrt WAN: -netdev user,id=wan,hostfwd=tcp:127.0.0.1:6475-10.0.2.15:6475
OpenWrt LAN: -netdev socket,id=agent-lan,listen=127.0.0.1:12345
Agent LAN:   -netdev socket,id=agent-lan,connect=127.0.0.1:12345
```

The agent network can reach only the OpenWrt DNS/DHCP services and configured destination hosts.
OpenWrt's management services are rejected from the agent network. Git SSH on TCP 22 is allowed
only to `agentic_openwrt_git_ssh_hosts`. Git HTTPS on TCP 443 is independently configured and
disabled by default. A hostname listed for both Git transports populates both transport sets from
one DNS mapping; hostnames unique to one list remain limited to that transport. Package TCP 80/443
is allowed only to `agentic_openwrt_package_hosts`.

The package allowlist is DNS/IP based, not URL-aware. A shared CDN address may serve other
hostnames too. Default allowed include:
 * PyPi
 * Conan Centre
 * Crates.io & Rust toolchains
 * Conda defaults & community channels
 * AlmaLinux repos (including AU mirrors)
 * NPM

IPv6 forwarding is not enabled.

The current GitHub exception permits Git traffic to any repository at `github.com`; the firewall
cannot distinguish repository paths. HTTPS also permits unauthenticated clones of public GitHub
repositories. Authentication still controls access to private repositories and pushes.

## TODO

- Replace this broad GitHub host allowlist with a GitHub App installed on all `Jak-o-Shadows`
  repositories, using only Contents read/write permission and short-lived installation tokens.
  Add `api.github.com` when implementing the token credential helper, and keep the App private key
  out of the repository.

## Variables

- `agentic_openwrt_wan_device`, `agentic_openwrt_agent_device`: OpenWrt NIC names (`eth0`, `eth1`).
- `agentic_openwrt_agent_address`: OpenWrt's agent-LAN address (`192.168.100.1`).
- `agentic_openwrt_agent_vm_address`, `agentic_openwrt_agent_vm_mac`: agent VM DHCP reservation.
- `agentic_openwrt_git_ssh_hosts`: Git SSH provider hostnames; empty by default, with `github.com`
  enabled in the current `agentic-vars.yml`.
- `agentic_openwrt_git_https_hosts`: Git HTTPS provider hostnames; empty by default, with
  `github.com` enabled in the current `agentic-vars.yml`.
- `agentic_openwrt_package_hosts`: allowed package registry and distribution hostnames.
- `agentic_openwrt_ssh_port`: forwarded SSH port (`6475`).
