# clock

Clock: the one place the current time is read, in the form the store can keep.

## now_utc

The current UTC time without a time zone.

WORKAROUND(GAP-029): a time-zone-aware datetime in a node field is rejected by a served app, so times are naive UTC.

## read_instant

A time written as ISO 8601 (with a Z or an offset, or none, meaning UTC) as naive UTC, or None when it is not one.

## epoch_of

A time as whole seconds since 1970-01-01 UTC, the way Netscape files write dates.

## read_epoch

A time written as seconds since 1970 as naive UTC; a value too large for seconds is tried as milliseconds, then microseconds. None when it is not a whole number or fits none of them.

WORKAROUND(GAP-041): int is 64-bit, so a longer number raises here; it is no date, what the original does was not run.
