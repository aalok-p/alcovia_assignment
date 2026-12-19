def faqs(result):
    return [entry["faq_id"] for entry in result["data"]["results"]]

def test_reschedule(call):
    ids = faqs(call("search_faqs", "ST004", "teen", query="how do I reschedule a session"))
    assert ids[0] == "F017"
    assert "F002" not in ids

def test_refund(call):
    result = call("search_faqs", "P001", "parent", query="what is the refund policy")
    assert faqs(result) == ["F018"]
    assert "pro-rata" in result["data"]["results"][0]["answer"]

def test_winter(call):
    assert faqs(call("search_faqs", "ST004", "teen", query="winter break")) == ["F016"]

def test_single_word(call):
    assert faqs(call("search_faqs", "ST004", "teen", query="portfolio")) == ["F023"]
    assert faqs(call("search_faqs", "ST004", "teen", query="instalments")) == ["F014"]

def test_ranking(call):
    ids = faqs(call("search_faqs", "ST004", "teen", query="missed session"))
    assert ids[0] == "F005"
    assert len(ids) > 1

def test_internal_answer(call):
    assert faqs(call("search_faqs", "ST004", "teen", query="sign-off")) == []
    assert faqs(call("search_faqs", "C03", "coach", query="sign-off")) == ["F020"]

def test_no_match(call):
    assert faqs(call("search_faqs", "ST004", "teen", query="zzxq")) == []
    assert faqs(call("search_faqs", "ST004", "teen", query="the and of")) == []

def test_bad_query(call):
    assert call("search_faqs", "ST004", "teen", query="   ")["error"]["code"] == "invalid_request"
    assert call("search_faqs", "ST004", "teen", query=5)["error"]["code"] == "invalid_request"
    assert call("search_faqs", "ST004", "teen")["error"]["code"] == "invalid_request"

def test_fields(call):
    results = call("search_faqs", "ST004", "teen", query="mentor")["data"]["results"]
    assert results
    for entry in results:
        assert set(entry) == {"faq_id", "question", "answer", "updated_at"}
