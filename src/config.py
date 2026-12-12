"""Configurações do projeto de análise de vendas no varejo."""

from pathlib import Path
import os
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]

load_dotenv(RAIZ / ".env", override=False)

# Diretório dos dados brutos
DATA_RAW = RAIZ / "data" / "raw"

# Configurações da extração
CHUNKSIZE = 5000
DATE_BLOCK_MIN = 0
DATE_BLOCK_MAX = 11

# Fonte dos dados
COMPETITION = "competitive-data-science-predict-future-sales"


def parametros_banco():
    senha = os.getenv("DB_PASSWORD")

    if not senha:
        raise RuntimeError(
            "Preencha DB_PASSWORD no .env; não publique a senha."
        )

    return dict(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "varejo_db"),
        user=os.getenv("DB_USER", "varejo_user"),
        password=senha,
        connect_timeout=10
    )
