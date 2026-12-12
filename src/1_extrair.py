"""Extração dos dados do Kaggle e carga na camada Raw."""

import pandas as pd
import kagglehub

from config import (
    DATA_RAW,
    COMPETITION,
    CHUNKSIZE,
    DATE_BLOCK_MIN,
    DATE_BLOCK_MAX
)

from banco import conectar, inserir_lote


ARQUIVOS = {
    "item_categories.csv": (
        "raw_categories",
        ["item_category_name", "item_category_id"]
    ),
    "shops.csv": (
        "raw_shops",
        ["shop_name", "shop_id"]
    ),
    "items.csv": (
        "raw_items",
        ["item_name", "item_id", "item_category_id"]
    ),
    "sales_train.csv": (
        "raw_sales",
        [
            "date",
            "date_block_num",
            "shop_id",
            "item_id",
            "item_price",
            "item_cnt_day"
        ]
    )
}


def baixar_dados():
    """Baixa os arquivos originais da competição."""

    DATA_RAW.mkdir(parents=True, exist_ok=True)

    kagglehub.competition_download(
        COMPETITION,
        output_dir=str(DATA_RAW)
    )

    for nome in ARQUIVOS:
        if not (DATA_RAW / nome).is_file():
            raise FileNotFoundError(
                f"Arquivo não encontrado: {nome}"
            )

    print("Arquivos disponíveis para extração.")


def extrair():
    """Carrega os arquivos CSV nas tabelas Raw."""

    baixar_dados()

    conexao = conectar()

    try:
        with conexao:
            with conexao.cursor() as cursor:

                # Permite executar novamente sem duplicar dados.
                cursor.execute("""
                    TRUNCATE TABLE
                        raw_categories,
                        raw_shops,
                        raw_items,
                        raw_sales
                """)

                for nome, (tabela, colunas) in ARQUIVOS.items():

                    arquivo = DATA_RAW / nome
                    lidas = 0
                    selecionadas = 0

                    leitor = pd.read_csv(
                        arquivo,
                        encoding="utf-8",
                        dtype=str,
                        keep_default_na=False,
                        chunksize=CHUNKSIZE
                    )

                    for bloco in leitor:

                        # Validar o layout original.
                        if list(bloco.columns) != colunas:
                            raise ValueError(
                                f"Layout inválido: {nome}"
                            )

                        lidas += len(bloco)

                        # Selecionar apenas as vendas de 2013.
                        if tabela == "raw_sales":
                            periodo = pd.to_numeric(
                                bloco["date_block_num"],
                                errors="raise"
                            )

                            bloco = bloco.loc[
                                periodo.between(
                                    DATE_BLOCK_MIN,
                                    DATE_BLOCK_MAX
                                )
                            ]

                        selecionadas += len(bloco)

                        inserir_lote(
                            cursor,
                            tabela,
                            colunas,
                            list(
                                bloco.itertuples(
                                    index=False,
                                    name=None
                                )
                            )
                        )

                    print(f"\nArquivo: {nome}")
                    print(f"Tabela: {tabela}")
                    print(f"Linhas lidas: {lidas}")
                    print(f"Linhas carregadas: {selecionadas}")
                    print(f"Fora do recorte: {lidas - selecionadas}")

        print("\nCamada Raw carregada com sucesso.")

    finally:
        conexao.close()


if __name__ == "__main__":
    try:
        extrair()
    except Exception as erro:
        print(
            f"Extração interrompida: "
            f"{type(erro).__name__}: {erro}"
        )
        raise
