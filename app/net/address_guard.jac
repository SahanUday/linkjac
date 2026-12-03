import os;
import socket;
import ipaddress;
import from ipaddress { IPv4Address, IPv6Address, IPv4Network, IPv6Network }

obj AllowList {
    has everything: bool = False,
        host_names: list[str] = [],
        networks: list[IPv4Network | IPv6Network] = [];
}

def read_allow_list(text: str) -> AllowList;
def is_public(address: str) -> bool;
def checked_addresses(host: str, port: int) -> list[str] | None;
