"""Lab 01. Which addresses belong to an Internet Protocol version 4 (IPv4) subnet?

Use Python 3.11 or later and its built-in `ipaddress` module to complete
`is_in_subnet` and `usable_host_count`.

In both functions, `cidr_str` describes a network in Classless Inter-Domain
Routing (CIDR) notation. Require an IPv4 address, a slash and a prefix
length from 0 to 32.
The prefix length tells you how many leading bits identify the network.
Accept any address in that subnet before the slash, even with host bits
set. Clear the bits after the prefix to find the network address.
Raise ValueError for invalid input, a missing prefix or any IPv6 address.

Worked example. In 192.0.2.19/24 the first 24 bits fix the first three
numbers. The block runs from 192.0.2.0 through 192.0.2.255, so 192.0.2.50
belongs to it. All 256 addresses are members. Excluding the network and
broadcast addresses leaves 254 usable hosts.
"""

from __future__ import annotations


def is_in_subnet(ip_str: str, cidr_str: str) -> bool:
    """Return True if IPv4 address `ip_str` belongs to IPv4 network `cidr_str`.

    Include the network and broadcast addresses. Return False for a valid
    address outside the network. Raise ValueError for invalid input.
    """
    # TODO: replace starter stub with proper IPv4 validation and membership check.
    return False


def usable_host_count(cidr_str: str) -> int:
    """Return usable host count for an IPv4 CIDR block.

    - /32 has one address for a single host.
    - /31 uses both addresses on a point-to-point link (RFC 3021).
    - /0 through /30 exclude network and broadcast (2**(32-prefix) - 2).
    Raise ValueError for invalid input.
    """
    # TODO: replace starter stub with CIDR host count calculation.
    return 0
