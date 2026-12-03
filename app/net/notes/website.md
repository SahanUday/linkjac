# website

Website: what a web page says about itself (title, description, preview image), read the way linkding reads it.

## WebsiteMetadata

What a page says about itself; a field is None when the page says nothing.

## MetadataReader

Reads a page's tags in order and keeps its first title, description, Open Graph description and Open Graph image.

## load_website_metadata

What the page at `url` says about itself; nothing found when it cannot be read.

## enhance_with_website_metadata

Fills the title and description of `bookmark` from its page when they are empty, as linkding does for a bookmark made through the API.
