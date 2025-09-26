function parseTemplateVariables(template) {
    if (!template) {
        return [];
    }
    const regexp = /\$([A-Z]|\d)+/g;
    const matched = [...template.matchAll(regexp)]
    
    return matched.map((item) => item[0])
}

function __testParseTemplateVariables__(){
    const assert = require('node:assert/strict');
    let tpl1, variables;

    tpl1 = 'Ut nam error quando nostro, $KEYWORD1 per euripidis laboramus an.';
    variables = parseTemplateVariables(tpl1);
    assert.deepStrictEqual(variables, ['$KEYWORD1']);

    tpl1 = '$K1234 Ut nam error quando nostro, $KEYWORD1 per euripidis laboramus an $kEYWORD2.';
    variables = parseTemplateVariables(tpl1);
    assert.deepStrictEqual(variables, [ '$K1234', '$KEYWORD1']);
    
    tpl1 = 'Ut nam error quando nostro, per euripidis laboramus an.';
    variables = parseTemplateVariables(tpl1);
    assert.deepStrictEqual(variables, []);
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

if (typeof process != 'undefined') {
    __testParseTemplateVariables__();
}
