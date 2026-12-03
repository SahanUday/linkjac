import from datetime { datetime }
def now_utc -> datetime;
def read_instant(text: str) -> datetime | None;
def epoch_of(stamp: datetime) -> int;
def read_epoch(text: str) -> datetime | None;
