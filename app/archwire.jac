graph layers {
    layer domain { core.* | search.* | netscape.*; }

    layer service { admin; }

    layer client { cli; }

    layer web {
        web_list
            | web_form
            | web_tags
            | web_actions
            | web_bulk
            | web_settings
            | settings_specs
            | profile_settings
            | tag_suggestions;
    }

    layer ui { ui.*; }

    layer pages { pages.*; }

    layer net { net.*; }

    layer background { favicon_job | snapshot_job | background; }

    layer rest {
        rest
            | rest_assets
            | rest_static
            | rest_check
            | rest_call
            | rest_reply
            | rest_forms
            | rest_paging
            | rest_tags
            | rest_bookmarks
            | rest_user;
    }
}

graph spaces {
    space api: native {
        core.*
            | net.*
            | search.*
            | settings_specs
            | profile_settings
            | netscape.*
            | favicon_job
            | snapshot_job
            | background
            | rest_assets
            | rest_static
            | web_settings
            | rest_check
            | admin
            | web_list
            | web_form
            | tag_suggestions
            | web_tags
            | web_actions
            | web_bulk
            | rest
            | rest_call
            | rest_reply
            | rest_forms
            | rest_paging
            | rest_tags
            | rest_bookmarks
            | rest_user;
    }

    space site: browser { pages.* | ui.*; }

    space cli: native { entry cli; }

    app api { run api; serve site; }
    app cli { run cli; }
}

