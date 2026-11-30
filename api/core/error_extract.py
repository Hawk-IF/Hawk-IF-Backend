import re

from fastapi import status


def _extract_postgres_error(orig: Exception) -> tuple[int, str] | None:
    """Inspeciona os metadados estruturados (diag) do PostgreSQL."""
    diag = getattr(orig, "diag", None)
    if not diag:
        return None

    sqlstate = getattr(orig, "sqlstate", None)
    table = getattr(diag, "table_name", None) or "registro"
    detail = getattr(diag, "message_detail", "") or ""

    # 23505 = unique_violation (Campo duplicado)
    if sqlstate == "23505":
        match = re.search(r"Key \((.*?)\)=", detail)
        field = match.group(1) if match else "campo único"
        return (
            status.HTTP_409_CONFLICT,
            f"There is already a record in '{table}' with this value for '{field}'.",
        )

    # 23503 = foreign_key_violation (ID pai não existe ou registro está em uso)
    if sqlstate == "23503":
        if "is not present in table" in detail:
            match = re.search(r"Key \((.*?)\)=", detail)
            field = match.group(1) if match else "referência"
            return (
                status.HTTP_400_BAD_REQUEST,
                f"The value provided for '{field}' does not correspond to a valid record.",
            )
        if "is still referenced from table" in detail:
            return (
                status.HTTP_409_CONFLICT,
                f"This record from '{table}' cannot be removed because it has linked items.",
            )

    # 23502 = not_null_violation (Campo obrigatório nulo)
    if sqlstate == "23502":
        column = getattr(diag, "column_name", None) or "obrigatório"
        return (
            status.HTTP_400_BAD_REQUEST,
            f"The field '{column}' in '{table}' cannot be null.",
        )

    return None


def _extract_sqlite_error(orig: Exception) -> tuple[int, str] | None:
    msg = str(orig)

    if "UNIQUE constraint failed:" in msg:
        target = msg.split(":")[-1].strip()
        if "." in target:
            table, field = target.split(".", 1)
            return (
                status.HTTP_409_CONFLICT,
                f"Já existe um registro em '{table}' com este valor para '{field}'.",
            )
        return status.HTTP_409_CONFLICT, f"Valor duplicado para '{target}'."

    if "FOREIGN KEY constraint failed" in msg:
        return (
            status.HTTP_400_BAD_REQUEST,
            "Referência inválida: o registro relacionado não existe ou está em uso.",
        )

    if "NOT NULL constraint failed:" in msg:
        target = msg.split(":")[-1].strip()
        return status.HTTP_400_BAD_REQUEST, f"O campo '{target}' é obrigatório."

    return None