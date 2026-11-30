"""Configuração do Entrega Comprovada.

Todos os parâmetros podem ser sobrescritos por variáveis de ambiente com
prefixo EC_ (ex.: EC_RAIO_GEOCERCA_M=200).
"""

import os
from dataclasses import dataclass


def _env(nome: str, padrao, conv=str):
    valor = os.getenv(nome)
    if valor is None:
        return padrao
    return conv(valor)


def _bool(valor: str) -> bool:
    return valor.strip().lower() in ("1", "true", "sim", "yes")


@dataclass
class Settings:
    # Infraestrutura
    database_url: str = _env("EC_DATABASE_URL", "sqlite:///./dados/entrega_comprovada.db")
    fotos_dir: str = _env("EC_FOTOS_DIR", "./dados/fotos")

    # Regras de validação da baixa
    raio_geocerca_m: float = _env("EC_RAIO_GEOCERCA_M", 150.0, float)
    precisao_max_m: float = _env("EC_PRECISAO_MAX_M", 100.0, float)
    pin_max_erros: int = _env("EC_PIN_MAX_ERROS", 5, int)
    offline_max_horas: int = _env("EC_OFFLINE_MAX_HORAS", 24, int)
    foto_max_bytes: int = _env("EC_FOTO_MAX_BYTES", 5 * 1024 * 1024, int)

    # Motor de exceções (previsão de atraso)
    minutos_por_parada: float = _env("EC_MINUTOS_POR_PARADA", 6.0, float)
    velocidade_media_kmh: float = _env("EC_VELOCIDADE_MEDIA_KMH", 25.0, float)
    folga_nova_janela_min: int = _env("EC_FOLGA_NOVA_JANELA_MIN", 30, int)

    # LGPD
    retencao_dias: int = _env("EC_RETENCAO_DIAS", 90, int)

    # Acesso
    sac_token: str = _env("EC_SAC_TOKEN", "sac-demo")

    # Modo demonstração: guarda o texto completo das mensagens simuladas
    # (inclusive o PIN) e libera a "caixa de mensagens" do cliente.
    modo_demo: bool = _env("EC_MODO_DEMO", True, _bool)


settings = Settings()
