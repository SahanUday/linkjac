import os;

def asked(setting: str, url: str) -> Suggestions {
    os.environ["LINKJAC_TAG_SUGGESTIONS"] = setting;
    os.environ.pop("ANTHROPIC_API_KEY", None);
    return suggest_tags(url, "t", "d", "");
}

test "an answer is offered as tag names, each once, in the user's spelling, without those typed" {
    proposed = [" Machine Learning ", "typed-one", "#jac", "JAC", "docs,web", "lang", "", "#"];
    assert offered_names(proposed, ["Lang", "Docs"], ["Typed-One"]) == [
        "Machine-Learning",
        "jac",
        "Docs",
        "web",
        "Lang",
    ];
}

test "no more than five names are offered, and none too long or broken across lines" {
    proposed = ["x" * 65, "two\nlines", "tab\there", "x" * 64, "b", "c", "d", "e", "f"];
    assert offered_names(proposed, [], []) == ["x" * 64, "b", "c", "d", "e"];
}

test "turned off, and with no address, no model is asked" {
    assert asked("", "https://a.example").problem == not_offered;
    assert asked("no", "https://a.example").problem == not_offered;
    assert not suggestions_offered();
    assert asked("True", "not an address").problem == no_address;
}

test "with no key the page is told only that the model could not be asked" {
    got = asked("True", "https://a.example");
    assert got.problem == not_answered and got.tags == [];
}
