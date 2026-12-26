fail2ban role
=============

This role is designed for AlmaLinux / RHEL-based systems.

Notes
-----

- Installs :code:`fail2ban` and :code:`epel-release`.
- Deploys :code:`/etc/fail2ban/jail.local` with an AlmaLinux/CentOS-style log path:

  - :code:`logpath = /var/log/secure`
- Requires root privileges to install packages and write the configuration file.

Usage
-----

Ensure your playbook enables privilege escalation, for example:

.. code-block:: yaml

   - hosts: storage
     become: true
     roles:
       - fail2ban

If you later add Debian/Ubuntu support, update the package and :code:`logpath` values accordingly.