
"""Transformação dos dados da camada Raw para a camada Silver."""

from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

from config import CHUNKSIZE
from banco import conectar, inserir_lote


# ============================================================
# 1. Leitura dos dados
# ============================================================

def ler_tabela(cursor, tabela):
    """Carrega os dados de uma tabela Raw."""

    cursor.execute(f"SELECT * FROM {tabela}")

    return pd.DataFrame(
        cursor.fetchall(),
        columns=[col.name for col in cursor.description]
    )


# ============================================================
# 2. Funções de transformação
# ============================================================

def converter_datas(serie):
    """Converte datas do formato original para DATE."""

    return pd.to_datetime(
        serie,
        format="%d.%m.%Y",
        errors="raise"
    ).dt.date


def converter_inteiros(df, colunas):
    """Converte identificadores e blocos mensais para INTEGER."""

    for coluna in colunas:
        df[coluna] = df[coluna].astype(int)

    return df


def converter_decimais(serie, precisao):
    """Converte valores para Decimal com a precisão definida."""

    return serie.map(
        lambda valor: Decimal(str(valor)).quantize(
            Decimal(precisao),
            rounding=ROUND_HALF_UP
        )
    )


def padronizar_textos(df, colunas):
    """Remove espaços excedentes no início e no fim dos textos."""

    for coluna in colunas:
        df[coluna] = df[coluna].str.strip()

    return df


def tratar_precos_negativos(df):
    """Remove registros com preços negativos."""

    quantidade_original = len(df)

    df = df.loc[df["item_price"] >= 0].copy()

    print(
        f"Registros com preços negativos removidos: "
        f"{quantidade_original - len(df)}"
    )

    return df


def remover_duplicidades_vendas(df):
    """Mantém um registro por data, loja e item."""

    quantidade_original = len(df)

    # Identifica devoluções e ajustes negativos.
    df["prioridade_devolucao"] = df["item_cnt_day"] < 0

    # Aplica o critério definido na auditoria.
    df = df.sort_values(
        by=[
            "prioridade_devolucao",
            "item_cnt_day",
            "item_price",
            "date_block_num"
        ],
        ascending=[False, False, False, True]
    )

    df = df.drop_duplicates(
        subset=["data_venda", "shop_id", "item_id"],
        keep="first"
    )

    df = df.drop(columns=["prioridade_devolucao"])

    print(
        f"Registros duplicados removidos: "
        f"{quantidade_original - len(df)}"
    )

    return df


def calcular_receita(df):
    """Calcula a receita líquida de cada registro."""

    df["receita_linha"] = (
        df["item_price"] * df["item_cnt_day"]
    ).map(
        lambda valor: valor.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )

    return df


# ============================================================
# 3. Transformação das tabelas cadastrais
# ============================================================

def transformar_categorias(df):

    df = converter_inteiros(df, ["item_category_id"])

    df = padronizar_textos(df, ["item_category_name"])

    return df


def transformar_lojas(df):

    df = converter_inteiros(df, ["shop_id"])

    df = padronizar_textos(df, ["shop_name"])

    return df


def transformar_itens(df):

    df = converter_inteiros(
        df,
        ["item_id", "item_category_id"]
    )

    df = padronizar_textos(df, ["item_name"])

    return df


# ============================================================
# 4. Transformação das vendas
# ============================================================

def transformar_vendas(df):

    # Conversão e renomeação da data.
    df["data_venda"] = converter_datas(df["date"])

    df = df.drop(columns=["date"])

    # Conversão dos identificadores.
    df = converter_inteiros(
        df,
        ["date_block_num", "shop_id", "item_id"]
    )

    # Conversão decimal sem arredondamento inicial.
    df["item_price"] = df["item_price"].map(Decimal)

    df["item_cnt_day"] = df["item_cnt_day"].map(Decimal)

    # Tratamento dos preços negativos.
    df = tratar_precos_negativos(df)

    # Tratamento das duplicidades.
    df = remover_duplicidades_vendas(df)

    # Adequação à precisão definida na camada Silver.
    df["item_price"] = converter_decimais(
        df["item_price"],
        "0.01"
    )

    df["item_cnt_day"] = converter_decimais(
        df["item_cnt_day"],
        "0.001"
    )

    # Cálculo da receita.
    df = calcular_receita(df)

    print(
        f"Registros de devoluções e ajustes preservados: "
        f"{(df['item_cnt_day'] < 0).sum()}"
    )

    return df


# ============================================================
# 5. Carga dos dados
# ============================================================

def carregar_tabela(cursor, tabela, df):
    """Insere os dados transformados em lotes."""

    colunas = list(df.columns)

    for inicio in range(0, len(df), CHUNKSIZE):

        bloco = df.iloc[inicio:inicio + CHUNKSIZE]

        linhas = list(
            bloco.itertuples(index=False, name=None)
        )

        inserir_lote(
            cursor,
            tabela,
            colunas,
            linhas
        )

    print(f"{tabela}: {len(df):,} registros carregados.")


# ============================================================
# 6. Processo principal
# ============================================================

def transformar():

    conexao = conectar()

    try:

        with conexao:

            with conexao.cursor() as cursor:

                # Limpeza da Silver para permitir reexecução.
                cursor.execute("""
                    TRUNCATE TABLE
                        silver_sales,
                        silver_items,
                        silver_shops,
                        silver_categories
                    RESTART IDENTITY
                """)

                # Ordem de carga conforme as dependências.
                tabelas = [
                    (
                        "raw_categories",
                        "silver_categories",
                        transformar_categorias
                    ),
                    (
                        "raw_shops",
                        "silver_shops",
                        transformar_lojas
                    ),
                    (
                        "raw_items",
                        "silver_items",
                        transformar_itens
                    ),
                    (
                        "raw_sales",
                        "silver_sales",
                        transformar_vendas
                    )
                ]

                for origem, destino, funcao in tabelas:

                    print(f"\nTransformando {origem}...")

                    df = ler_tabela(cursor, origem)

                    print(f"Registros Raw: {len(df):,}")

                    df = funcao(df)

                    carregar_tabela(cursor, destino, df)

                    del df

        print("\nCamada Silver carregada com sucesso.")

    except Exception as erro:

        print(f"Erro na transformação: {erro}")

        print("Transação revertida.")

        raise

    finally:

        conexao.close()


if __name__ == "__main__":

    transformar()
