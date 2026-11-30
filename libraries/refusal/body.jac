"""Body: what linkding's API answers a refused request with, for the app and for the transport that answers some requests itself."""

"""The detail linkding gives for what it cannot find."""
glob not_found: str = "Not found.";

"""The JSON text of a refusal that says `detail`."""
def refusal_body(detail: str) -> str;