graph import {
    edge Exposes: domain --> rest | service | web;
    edge Reads: net --> rest | web;
    edge Describes: domain --> net;
    edge Keeps: domain --> background;
    edge Fetches: net --> background;
    edge Shows: web --> ui;
    edge Builds: ui --> pages;
    edge Calls: service --> client;

    core.clock ++> core.tags | core.bookmarks { now_utc }
    core.ids ++> core.tags { next_tag_id }
    core.ids ++> core.bookmarks { next_bookmark_id }
    core.urls ++> core.bookmarks { normalize_url }
    core.tags ++> core.bookmarks { Tag, find_or_make_tag, parse_tag_string, name_key }
    core.tags ++> search.matching { name_key }
    core.bookmarks ++> search.matching { Bookmark, tag_names_of }
    search.matching ++> search.expression | search.query { has_text, has_tag }
    core.bookmarks ++> search.query {
        Bookmark,
        BookmarkDraft,
        create_bookmark,
        set_archived,
        list_bookmarks,
        tag_names_of,
    }

    core.bookmarks ++> rest_forms { Bookmark, BookmarkDraft, tag_names_of }
    core.tags ++> rest_forms { Tag }
    core.urls ++> rest_forms { is_valid_url }
    rest_call ++> rest_paging { ApiCall, query_value }
    rest_call ++> rest_tags { ApiCall, body_object, id_in_path }
    rest_call ++> rest_bookmarks { ApiCall, body_object, id_in_path, query_value }
    rest_reply ++> rest_tags | rest_bookmarks {
        ApiReply,
        reply_not_allowed,
        reply_bad_body,
        reply_json,
        reply_detail,
        reply_empty,
        reply_field_errors,
        reply_not_found,
    }
    rest_forms ++> rest_tags { tag_json }
    core.profiles ++> rest_forms { UserProfile }
    rest_forms ++> rest_bookmarks { DraftReading, bookmark_json, read_draft }
    rest_paging ++> rest_tags | rest_bookmarks { window_of, page_of, shown_by }
    core.tags ++> rest_tags { find_tag_by_id, list_tags, delete_tag, find_or_make_tag }
    core.bookmarks ++> rest_bookmarks {
        Bookmark,
        BookmarkDraft,
        create_bookmark,
        set_archived,
        update_bookmark,
        delete_bookmark,
        find_bookmark,
        draft_of,
        list_bookmarks,
    }
    core.bookmarks ++> search.expression { Bookmark, BookmarkDraft, create_bookmark, tag_names_of }
    search.expression ++> search.query { parse_expression, node_matches }
    search.query ++> rest_bookmarks {
        BookmarkFilter,
        search_bookmarks,
        search_many,
        with_search_settings,
    }
    core.profiles ++> rest_bookmarks { profile_of, find_profile }
    core.clock ++> search.query { read_instant }
    core.tags ++> netscape.parser { parse_tag_string }
    core.urls ++> netscape.parser { normalize_url }
    core.clock ++> netscape.exporter { epoch_of, read_epoch }
    core.bookmarks ++> netscape.exporter {
        Bookmark,
        BookmarkDraft,
        create_bookmark,
        set_archived,
        tag_names_of,
    }
    netscape.parser ++> netscape.exporter { archived_marker }
    netscape.parser ++> netscape.importer { NetscapeBookmark, parse_netscape }
    core.urls ++> netscape.importer { is_valid_url }
    core.clock ++> netscape.importer { read_epoch, epoch_of, now_utc }
    core.tags ++> netscape.importer { find_or_make_tag, find_tag, name_key }
    core.bookmarks ++> netscape.importer {
        Bookmark,
        BookmarkDraft,
        Tagged,
        create_bookmark,
        find_existing,
        delete_bookmark,
        tag_names_of,
    }
    netscape.exporter ++> netscape.importer { export_netscape }
    netscape.importer ++> admin { import_netscape }
    netscape.exporter ++> admin { export_netscape }
    core.bookmarks ++> core.bulk_changes {
        Bookmark,
        BookmarkDraft,
        create_bookmark,
        find_bookmark,
        delete_bookmark,
        set_tags,
        tag_names_of,
        touch,
    }
    core.tags ++> core.bulk_changes { find_or_make_tag, find_tag, parse_tag_string, name_key }
    core.bulk_changes ++> web_bulk { change_bookmarks }
    core.bookmarks ++> web_bulk {
        Bookmark,
        BookmarkDraft,
        create_bookmark,
        find_bookmark,
        tag_names_of,
        touch,
    }
    web_list ++> web_bulk { matches_of }
    net.website ++> web_bulk { load_website_metadata }
    core.assets ++> web_bulk { request_snapshot }
    core.assets ++> web_list { snapshots_enabled }
    web_bulk ++> ui.bookmark_list { bulk_edit }
    core.bookmarks ++> admin { list_bookmarks }
    admin ++> cli { import_bookmarks, export_bookmarks }
    core.bookmarks ++> net.website { Bookmark }
    core.bookmarks ++> background { Bookmark, list_bookmarks }
    core.profiles ++> background { find_profile }
    core.favicons ++> background {
        favicon_base_name,
        provider_address,
        find_favicon_of_site,
        keep_favicon,
    }
    favicon_job ++> background { load_favicon }
    snapshot_job ++> background { load_snapshot }
    net.fetch ++> snapshot_job { fetch_page }
    core.bookmarks ++> core.assets { Asset, HasAsset, Bookmark, touch }
    core.ids ++> core.assets { next_asset_id }
    core.clock ++> core.assets { now_utc }
    core.profiles ++> core.assets { profile_of }
    core.assets ++> background { Asset, assets_of, complete_snapshot, fail_snapshot }
    core.assets ++> rest_bookmarks { ask_for_snapshot, assets_of }
    core.assets ++> rest_assets { Asset, assets_of, find_asset, delete_asset }
    core.bookmarks ++> rest_assets { Bookmark }
    rest_call ++> rest_assets { ApiCall, id_in_path }
    rest_paging ++> rest_assets { window_of, page_of, shown_by }
    rest_forms ++> rest_assets { iso_utc }
    rest_reply ++> rest_assets {
        ApiReply,
        reply_detail,
        reply_json,
        reply_empty,
        reply_not_allowed,
        reply_file,
        reply_not_found,
    }
    rest_assets ++> rest_bookmarks { assets_route }
    core.favicons ++> rest_static { find_favicon, favicon_path }
    rest_reply ++> rest_static { ApiReply, reply_not_allowed, reply_not_found, reply_file }
    rest_static ++> rest { static_route }
    core.profiles ++> web_settings { profile_of }
    core.profiles ++> profile_settings { UserProfile, set_custom_css }
    profile_settings ++> web_settings { profile_values, apply_settings }
    settings_specs ++> web_settings { SettingSpec, setting_specs }
    netscape.importer ++> web_settings { import_netscape }
    netscape.exporter ++> web_settings { export_netscape }
    core.bookmarks ++> web_settings { list_bookmarks }
    core.clock ++> web_settings { now_utc }
    settings_specs ++> profile_settings { setting_specs }
    net.address_guard ++> net.fetch { checked_addresses }
    net.fetch ++> net.website { fetch_page }
    net.website ++> rest_check { load_website_metadata }
    net.website ++> rest_bookmarks { enhance_with_website_metadata }
    rest_call ++> rest_check { ApiCall, query_value }
    rest_reply ++> rest_check { ApiReply, reply_not_allowed, reply_json }
    core.bookmarks ++> rest_check { find_existing }
    rest_forms ++> rest_check { bookmark_json }
    rest_check ++> rest_bookmarks { check_route }
    rest_call ++> rest_user { ApiCall }
    rest_reply ++> rest_user { ApiReply, reply_not_allowed, reply_json, reply_not_found }
    rest_forms ++> rest_user { profile_json }
    core.profiles ++> rest_user { profile_of }
    rest_user ++> rest { user_route }
    rest_call ++> rest { make_call }
    rest_reply ++> rest { ApiReply, reply_detail, reply_not_found }
    rest_tags ++> rest { tags_route }
    rest_bookmarks ++> rest { bookmarks_route, shared_route }
    core.bookmarks ++> web_list { Bookmark, tag_names_of, BookmarkDraft, create_bookmark }
    core.tags ++> web_list { name_key }
    core.profiles ++> web_list { profile_of, UserProfile }
    core.profiles ++> search.query { UserProfile }
    core.favicons ++> rest_forms | rest { favicon_path }
    search.query ++> web_list { BookmarkFilter, search_bookmarks, with_search_settings }
    web_list ++> ui.bookmark_list { bookmark_page, ListPage, ListedBookmark, SearchChoices }
    web_settings ++> ui.bookmark_list { save_search_preferences }
    ui.search_preferences ++> ui.bookmark_list { SearchPreferences }
    core.urls ++> web_form { is_valid_url }
    core.urls ++> tag_suggestions { is_valid_url }
    core.tags ++> tag_suggestions { list_tags, parse_tag_string, name_key }
    core.bookmarks ++> web_form {
        BookmarkDraft,
        create_bookmark,
        find_bookmark,
        update_bookmark,
        tag_names_of,
    }
    web_form ++> ui.bookmark_form { save_bookmark }
    tag_suggestions ++> ui.suggested_tags { suggest_tags, suggestions_offered }
    ui.suggested_tags ++> ui.bookmark_form { SuggestedTags }
    web_form ++> ui.bookmark_edit { bookmark_fields }
    web_form ++> ui.bookmark_new { bookmark_fields }
    ui.bookmark_new ++> pages.bookmarks.new { NewBookmark }
    core.profiles ++> web_form { profile_of }
    core.bookmarks ++> web_actions {
        BookmarkDraft,
        create_bookmark,
        find_bookmark,
        set_archived,
        mark_read,
        stop_sharing,
        delete_bookmark,
    }
    web_actions ++> ui.bookmark_list {
        archive_bookmark,
        remove_bookmark,
        mark_bookmark_read,
        unshare_bookmark,
    }
    ui.bulk_edit_bar ++> ui.bookmark_list { BulkEditBar, bulk_action_options }
    ui.confirm_removal ++> ui.bookmark_list | ui.tag_table { ConfirmRemoval }
    ui.site_nav ++> ui.bookmark_list | ui.tag_table | ui.bookmark_edit | pages.bookmarks.new | pages.settings.general {
        SiteNav,
    }
    ui.bookmark_list ++> pages.bookmarks.index { BookmarkList }
    ui.bookmark_edit ++> pages.bookmarks.index { EditBookmark }
    web_settings ++> ui.settings_form {
        read_settings,
        save_settings,
        import_from_page,
        export_for_page,
    }
    settings_specs ++> ui.settings_form { SettingSpec }
    ui.settings_form ++> pages.settings.general { SettingsForm }
    ui.bookmark_form ++> ui.bookmark_new | ui.bookmark_edit { BookmarkForm }
    core.tags ++> web_tags {
        find_tag,
        find_tag_by_id,
        find_or_make_tag,
        list_tags,
        delete_tag,
        rename_tag,
        sanitize_tag_name,
        name_key,
    }
    core.bookmarks ++> web_tags { tag_counts }
    web_tags ++> ui.tag_table { tag_table, remove_tag, TagTable as TagPage }
    web_tags ++> ui.tag_dialog { tag_name, save_tag }
    ui.tag_table ++> pages.tags.index { TagTable }
    ui.tag_dialog ++> pages.tags.index { TagDialog }
}
