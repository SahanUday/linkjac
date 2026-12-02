# favicons

Favicons: a site's icon, kept once under a name made from the site's address and shared by every bookmark of the site, as linkding keeps them.

## favicon_path

WORKAROUND(GAP-066): code cannot read the setting that names this path.

The path a kept icon is served under; `static_prefix` in jac.toml has to name the same one.

## icon_type_registered

WORKAROUND(GAP-078): the native `mimetypes` does not know `image/x-icon`; this registers `.ico` for it, as linkding does.

## Favicon

A kept icon: its file name, its content type and its bytes as a `File`.

## favicon_base_name

The name, without extension, that the icon of the site of `url` is kept under.

## provider_address

The address the icon of the site of `url` is asked for: LD_FAVICON_PROVIDER with {url} and {domain} filled in.

## find_favicon

The kept icon whose name is `file`, or None.

## find_favicon_of_site

The kept icon of the site named `base`, whatever its extension, or None.

## keep_favicon

Keeps an icon for the site named `base`; its extension comes from the content type exactly as sent; one with no extension (a type with a parameter, an unknown type) is named `<base>None` and served as `application/octet-stream`, as linkding does.

WORKAROUND(GAP-076): no unit test; a test block cannot make a File, the favicon checks of parity cover it: `test_a_bookmark_gets_the_favicon_of_its_site` (the name and the `.png` extension of the content type, served by its file), `test_another_bookmark_of_the_same_site_shares_the_file` (found by the site) and `test_a_favicon_that_is_not_there_is_not_served` (a miss). No check covers an extension other than `.png`.
