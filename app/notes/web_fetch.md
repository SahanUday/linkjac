# web_fetch

Web fetch: the text of a web page, read the way linkding reads one: only from public addresses, a few redirects, a size limit.

## fetch_page

The text of the page at `url`, all of it or (`head_only`) up to the end of its head, or None when it cannot be read.

## open_to

The socket is opened to an address that was checked, never to the name again: a second lookup could give another answer.
