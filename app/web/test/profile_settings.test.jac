test "a profile's values read back as the form that made them" {
    profile = UserProfile();
    values = profile_values(profile);
    assert values["theme"] == "auto" and values["items_per_page"] == "30";
    assert values["display_edit_bookmark_action"] == "on" and values["enable_sharing"] == "";
    assert apply_settings(profile, values) == "";
    assert profile_values(profile) == values;
}

test "a value that is not a choice or is too small keeps nothing" {
    profile = UserProfile();
    values = profile_values(profile);
    values["theme"] = "dark";
    values["items_per_page"] = "9";
    assert apply_settings(profile, values) != "";
    assert profile.theme == "auto";
    values["items_per_page"] = "10";
    values["theme"] = "purple";
    assert apply_settings(profile, values) != "";
    assert profile.items_per_page == 30;
}

test "good values are kept and the custom css gets its hash" {
    profile = UserProfile();
    values = profile_values(profile);
    values["theme"] = "dark";
    values["items_per_page"] = "10";
    values["enable_sharing"] = "on";
    values["custom_css"] = "a{color:red}";
    assert apply_settings(profile, values) == "";
    assert profile.theme == "dark" and profile.items_per_page == 10 and profile.enable_sharing;
    assert profile.custom_css_hash == "d0260dc4c188396e02f19cd5db9edaaf";
}
