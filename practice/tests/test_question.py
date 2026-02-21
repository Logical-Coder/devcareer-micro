import pytest
from practice.models import Question

@pytest.mark.django_db
def test_create_question():
    q = Question.objects.create(title="Test", difficulty="easy")
    assert q.id is not None