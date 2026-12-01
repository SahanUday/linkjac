test "a refusal is an object with its detail alone" {
    assert refusal_body(not_found) == "{\"detail\": \"Not found.\"}";
}
