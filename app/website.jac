import from html.parser { HTMLParser }
import from urllib.parse { urljoin }

obj WebsiteMetadata {
    has url: str,
        title: str | None = None,
        description: str | None = None,
        preview_image: str | None = None;
}

class MetadataReader(HTMLParser) {
    has in_title: bool = False,
        title: str | None = None,
        description: str = "",
        og_description: str = "",
        image: str = "";

    override def handle_starttag(tag: str, attrs: list[tuple[str, str | None]]);

    override def handle_endtag(tag: str);

    override def handle_data(data: str);
}

def load_website_metadata(url: str) -> WebsiteMetadata;
def enhance_with_website_metadata(bookmark: Bookmark);
