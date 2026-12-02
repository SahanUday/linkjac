# web_settings

Web settings: changing the signed-in caller's own profile, from the settings page when there is one.

## change_profile

Turns the caller's favicons, automatic page snapshots and sharing on or off; true when it was saved.

## save_search_preferences

Keeps the sort and the two filters as the caller's defaults for the lists; true when saved.

## SettingsPage

What the settings page is drawn from: the fields, and the caller's value of each as the strings of a form.

## read_settings

The fields and the caller's values.

## save_settings

Keeps the caller's values from the form if every one is good; the answer is empty or says what was wrong.

## ExportedFile

The export as a file to download, with the name linkding gives it.

## import_from_page

Imports the Netscape file the caller chose; the answer is the lines the page shows: the count that went in and, if some did not, the count that did not, or why nothing was imported.

WORKAROUND(GAP-076): no unit test; a test block cannot make or read a `File`, so the browser checks cover it.

## export_for_page

The caller's bookmarks as a file of Netscape text.

WORKAROUND(GAP-076): no unit test, for the same reason.
