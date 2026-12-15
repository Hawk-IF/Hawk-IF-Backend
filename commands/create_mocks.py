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

from api.account.groups import SystemGroups
from api.account.models import Group, User, UserGroups
from api.integrations.models import IntegrationClient
from api.organization.models import Campus, Floor, Institution, Section
from api.rooms.enums import DevicesTypes, RoomsStatus, RoomsTypes
from api.rooms.models import Device, Room
from configs.setup import create_groups

DEFAULT_QUANTITIES: dict[str, int] = {
    "institutions": 5,
    "campuses": 5,
    "sections": 5,
    "floors": 5,
    "users": 5,
    "rooms": 5,
    "devices": 5,
}

MODEL_PROMPTS: dict[str, str] = {
    "institutions": "Instituições",
    "campuses": "Campi por instituição",
    "sections": "Seções por campus",
    "floors": "Andares por seção",
    "users": "Usuários por campus",
    "rooms": "Salas por andar",
    "devices": "Dispositivos por sala",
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
    
    create_groups(session)

    existing_institutions = list(session.exec(select(Institution)).all())
    existing_campuses = list(session.exec(select(Campus)).all())
    existing_sections = list(session.exec(select(Section)).all())
    existing_floors = list(session.exec(select(Floor)).all())
    existing_rooms = list(session.exec(select(Room)).all())
    existing_devices = list(session.exec(select(Device)).all())
    system_group_names = [group.value for group in SystemGroups]
    system_groups = list(
        session.exec(select(Group).where(Group.name.in_(system_group_names))).all()
    )
    if quantities["users"] and not system_groups:
        raise ValueError(
            "Nenhum grupo definido em SystemGroups foi encontrado no banco. "
            "Inicie a aplicação para cadastrar os grupos de sistema antes de "
            "criar usuários de mock."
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

    campuses: list[Campus] = []
    for institution_index, institution in enumerate(institution_options):
        for campus_index in range(quantities["campuses"]):
            campuses.append(
                Campus(
                    name=f"{data_faker.city()} Mock {token}-{institution_index}-{campus_index}",
                    acronym=f"C{token}{institution_index}{campus_index}",
                    institution_id=institution.id,
                )
            )
    campus_options = [*existing_campuses, *campuses]
    _require_available_parents(
        quantities["sections"], campus_options, "campi", "seções"
    )
    _require_available_parents(
        quantities["users"], campus_options, "campi", "usuários"
    )

    sections: list[Section] = []
    for campus_index, campus in enumerate(campus_options):
        for section_index in range(quantities["sections"]):
            sections.append(
                Section(
                    name=f"{data_faker.word().title()} Mock {token}-{campus_index}-{section_index}",
                    campus_id=campus.id,
                )
            )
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
    for section_index, section in enumerate(section_options):
        for _ in range(quantities["floors"]):
            floor_number = next_floor_by_section[section.id]
            floors.append(Floor(number=floor_number, section_id=section.id))
            next_floor_by_section[section.id] += 1
    floor_options = [*existing_floors, *floors]
    floor_campus_ids = {
        floor.id: next(
            section.campus_id
            for section in section_options
            if section.id == floor.section_id
        )
        for floor in floor_options
    }
    _require_available_parents(
        quantities["rooms"], floor_options, "andares", "salas"
    )

    next_room_number_by_floor: dict[uuid.UUID, int] = defaultdict(lambda: 1)
    for room in existing_rooms:
        next_room_number_by_floor[room.floor_id] = max(
            next_room_number_by_floor[room.floor_id], room.number + 1
        )
    rooms: list[Room] = []
    room_types = list(RoomsTypes)
    room_statuses = list(RoomsStatus)
    for floor_index, floor in enumerate(floor_options):
        for room_index in range(quantities["rooms"]):
            room_number = next_room_number_by_floor[floor.id]
            room_type = room_types[
                (floor_index + room_index) % len(room_types)
            ]
            rooms.append(
                Room(
                    name=f"Sala Mock {token}-{floor_index}-{room_index}",
                    number=room_number,
                    status=room_statuses[
                        (floor_index + room_index) % len(room_statuses)
                    ],
                    type=room_type,
                    capacity=data_faker.random_int(min=10, max=60),
                    description=f"Sala de mock criada automaticamente ({token}).",
                    floor_id=floor.id,
                )
            )
            next_room_number_by_floor[floor.id] += 1
    room_options = [*existing_rooms, *rooms]
    _require_available_parents(
        quantities["devices"], room_options, "salas", "dispositivos"
    )

    device_types = list(DevicesTypes)
    existing_ips = {device.ip for device in existing_devices}
    devices: list[Device] = []
    device_index = 0
    for room_index, room in enumerate(room_options):
        for device_number in range(quantities["devices"]):
            ip_address = (
                f"10.{(device_index // 250) + 1}"
                f".{(device_index % 250) + 1}"
                f".{len(existing_ips) % 250 + 1}"
            )
            while ip_address in existing_ips:
                ip_address = data_faker.ipv4_private()
            existing_ips.add(ip_address)
            devices.append(
                Device(
                    name=f"Device Mock {token}-{room_index}-{device_number}",
                    ip=ip_address,
                    mask="255.255.255.0",
                    type=device_types[
                        (room_index + device_number) % len(device_types)
                    ],
                    room_id=room.id,
                    campus_id=floor_campus_ids[room.floor_id],
                    entity_id=f"Device entity id mock {ip_address}"
                )
            )
            device_index += 1
    users: list[User] = []
    user_index = 0
    for campus_index, campus in enumerate(campus_options):
        for user_number in range(quantities["users"]):
            users.append(
                User(
                    name=data_faker.name(),
                    registration=f"MOCK-{token}-{user_index}",
                    email=f"mock.{token.lower()}.{user_index}@example.test",
                    is_staff=False,
                    campus_id=campus.id,
                )
            )
            user_index += 1
    session.add_all(institutions)
    session.flush()
    session.add_all(campuses)
    session.flush()
    session.add_all(sections)
    session.flush()
    session.add_all(floors)
    session.flush()
    session.add_all(rooms)
    session.flush()
    session.add_all(devices)
    session.add_all(users)
    session.flush()
    user_groups = []
    for user in users:
        group_count = random.randint(1, min(2, len(system_groups)))
        user_groups.extend(
            UserGroups(user_id=user.id, group_id=group.id)
            for group in random.sample(system_groups, group_count)
        )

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
