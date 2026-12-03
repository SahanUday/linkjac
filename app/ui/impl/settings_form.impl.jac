impl SettingField(
    spec: SettingSpec, value: str, off: bool, hidden: bool, on_change: Callable[[str, str], None]
) -> JsxElement {
    field_id = "id_" + spec.name;
    return <div key={spec.name} hidden={hidden} className="setting">
        {[
            <span key="caption" className="caption">{spec.caption}</span>
            for _ in range(1)
            if spec.caption != ""
        ]}
        {[
            <div key="select">
                <label htmlFor={field_id}>{spec.label}</label>
                <select
                    id={field_id}
                    value={value}
                    onChange={lambda (e: any) { on_change(spec.name, e.target.value); }}
                >{[<option key={o[0]} value={o[0]}>{o[1]}</option> for o in spec.options]}</select>
            </div>
            for _ in range(1)
            if spec.kind == "select"
        ]}
        {[
            <div key="number">
                <label htmlFor={field_id}>{spec.label}</label>
                <input
                    id={field_id}
                    type="number"
                    value={value}
                    onInput={lambda (e: any) { on_change(spec.name, e.target.value); }}
                />
            </div>
            for _ in range(1)
            if spec.kind == "number"
        ]}
        {[
            <div key="check">
                <label className="check">
                    <input
                        id={field_id}
                        type="checkbox"
                        checked={value == "on"}
                        disabled={off}
                        onChange={lambda (e: any) { on_change(spec.name, "on" if e.target.checked else ""); }}
                    />
                    {spec.label}
                </label>
            </div>
            for _ in range(1)
            if spec.kind == "check"
        ]}
        {[
            <details key="text" open={value != ""}>
                <summary>{spec.label}</summary>
                <label htmlFor={field_id}>{spec.label}</label>
                <textarea
                    id={field_id}
                    value={value}
                    onInput={lambda (e: any) { on_change(spec.name, e.target.value); }}
                />
            </details>
            for _ in range(1)
            if spec.kind == "text"
        ]}
        {[<div key="help" className="help">{spec.help}</div> for _ in range(1) if spec.help != ""]}
    </div>;
}

impl SettingsForm -> JsxElement {
    has specs: list[SettingSpec] = [];
    has values: dict[str, str] = {};
    has ready: bool = False;
    has saying: list[str] = [];
    has problem: str = "";
    has import_said: list[str] = [];
    has chosen: File | None = None;
    has map_private: bool = False;
    has picker: int = 0;

    async can with entry {
        if await sign_in() {
            page = await read_settings();
            specs = page.specs;
            values = page.values;
            ready = True;
        }
    }

    def change(name: str, value: str) {
        fresh = dict(values);
        fresh[name] = value;
        if name == "enable_sharing" and value == "" {
            fresh["enable_public_sharing"] = "";
            fresh["default_mark_shared"] = "";
        }
        values = fresh;
    }

    async def save(e: any) {
        e.preventDefault();
        said = await save_settings(values);
        if said == "" {
            saying = ["Profile updated"];
            problem = "";
        } else {
            saying = ["Profile update failed, check the form below for errors"];
            problem = said;
        }
    }

    async def upload(e: any) {
        e.preventDefault();
        import_said = await import_from_page(chosen, map_private);
        chosen = None;
        map_private = False;
        picker += 1;
    }

    async def download(e: any) {
        e.preventDefault();
        made = await export_for_page();
        link = document.createElement("a");
        link.href = made.file.url();
        link.download = made.name;
        link.click();
    }

    def hidden_field(name: str) -> bool {
        return name == "bookmark_description_max_lines"
            and values.get("bookmark_description_display", "inline") != "separate";
    }

    return <div>
        {[
            <section key="settings" aria-label="Settings form" className="settings">
                <form onSubmit={save} className="stack">
                    <h2>Profile</h2>
                    {[<p key={s}>{s}</p> for s in saying]}
                    {[
                        <p key="problem" role="alert">{problem}</p>
                        for _ in range(1)
                        if problem != ""
                    ]}
                    {[
                        <SettingField
                            key={s.name}
                            spec={s}
                            value={values.get(s.name, "")}
                            off={s.name in ["enable_public_sharing", "default_mark_shared"] and values.get("enable_sharing", "") != "on"}
                            hidden={hidden_field(s.name)}
                            on_change={change}
                        />
                        for s in specs
                    ]}
                    <button type="submit" className="primary">Save</button>
                </form>
                <h2>Import</h2>
                <p>
                    Import bookmarks and tags in the Netscape HTML format. This will execute a sync where new bookmarks are added and existing ones are updated.
                </p>
                {[<p key={s}>{s}</p> for s in import_said]}
                <form onSubmit={upload} className="stack">
                    <input
                        key={picker}
                        type="file"
                        onChange={lambda (e: any) { chosen = File(e.target.files[0]) if len(e.target.files) > 0 else None; }}
                    />
                    <label className="check"><input
                            id="import_map_private_flag"
                            type="checkbox"
                            checked={map_private}
                            onChange={lambda (e: any) { map_private = e.target.checked; }}
                        />
                        Import public bookmarks as shared
                    </label>
                    <div className="help">
                        When importing bookmarks from a service that supports marking bookmarks as public or private (using the PRIVATE attribute), enabling this option will import all bookmarks that are marked as not private as shared bookmarks. Otherwise, all bookmarks will be imported as private bookmarks.
                    </div>
                    <button type="submit" className="primary">Upload</button>
                </form>
                <h2>Export</h2>
                <p>Export all bookmarks in Netscape HTML format.</p>
                <a href="#" onClick={download}>Download (.html)</a>
                <h2>About</h2>
                <table className="table about">
                    <tbody>
                        <tr><td>Version</td><td>1.47.0</td></tr>
                        <tr>
                            <td>Links</td>
                            <td>
                                <a href="https://github.com/sissbruecker/linkding">GitHub</a>
                                {" "}
                                <a href="https://linkding.link/">Documentation</a>
                                {" "}
                                <a
                                    href="https://github.com/sissbruecker/linkding/blob/master/CHANGELOG.md"
                                >Changelog</a>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </section>
            for _ in range(1)
            if ready
        ]}
    </div>;
}
