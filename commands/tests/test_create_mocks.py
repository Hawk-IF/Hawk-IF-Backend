from collections.abc import Iterator

import pytest
from faker import Faker
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from account.groups import SystemGroups
from account.models import Group, User, UserGroups
from commands.create_mocks import (
    DEFAULT_QUANTITIES,
    create_mock_data,
    read_quantities,
)
from organization.models import Campus, Floor, Institution, Section


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as test_session:
        yield test_session
    SQLModel.metadata.drop_all(engine)
    engine.dispose()


def test_read_quantities_uses_defaults_and_accepts_zero() -> None:
    answers = iter(["", "0", "2", "3", "4"])

    quantities = read_quantities(lambda _: next(answers))

    assert quantities == {
        "institutions": DEFAULT_QUANTITIES["institutions"],
        "campuses": 0,
        "sections": 2,
        "floors": 3,
        "users": 4,
    }


def test_read_quantities_retries_invalid_values(capsys: pytest.CaptureFixture[str]) -> None:
    answers = iter(["invalid", "-1", "0", "0", "0", "0", "0"])

    quantities = read_quantities(lambda _: next(answers))

    assert quantities["institutions"] == 0
    assert capsys.readouterr().out.count("Informe um número inteiro") == 2


def test_create_mock_data_populates_all_models(
    session: Session,
    faker: Faker,
) -> None:
    quantities = {
        "institutions": 2,
        "campuses": 3,
        "sections": 2,
        "floors": 4,
        "users": 3,
    }
    session.add_all(Group(name=group.value) for group in SystemGroups)
    session.flush()

    created = create_mock_data(session, quantities, faker)

    assert {
        **quantities,
        "user_groups": created["user_groups"],
    } == created
    assert len(session.exec(select(Institution)).all()) == 2
    campuses = session.exec(select(Campus)).all()
    sections = session.exec(select(Section)).all()
    floors = session.exec(select(Floor)).all()
    users = session.exec(select(User)).all()
    user_groups = session.exec(select(UserGroups)).all()

    assert len(campuses) == 3
    assert len(sections) == 2
    assert len(floors) == 4
    assert len(session.exec(select(Group)).all()) == len(SystemGroups)
    assert len(users) == 3
    assert 3 <= len(user_groups) <= 6
    assert all(campus.institution_id for campus in campuses)
    assert all(section.campus_id for section in sections)
    assert all(floor.section_id for floor in floors)
    assert all(user.campus_id for user in users)
    links_per_user = {
        user.id: sum(link.user_id == user.id for link in user_groups)
        for user in users
    }
    assert all(1 <= link_count <= 2 for link_count in links_per_user.values())
    assert all(
        session.get(Group, link.group_id).name
        in {group.value for group in SystemGroups}
        for link in user_groups
    )


def test_create_mock_data_requires_parents_before_writing(session: Session) -> None:
    quantities = dict.fromkeys(DEFAULT_QUANTITIES, 0)
    quantities["campuses"] = 1

    with pytest.raises(ValueError, match="instituições"):
        create_mock_data(session, quantities)

    assert session.exec(select(Institution)).all() == []
    assert session.exec(select(Campus)).all() == []


def test_create_mock_data_does_not_create_groups(
    session: Session,
    faker: Faker,
) -> None:
    quantities = dict.fromkeys(DEFAULT_QUANTITIES, 0)

    create_mock_data(session, quantities, faker)

    assert session.exec(select(Group)).all() == []


def test_create_mock_data_requires_existing_system_groups_for_users(
    session: Session,
) -> None:
    quantities = dict.fromkeys(DEFAULT_QUANTITIES, 0)
    quantities["institutions"] = 1
    quantities["campuses"] = 1
    quantities["users"] = 1

    with pytest.raises(ValueError, match="SystemGroups"):
        create_mock_data(session, quantities)

    assert session.exec(select(Institution)).all() == []
