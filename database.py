"""
Sistema de Controle de Estoque — Camada de Dados
SQLite3 com funções completas de CRUD e relatórios
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estoque.db")


def conectar():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def inicializar_banco():
    con = conectar()
    cur = con.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS categorias (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            nome  TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS produtos (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo          TEXT    NOT NULL UNIQUE,
            nome            TEXT    NOT NULL,
            descricao       TEXT    DEFAULT '',
            categoria       TEXT    DEFAULT 'Geral',
            unidade         TEXT    DEFAULT 'UN',
            quantidade      INTEGER DEFAULT 0,
            estoque_minimo  INTEGER DEFAULT 5,
            preco_custo     REAL    DEFAULT 0.0,
            preco_venda     REAL    DEFAULT 0.0,
            criado_em       TEXT    DEFAULT (strftime('%d/%m/%Y %H:%M', 'now', 'localtime')),
            atualizado_em   TEXT    DEFAULT (strftime('%d/%m/%Y %H:%M', 'now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS movimentacoes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id  INTEGER NOT NULL,
            tipo        TEXT    NOT NULL,
            quantidade  INTEGER NOT NULL,
            preco_unit  REAL    DEFAULT 0.0,
            total       REAL    DEFAULT 0.0,
            observacao  TEXT    DEFAULT '',
            data_hora   TEXT    DEFAULT (strftime('%d/%m/%Y %H:%M', 'now', 'localtime')),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        );

        INSERT OR IGNORE INTO categorias (nome) VALUES
            ('Geral'), ('Eletrônicos'), ('Alimentos'), ('Limpeza'),
            ('Escritório'), ('Ferramentas'), ('Vestuário'), ('Outros');
    """)
    con.commit()
    con.close()


# ─── CATEGORIAS ───────────────────────────────────────────────────────────────

def listar_categorias():
    con = conectar()
    rows = con.execute("SELECT nome FROM categorias ORDER BY nome").fetchall()
    con.close()
    return [r["nome"] for r in rows]


# ─── PRODUTOS ─────────────────────────────────────────────────────────────────

def listar_produtos(filtro="", categoria=""):
    con = conectar()
    query = "SELECT * FROM produtos WHERE 1=1"
    params = []
    if filtro:
        query += " AND (nome LIKE ? OR codigo LIKE ?)"
        params += [f"%{filtro}%", f"%{filtro}%"]
    if categoria and categoria != "Todas":
        query += " AND categoria = ?"
        params.append(categoria)
    query += " ORDER BY nome"
    rows = con.execute(query, params).fetchall()
    con.close()
    return [dict(r) for r in rows]


def buscar_produto_por_id(pid):
    con = conectar()
    row = con.execute("SELECT * FROM produtos WHERE id=?", (pid,)).fetchone()
    con.close()
    return dict(row) if row else None


def buscar_produto_por_codigo(codigo):
    con = conectar()
    row = con.execute("SELECT * FROM produtos WHERE codigo=?", (codigo,)).fetchone()
    con.close()
    return dict(row) if row else None


