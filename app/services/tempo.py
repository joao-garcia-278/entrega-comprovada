"""Conversões de horário para exibir ao cliente (banco guarda UTC)."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

FUSO_BR = ZoneInfo("America/Sao_Paulo")


def local(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc).astimezone(FUSO_BR)


def hora_local(dt: datetime) -> str:
    return local(dt).strftime("%H:%M")


def data_hora_local(dt: datetime) -> str:
    return local(dt).strftime("%d/%m %H:%M")
