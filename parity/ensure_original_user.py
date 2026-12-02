"""Creates the parity users and their API tokens in the original linkding and prints TOKEN=<key>, TOKEN_OTHER=<key>, TOKEN_JOBS=<key>, TOKEN_SHARING=<key> and TOKEN_SETTINGS=<key>. Run through manage.py shell."""

from bookmarks.models import ApiToken
from django.contrib.auth import get_user_model

# parity4 is the one account with sharing on: the shared marks of the lists are checked with it, and no other check sees a shared list.
# parity5 is the account the settings page checks change and put back; no other check uses it.
# parity3 is the one account the background-job checks use, so no other check sees a favicon or a snapshot appear.
for name, label in (("parity", "TOKEN"), ("parity2", "TOKEN_OTHER"), ("parity3", "TOKEN_JOBS"), ("parity4", "TOKEN_SHARING"), ("parity5", "TOKEN_SETTINGS")):
    user, _ = get_user_model().objects.get_or_create(username=name, defaults={"is_superuser": True, "is_staff": True})
    user.set_password("parity-pass")
    user.save()
    user.profile.enable_favicons = name == "parity3"
    user.profile.enable_automatic_html_snapshots = name == "parity3"
    user.profile.enable_sharing = name == "parity4"
    user.profile.save()
    token = ApiToken.objects.filter(user=user, name="parity").first() or ApiToken.objects.create(user=user, name="parity")
    print(f"{label}={token.key}")
