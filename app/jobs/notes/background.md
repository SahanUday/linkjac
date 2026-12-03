# background

Background work: the scheduled function that starts the jobs bookmarks are waiting for and keeps what finished jobs gave, and the hourly sweep that frees files no node holds.

## run_background_work

Starts the jobs bookmarks are waiting for (an icon for a site, a snapshot for a pending asset), keeps what finished jobs gave, and gives bookmarks the icon of their site.

## sweep_files

Frees the bytes of files no kept node holds (a removed asset's snapshot); `File` bytes go only with a sweep, an hour after the last node let go.
