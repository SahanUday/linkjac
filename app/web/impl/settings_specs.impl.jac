impl setting_specs -> list[SettingSpec] {
    return [
        SettingSpec(
            name="theme",
            label="Theme",
            kind="select",
            caption="",
            help="Whether to use a light or dark theme, or automatically adjust the theme based on "
                "your system's settings.",
            options=[["auto", "Auto"], ["light", "Light"], ["dark", "Dark"]],
        ),
        SettingSpec(
            name="bookmark_date_display",
            label="Bookmark date format",
            kind="select",
            caption="",
            help="Whether to show bookmark dates as relative (how long ago), or as absolute dates. "
                "Alternatively the date can be hidden.",
            options=[["relative", "Relative"], ["absolute", "Absolute"], ["hidden", "Hidden"]],
        ),
        SettingSpec(
            name="bookmark_description_display",
            label="Bookmark description",
            kind="select",
            caption="",
            help="Whether to show bookmark descriptions and tags in the same line, or as separate "
                "blocks.",
            options=[["inline", "Inline"], ["separate", "Separate"]],
        ),
        SettingSpec(
            name="bookmark_description_max_lines",
            label="Bookmark description max lines",
            kind="number",
            caption="",
            help="Limits the number of lines that are displayed for the bookmark description.",
            options=[],
        ),
        SettingSpec(
            name="display_url",
            label="Show bookmark URL",
            kind="check",
            caption="",
            help="When enabled, this setting displays the bookmark URL below the title.",
            options=[],
        ),
        SettingSpec(
            name="permanent_notes",
            label="Show notes permanently",
            kind="check",
            caption="",
            help="Whether to show bookmark notes permanently, without having to toggle them "
                "individually. Alternatively the keyboard shortcut e can be used to temporarily "
                "show all notes.",
            options=[],
        ),
        SettingSpec(
            name="display_view_bookmark_action",
            label="View",
            kind="check",
            caption="Bookmark actions",
            help="",
            options=[],
        ),
        SettingSpec(
            name="display_edit_bookmark_action",
            label="Edit",
            kind="check",
            caption="",
            help="",
            options=[],
        ),
        SettingSpec(
            name="display_archive_bookmark_action",
            label="Archive",
            kind="check",
            caption="",
            help="",
            options=[],
        ),
        SettingSpec(
            name="display_remove_bookmark_action",
            label="Remove",
            kind="check",
            caption="",
            help="Which actions to display for each bookmark.",
            options=[],
        ),
        SettingSpec(
            name="bookmark_link_target",
            label="Open bookmarks in",
            kind="select",
            caption="",
            help="Whether to open bookmarks a new page or in the same page.",
            options=[["_blank", "New page"], ["_self", "Same page"]],
        ),
        SettingSpec(
            name="items_per_page",
            label="Items per page",
            kind="number",
            caption="",
            help="The number of bookmarks to display per page.",
            options=[],
        ),
        SettingSpec(
            name="sticky_pagination",
            label="Sticky pagination",
            kind="check",
            caption="",
            help="When enabled, the pagination controls will stick to the bottom of the screen, so "
                "that they are always visible without having to scroll to the end of the page "
                "first.",
            options=[],
        ),
        SettingSpec(
            name="collapse_side_panel",
            label="Collapse side panel",
            kind="check",
            caption="",
            help="When enabled, the tags side panel will be collapsed by default to give more "
                "space to the bookmark list. Instead, the tags are shown in an expandable drawer.",
            options=[],
        ),
        SettingSpec(
            name="hide_bundles",
            label="Hide bundles",
            kind="check",
            caption="",
            help="Allows to hide the bundles in the side panel if you don't intend to use them.",
            options=[],
        ),
        SettingSpec(
            name="tag_search",
            label="Tag search",
            kind="select",
            caption="",
            help="In strict mode, tags must be prefixed with a hash character (#). In lax mode, "
                "tags can also be searched without the hash character. Note that tags without the "
                "hash character are indistinguishable from search terms, which means the search "
                "result will also include bookmarks where a search term matches otherwise.",
            options=[["strict", "Strict"], ["lax", "Lax"]],
        ),
        SettingSpec(
            name="legacy_search",
            label="Enable legacy search",
            kind="check",
            caption="",
            help="Since version 1.44.0, linkding has a new search engine that supports logical "
                "expressions (and, or, not). If you run into any issues with the new search, you "
                "can enable this option to temporarily switch back to the old search. Please "
                "report any issues you encounter with the new search on GitHub so they can be "
                "addressed. This option will be removed in a future version.",
            options=[],
        ),
        SettingSpec(
            name="tag_grouping",
            label="Tag grouping",
            kind="select",
            caption="",
            help="In alphabetical mode, tags will be grouped by the first letter. If disabled, "
                "tags will not be grouped.",
            options=[["alphabetical", "Alphabetical"], ["disabled", "Disabled"]],
        ),
        SettingSpec(
            name="auto_tagging_rules",
            label="Auto Tagging",
            kind="text",
            caption="",
            help="Automatically adds tags to bookmarks based on predefined rules. Each line is a "
                "single rule that maps a URL to one or more tags. For example: youtube.com video "
                "reddit.com/r/Music music reddit",
            options=[],
        ),
        SettingSpec(
            name="enable_favicons",
            label="Enable Favicons",
            kind="check",
            caption="",
            help="Automatically loads favicons for bookmarked websites and displays them next to "
                "each bookmark. Enabling this feature automatically downloads all missing "
                "favicons. By default, this feature uses a Google service to download favicons. If "
                "you don't want to use this service, check the options documentation on how to "
                "configure a custom favicon provider. Icons are downloaded in the background, and "
                "it may take a while for them to show up.",
            options=[],
        ),
        SettingSpec(
            name="enable_preview_images",
            label="Enable Preview Images",
            kind="check",
            caption="",
            help="Automatically loads preview images for bookmarked websites and displays them "
                "next to each bookmark. Enabling this feature automatically downloads all missing "
                "preview images.",
            options=[],
        ),
        SettingSpec(
            name="web_archive_integration",
            label="Internet Archive integration",
            kind="select",
            caption="",
            help="Enabling this feature will automatically create snapshots of bookmarked websites "
                "on the Internet Archive Wayback Machine. This allows to preserve, and later "
                "access the website as it was at the point in time it was bookmarked, in case it "
                "goes offline or its content is modified. Please consider donating to the Internet "
                "Archive if you make use of this feature.",
            options=[["disabled", "Disabled"], ["enabled", "Enabled"]],
        ),
        SettingSpec(
            name="enable_sharing",
            label="Enable bookmark sharing",
            kind="check",
            caption="",
            help="Allows to share bookmarks with other users, and to view shared bookmarks. "
                "Disabling this feature will hide all previously shared bookmarks from other "
                "users.",
            options=[],
        ),
        SettingSpec(
            name="enable_public_sharing",
            label="Enable public bookmark sharing",
            kind="check",
            caption="",
            help="Makes shared bookmarks publicly accessible, without requiring a login. That "
                "means that anyone with a link to this instance can view shared bookmarks via the "
                "shared bookmarks page.",
            options=[],
        ),
        SettingSpec(
            name="enable_automatic_html_snapshots",
            label="Automatically create HTML snapshots",
            kind="check",
            caption="",
            help="Automatically creates HTML snapshots when adding bookmarks. Alternatively, when "
                "disabled, snapshots can be created manually in the details view of a bookmark.",
            options=[],
        ),
        SettingSpec(
            name="default_mark_unread",
            label="Create bookmarks as unread by default",
            kind="check",
            caption="",
            help="Sets the default state for the \"Mark as unread\" option when creating a new "
                "bookmark. Setting this option will make all new bookmarks default to unread. This "
                "can be overridden when creating each new bookmark.",
            options=[],
        ),
        SettingSpec(
            name="default_mark_shared",
            label="Create bookmarks as shared by default",
            kind="check",
            caption="",
            help="Sets the default state for the \"Share\" option when creating a new bookmark. "
                "Setting this option will make all new bookmarks default to shared. This can be "
                "overridden when creating each new bookmark.",
            options=[],
        ),
        SettingSpec(
            name="custom_css",
            label="Custom CSS",
            kind="text",
            caption="",
            help="Allows to add custom CSS to the page.",
            options=[],
        ),
    ];
}
