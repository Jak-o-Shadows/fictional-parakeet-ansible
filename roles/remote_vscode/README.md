# Remote VS Code

Prepares a Linux host for **VS Code Remote - SSH**. VS Code remains installed on your computer;
its Remote - SSH extension connects to the host and installs the matching VS Code Server there
automatically. This role does not install a browser-based editor or create a Linux account.

## SSH access

- Log in using an existing non-root Linux account on the host.
- SSH settings, authentication, and the host firewall are managed by the separate `sshd` role.
- This role does not change SSH or firewall configuration. Ensure the host is reachable on its
  configured SSH port from your trusted network.

Provision the account and its credentials using your normal secure method. Do not put passwords or
private SSH keys in this repository or in Ansible variables.

## Connect from VS Code

Install the **Remote - SSH** extension on your computer, then add an SSH host entry to your local
SSH config (replace the example values with the host address, account, and port configured for
your environment):

```sshconfig
Host remote-vscode
    HostName HOST_ADDRESS
    User EXISTING_NON_ROOT_USER
    Port SSH_PORT
```

In VS Code, run **Remote-SSH: Connect to Host...** and choose `remote-vscode`. VS Code will use the
configured SSH authentication and install its server on the host the first time.

## Prerequisites

The role installs Python for Ansible-managed operations, plus the shell, TLS certificates, download
utilities, and runtime libraries needed by the VS Code Server. The package list can be overridden
with `remote_vscode_packages`.