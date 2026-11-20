import logging
import random
import sys
import uuid
from collections import defaultdict
from collections.abc import Callable, Mapping
from pathlib import Path

from faker import Faker
from sqlmodel import Session, select

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from account.groups import SystemGroups
from account.models import Group, User, UserGroups
from organization.models import Campus, Floor, Institution, Section

DEFAULT_QUANTITIES: dict[str, int] = {
    "institutions": 5,
    "campuses": 5,
    "sections": 5,
    "floors": 5,
    "users": 5,
}

MODEL_PROMPTS: dict[str, str] = {
    "institutions": "Instituições",
    "campuses": "Campi",
    "sections": "Seções",
    "floors": "Andares",
    "users": "Usuários",
}

logger = logging.getLogger(__name__)


def read_quantities(
    input_fn: Callable[[str], str] | None = None,
) -> dict[str, int]:
    prompt_input = input if input_fn is None else input_fn
    quantities: dict[str, int] = {}

    for model_key, model_name in MODEL_PROMPTS.items():
        default = DEFAULT_QUANTITIES[model_key]
        while True:
            answer = prompt_input(
                f"Quantidade de {model_name} (padrão: {default}): "
            ).strip()
            if not answer:
                quantities[model_key] = default
                break

            try:
                quantity = int(answer)
            except ValueError:
                print("Informe um número inteiro maior ou igual a zero.")
                continue

            if quantity < 0:
                print("Informe um número inteiro maior ou igual a zero.")
                continue

            quantities[model_key] = quantity
            break

    return quantities


def _validate_quantities(quantities: Mapping[str, int]) -> None:
    missing = set(DEFAULT_QUANTITIES) - quantities.keys()
    if missing:
        raise ValueError(f"Quantidades não informadas: {', '.join(sorted(missing))}")

    for model_key in DEFAULT_QUANTITIES:
        quantity = quantities[model_key]
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            raise ValueError(
                f"A quantidade de {MODEL_PROMPTS[model_key]} deve ser "
                "um inteiro maior ou igual a zero."
            )


def _require_available_parents(
    quantity: int,
    parents: list[object],
    parent_name: str,
    child_name: str,
) -> None:
    if quantity and not parents:
        raise ValueError(
            f"Não há {parent_name} disponíveis para criar {child_name}. "
            f"Crie {parent_name} ou escolha 0 para {child_name}."
        )


def create_mock_data(
    session: Session,
    quantities: Mapping[str, int],
    faker: Faker | None = None,
) -> dict[str, int]:
    _validate_quantities(quantities)
    data_faker = faker or Faker("pt_BR")
    token = uuid.uuid4().hex[:8].upper()

    existing_institutions = list(session.exec(select(Institution)).all())
    existing_campuses = list(session.exec(select(Campus)).all())
    existing_sections = list(session.exec(select(Section)).all())
    existing_floors = list(session.exec(select(Floor)).all())
    system_group_names = [group.value for group in SystemGroups]
    system_groups = list(
        session.exec(select(Group).where(Group.name.in_(system_group_names))).all()
    )

    institutions = [
        Institution(
            name=f"{data_faker.company()} Mock {token}-{index}",
            acronym=f"I{token}{index}",
        )
        for index in range(quantities["institutions"])
    ]
    institution_options = [*existing_institutions, *institutions]
    _require_available_parents(
        quantities["campuses"], institution_options, "instituições", "campi"
    )

    campuses = [
        Campus(
            name=f"{data_faker.city()} Mock {token}-{index}",
            acronym=f"C{token}{index}",
            institution_id=institution_options[index % len(institution_options)].id,
        )
        for index in range(quantities["campuses"])
    ]
    campus_options = [*existing_campuses, *campuses]
    _require_available_parents(
        quantities["sections"], campus_options, "campi", "seções"
    )
    _require_available_parents(
        quantities["users"], campus_options, "campi", "usuários"
    )

    sections = [
        Section(
            name=f"{data_faker.word().title()} Mock {token}-{index}",
            campus_id=campus_options[index % len(campus_options)].id,
        )
        for index in range(quantities["sections"])
    ]
    section_options = [*existing_sections, *sections]
    _require_available_parents(
        quantities["floors"], section_options, "seções", "andares"
    )

    next_floor_by_section: dict[uuid.UUID, int] = defaultdict(lambda: 1)
    for floor in existing_floors:
        next_floor_by_section[floor.section_id] = max(
            next_floor_by_section[floor.section_id], floor.number + 1
        )
    floors: list[Floor] = []
    for index in range(quantities["floors"]):
        section = section_options[index % len(section_options)]
        floor_number = next_floor_by_section[section.id]
        floors.append(Floor(number=floor_number, section_id=section.id))
        next_floor_by_section[section.id] += 1

    if quantities["users"] and not system_groups:
        raise ValueError(
            "Nenhum grupo definido em SystemGroups foi encontrado no banco. "
            "Inicie a aplicação para cadastrar os grupos de sistema antes de "
            "criar usuários de mock."
        )
    users = [
        User(
            name=data_faker.name(),
            registration=f"MOCK-{token}-{index}",
            email=f"mock.{token.lower()}.{index}@example.test",
            is_staff=False,
            campus_id=campus_options[index % len(campus_options)].id,
        )
        for index in range(quantities["users"])
    ]
    user_groups = []
    for user in users:
        group_count = random.randint(1, min(2, len(system_groups)))
        user_groups.extend(
            UserGroups(user_id=user.id, group_id=group.id)
            for group in random.sample(system_groups, group_count)
        )

    session.add_all(institutions)
    session.flush()
    session.add_all(campuses)
    session.flush()
    session.add_all(sections)
    session.flush()
    session.add_all(floors)
    session.add_all(users)
    session.flush()
    session.add_all(user_groups)
    session.flush()

    return {
        **{
            model_key: quantities[model_key]
            for model_key in DEFAULT_QUANTITIES
        },
        "user_groups": len(user_groups),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    quantities = read_quantities()

    from configs.database import engine

    try:
        with Session(engine) as session:
            try:
                created_counts = create_mock_data(session, quantities)
                session.commit()
            except Exception:
                session.rollback()
                raise
    except Exception:
        logger.exception("Não foi possível criar os dados de mock.")
        raise SystemExit(1) from None

    for model_key, model_name in MODEL_PROMPTS.items():
        print(f"{model_name}: {created_counts[model_key]} criado(s)")
    print(f"Vínculos entre usuários e grupos: {created_counts['user_groups']} criado(s)")
    print("Dados de mock criados com sucesso.")


if __name__ == "__main__":
    main()
