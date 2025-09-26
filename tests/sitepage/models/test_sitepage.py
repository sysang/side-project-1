import pytest

from sitepage.models import SitePage

from tests.sitepage.models.data.page_body_raw_value import body_value


@pytest.mark.django_db
def test_get_block_from_body_value():
    block_type = 'medium_gpt_content'
     
    blocks = SitePage._get_block_from_body_value(SitePage, body_value, block_type)
    blocks = list(blocks)

    expected = [
        '15f18e66-ab03-4606-8a26-8605d19303d8',
        '53953a52-1c49-4b6c-b8bc-5da20571c528',
    ]

    assert blocks[0]['id'] == expected[0]
    assert blocks[1]['id'] == expected[1]
