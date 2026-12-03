import os;
import re;
import mimetypes;
import from urllib.parse { urlsplit }

glob favicon_path: str = "/static/",
     icon_type_registered: bool = mimetypes.add_type("image/x-icon", ".ico") is None;

node Favicon {
    has file: str,
        content_type: str,
        image: File;
}

def favicon_base_name(url: str) -> str;
def provider_address(url: str) -> str;
def find_favicon(file: str) -> Favicon | None;
def find_favicon_of_site(base: str) -> Favicon | None;
def keep_favicon(base: str, content_type: str, data: bytes) -> Favicon;