def cadastrar_produto(dados):
    try:
        con = conectar()
        con.execute("""
            INSERT INTO produtos
                (codigo, nome, descricao, categoria, unidade,
                 quantidade, estoque_minimo, preco_custo, preco_venda)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            dados["codigo"], dados["nome"], dados.get("descricao", ""),
            dados.get("categoria", "Geral"), dados.get("unidade", "UN"),
            dados.get("quantidade", 0), dados.get("estoque_minimo", 5),
            dados.get("preco_custo", 0.0), dados.get("preco_venda", 0.0)
        ))
        con.commit()
        con.close()
        return True, "Produto cadastrado com sucesso!"
    except sqlite3.IntegrityError:
        return False, f"Código '{dados['codigo']}' já está em uso."
    except Exception as e:
        return False, str(e)


def atualizar_produto(pid, dados):
    try:
        con = conectar()
        con.execute("""
            UPDATE produtos SET
                codigo=?, nome=?, descricao=?, categoria=?, unidade=?,
                quantidade=?, estoque_minimo=?, preco_custo=?, preco_venda=?,
                atualizado_em=strftime('%d/%m/%Y %H:%M','now','localtime')
            WHERE id=?
        """, (
            dados["codigo"], dados["nome"], dados.get("descricao", ""),
            dados.get("categoria", "Geral"), dados.get("unidade", "UN"),
            dados.get("quantidade", 0), dados.get("estoque_minimo", 5),
            dados.get("preco_custo", 0.0), dados.get("preco_venda", 0.0),
            pid
        ))
        con.commit()
        con.close()
        return True, "Produto atualizado com sucesso!"
    except sqlite3.IntegrityError:
        return False, f"Código '{dados['codigo']}' já está em uso por outro produto."
    except Exception as e:
        return False, str(e)


def excluir_produto(pid):
    try:
        con = conectar()
        con.execute("DELETE FROM movimentacoes WHERE produto_id=?", (pid,))
        con.execute("DELETE FROM produtos WHERE id=?", (pid,))
        con.commit()
        con.close()
        return True, "Produto excluído com sucesso!"
    except Exception as e:
        return False, str(e)


# ─── MOVIMENTAÇÕES ────────────────────────────────────────────────────────────

def registrar_movimentacao(produto_id, tipo, quantidade, preco_unit=0.0, observacao=""):
    try:
        con = conectar()
        row = con.execute("SELECT quantidade, nome FROM produtos WHERE id=?", (produto_id,)).fetchone()
        if not row:
            return False, "Produto não encontrado."

        if tipo == "SAIDA":
            if quantidade > row["quantidade"]:
                return False, (
                    f"Estoque insuficiente.\n"
                    f"Disponível: {row['quantidade']} | Solicitado: {quantidade}"
                )
            con.execute("UPDATE produtos SET quantidade = quantidade - ?, atualizado_em=strftime('%d/%m/%Y %H:%M','now','localtime') WHERE id=?",
                        (quantidade, produto_id))
        else:
            con.execute("UPDATE produtos SET quantidade = quantidade + ?, atualizado_em=strftime('%d/%m/%Y %H:%M','now','localtime') WHERE id=?",
                        (quantidade, produto_id))

        total = quantidade * preco_unit
        con.execute("""
            INSERT INTO movimentacoes (produto_id, tipo, quantidade, preco_unit, total, observacao)
            VALUES (?,?,?,?,?,?)
        """, (produto_id, tipo, quantidade, preco_unit, total, observacao))
        con.commit()
        con.close()
        return True, f"{'Entrada' if tipo == 'ENTRADA' else 'Saída'} registrada com sucesso!"
    except Exception as e:
        return False, str(e)


def listar_movimentacoes(filtro_tipo="", filtro_produto="", limite=300):
    con = conectar()
    query = """
        SELECT m.id, p.codigo, p.nome, m.tipo, m.quantidade,
               m.preco_unit, m.total, m.data_hora, m.observacao
        FROM movimentacoes m
        JOIN produtos p ON m.produto_id = p.id
        WHERE 1=1
    """
    params = []
    if filtro_tipo and filtro_tipo != "Todos":
        query += " AND m.tipo = ?"
        params.append(filtro_tipo)
    if filtro_produto:
        query += " AND (p.nome LIKE ? OR p.codigo LIKE ?)"
        params += [f"%{filtro_produto}%", f"%{filtro_produto}%"]
    query += f" ORDER BY m.id DESC LIMIT {limite}"
    rows = con.execute(query, params).fetchall()
    con.close()
    return [dict(r) for r in rows]


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

def obter_resumo_dashboard():
    con = conectar()

    total_produtos = con.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
    total_itens    = con.execute("SELECT COALESCE(SUM(quantidade),0) FROM produtos").fetchone()[0]
    estoque_baixo  = con.execute("SELECT COUNT(*) FROM produtos WHERE quantidade <= estoque_minimo").fetchone()[0]
    sem_estoque    = con.execute("SELECT COUNT(*) FROM produtos WHERE quantidade = 0").fetchone()[0]

    valor_custo = con.execute(
        "SELECT COALESCE(SUM(quantidade * preco_custo),0) FROM produtos"
    ).fetchone()[0]
    valor_venda = con.execute(
        "SELECT COALESCE(SUM(quantidade * preco_venda),0) FROM produtos"
    ).fetchone()[0]

    entradas_hoje = con.execute("""
        SELECT COALESCE(SUM(quantidade),0) FROM movimentacoes
        WHERE tipo='ENTRADA' AND data_hora LIKE ?
    """, (datetime.now().strftime("%d/%m/%Y") + "%",)).fetchone()[0]

    saidas_hoje = con.execute("""
        SELECT COALESCE(SUM(quantidade),0) FROM movimentacoes
        WHERE tipo='SAIDA' AND data_hora LIKE ?
    """, (datetime.now().strftime("%d/%m/%Y") + "%",)).fetchone()[0]

    por_categoria = con.execute("""
        SELECT categoria, COUNT(*) as qtd, COALESCE(SUM(quantidade),0) as total_itens
        FROM produtos GROUP BY categoria ORDER BY total_itens DESC
    """).fetchall()

    ultimas_mov = con.execute("""
        SELECT m.tipo, p.nome, m.quantidade, m.data_hora
        FROM movimentacoes m JOIN produtos p ON m.produto_id = p.id
        ORDER BY m.id DESC LIMIT 8
    """).fetchall()

    alertas = con.execute("""
        SELECT nome, quantidade, estoque_minimo FROM produtos
        WHERE quantidade <= estoque_minimo ORDER BY quantidade ASC LIMIT 10
    """).fetchall()

    con.close()
    return {
        "total_produtos":  total_produtos,
        "total_itens":     total_itens,
        "estoque_baixo":   estoque_baixo,
        "sem_estoque":     sem_estoque,
        "valor_custo":     valor_custo,
        "valor_venda":     valor_venda,
        "entradas_hoje":   entradas_hoje,
        "saidas_hoje":     saidas_hoje,
        "por_categoria":   [dict(r) for r in por_categoria],
        "ultimas_mov":     [dict(r) for r in ultimas_mov],
        "alertas":         [dict(r) for r in alertas],
    }


# ─── RELATÓRIO ────────────────────────────────────────────────────────────────

def gerar_relatorio_estoque():
    con = conectar()
    rows = con.execute("""
        SELECT codigo, nome, categoria, unidade, quantidade,
               estoque_minimo, preco_custo, preco_venda,
               (quantidade * preco_venda) as valor_total
        FROM produtos ORDER BY categoria, nome
    """).fetchall()
    con.close()
    return [dict(r) for r in rows]