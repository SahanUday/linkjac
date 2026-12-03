import socket;
import ssl;
import from http.client { HTTPResponse, HTTPConnection, HTTPSConnection }
import from urllib.parse { urlsplit, urljoin }
def fetch_page(url: str, head_only: bool = False) -> str | None;
