"""Funções de acesso ao PostgreSQL utilizando Psycopg2."""

import pandas as pd
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
from config import parametros_banco


def conectar():
    return psycopg2.connect(**parametros_banco())


def inserir_lote(cursor, tabela, colunas, linhas):
    if not linhas:
        return

    comando = sql.SQL(
        "INSERT INTO {} ({}) VALUES %s"
    ).format(
        sql.Identifier(tabela),
        sql.SQL(", ").join(map(sql.Identifier, colunas))
    )

    execute_values(
        cursor,
        comando.as_string(cursor),
        linhas,
        page_size=1000
    )


def consultar_df(consulta, parametros=None):
    conexao = conectar()

    try:
        with conexao.cursor() as cursor:
            cursor.execute(consulta, parametros)

            return pd.DataFrame(
                cursor.fetchall(),
                columns=[col.name for col in cursor.description]
            )
    finally:
        conexao.close()


def executar_sql(arquivo):
    conexao = conectar()

    try:
        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(
                    arquivo.read_text(encoding="utf-8")
                )
    finally:
        conexao.close()
