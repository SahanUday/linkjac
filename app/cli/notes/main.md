# main

Command line: the admin commands (import and export of Netscape files), each one a call to the server.

## usage

What the command line asks for: the command and the words after it.

WORKAROUND(GAP-059): the token has to be a session's: an API token opens /api/ only.

## run_import

Read a Netscape file and send it to the server; prints the counts.

## run_export

Write the server's Netscape export to `path`, or to the screen when there is no path.

## run_command

Run the command the arguments name and return the exit status.

WORKAROUND(GAP-040): the original's `import_netscape <file> <user>` names the user; here the signed-in token holder is the user.
