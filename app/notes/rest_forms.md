# rest_forms

Forms: the JSON linkding's API shows for a tag and a bookmark, and a bookmark's fields read from a JSON body.

## DraftReading

A bookmark draft read from a body, or the messages for each field that was wrong.

## iso_utc

A UTC time as linkding's API writes it, with six digits of fraction unless it is zero, and a Z.

## archive_url_of

The web archive address linkding shows for a bookmark that has no snapshot of its own.

## tag_json

A tag as the API shows it.

## profile_json

The profile fields the API shows, and the linkding version the port answers as.

## bookmark_json

A bookmark as the API shows it, fields in linkding's order.

## read_draft

`start` with each field the body gives put in its place; a url is required when `url_required`.
