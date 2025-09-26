from articles.services import llm


def test_compile_prompts():
    templates = [
        """Kan jij je gedragen als een SEO expert en 5 headlines \
uitwerken volgens het AIDA formule omtrent het keyword: $KEYWORD. \
Kan je alleen reageren met 5 headlines $K123?""",
        """Kan jij je gedragen als een SEO expert en 5 headlines \
uitwerken volgens het AIDA formule omtrent het keyword: $KEYWORD. \
Kan je alleen reageren met 5 headlines $ABC?""",
    ]

    variables = [['$KEYWORD', '123'], ['$K123', 'abc'], ['$ABC', 'cdf']]

    expected = [
        """Kan jij je gedragen als een SEO expert en 5 headlines \
uitwerken volgens het AIDA formule omtrent het keyword: 123. \
Kan je alleen reageren met 5 headlines abc?""",
        """Kan jij je gedragen als een SEO expert en 5 headlines \
uitwerken volgens het AIDA formule omtrent het keyword: 123. \
Kan je alleen reageren met 5 headlines cdf?\nHet is erg belangrijk om het begin en \
einde van elk artikel te markeren. Voeg <article> toe voor elk artikel en \
voeg </article> toe na elk artikel. Laat me ook weten wanneer je klaar bent \
met het genereren van alle benodigde artikelen door <end/> af te drukken"""
    ]

    prompts = llm.compile_prompts(templates, variables)

    for exp, act in zip(expected, prompts):
        assert remove_breaklines(exp) == remove_breaklines(act)


def remove_breaklines(text):
    lines = text.splitlines()
    return ' '.join(lines)


def test_compile_articles():
    with open('tests/articles/services/data/generated_content.txt', 'r') as f:
        raw_content = f.read()

    from tests.articles.services.expected.generated_articles import expected
    articles = llm.compile_articles([raw_content])
    
    for i in range(5):
        assert remove_breaklines(expected[i]['headline']) == remove_breaklines(articles[i]['headline'])
        assert remove_breaklines(expected[i]['body']) == remove_breaklines(articles[i]['body'])


def test_compile_headlines():
    with open('tests/articles/services/data/generated_headlines.txt', 'r') as f:
        raw_content = f.read()

    from tests.articles.services.expected.generated_headlines import expected
    headlines = llm.compile_headlines([raw_content])

    for i in range(5):
        assert expected[i] == headlines[i]


def test_check_if_generating_completed():
    with open('tests/articles/services/data/generated_content.txt', 'r') as f:
        completed_content = f.read()

    actual = llm.check_if_generating_completed(completed_content)
    assert True == actual

    with open('tests/articles/services/data/inprogress_content.txt', 'r') as f:
        inprogress_content = f.read()

    actual = llm.check_if_generating_completed(inprogress_content)
    assert False == actual
