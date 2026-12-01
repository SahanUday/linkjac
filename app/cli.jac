import sys;
import from stdjac { RemoteError }
def usage -> str;
def run_import(path: str, map_private_flag: bool) -> int;
def run_export(path: str) -> int;
def run_command(args: list[str]) -> int;

with entry {
    sys.exit(run_command(sys.argv[1:]));
}
