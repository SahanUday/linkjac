# favicons

Favicons: a site's icon, kept once under a name made from the site's address and shared by every bookmark of the site, as linkding keeps them.

## favicon_path

WORKAROUND(GAP-066): code cannot read the setting that names this path.

The path a kept icon is served under; `static_prefix` in jac.toml has to name the same one.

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

Keeps an icon for the site named `base`; its extension comes from the content type.

WORKAROUND(GAP-076): no unit test; a test block cannot make a File, the favicon checks of parity cover it.
