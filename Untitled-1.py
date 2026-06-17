"""
Sistema de Controle de Estoque — Interface Principal
PyQt5 com dark mode, sidebar, dashboard e relatórios
"""

import sys
from datetime import datetime

try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
        QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox,
        QTableWidget, QTableWidgetItem, QHeaderView, QStackedWidget,
        QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout,
        QDialog, QMessageBox, QSizePolicy, QScrollArea, QAbstractItemView,
        QGroupBox
    )
    from PyQt5.QtCore import Qt, pyqtSignal, QTimer
    from PyQt5.QtGui import QFont, QColor
except ImportError:
    print("ERRO: PyQt5 não instalado.\nInstale com:  pip install PyQt5")
    sys.exit(1)

from database import (
    inicializar_banco, listar_produtos, cadastrar_produto, atualizar_produto,
    excluir_produto, registrar_movimentacao, listar_movimentacoes,
    obter_resumo_dashboard, listar_categorias, buscar_produto_por_id,
    gerar_relatorio_estoque
)

# ─── PALETA ──────────────────────────────────────────────────────────────────
C = {
    "bg":        "#0F1117",
    "bg2":       "#1A1D27",
    "card":      "#20243A",
    "hover":     "#252A40",
    "blue":      "#4F8EF7",
    "green":     "#2ECC71",
    "orange":    "#F39C12",
    "red":       "#E74C3C",
    "purple":    "#9B59B6",
    "cyan":      "#1ABC9C",
    "txt":       "#F0F2FF",
    "txt2":      "#8892AA",
    "muted":     "#555B70",
    "border":    "#2D3250",
    "border2":   "#3D4468",
}

QSS = f"""
QMainWindow, QDialog {{ background:{C['bg']}; color:{C['txt']}; font-family:'Segoe UI',Arial; }}
QWidget {{ background:transparent; color:{C['txt']}; font-family:'Segoe UI',Arial; font-size:13px; }}
QLabel {{ color:{C['txt']}; background:transparent; }}
QPushButton {{
    background:{C['blue']}; color:white; border:none; border-radius:6px;
    padding:8px 18px; font-size:13px; font-weight:600; min-height:36px;
}}
QPushButton:hover {{ background:#6AA3FF; }}
QPushButton:pressed {{ background:#3B72D9; }}
QPushButton:disabled {{ background:{C['muted']}; color:{C['txt2']}; }}
QPushButton[class="danger"]  {{ background:{C['red']}; }}
QPushButton[class="danger"]:hover  {{ background:#FF5A4A; }}
QPushButton[class="success"] {{ background:{C['green']}; }}
QPushButton[class="success"]:hover {{ background:#3DE87F; }}
QPushButton[class="warning"] {{ background:{C['orange']}; }}
QPushButton[class="secondary"] {{
    background:{C['card']}; border:1px solid {C['border2']}; color:{C['txt']};
}}
QPushButton[class="secondary"]:hover {{ background:{C['hover']}; }}
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background:{C['bg2']}; border:1.5px solid {C['border']}; border-radius:6px;
    padding:8px 12px; color:{C['txt']}; font-size:13px;
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border-color:{C['blue']};
}}
QComboBox::drop-down {{ border:none; width:28px; }}
QComboBox::down-arrow {{
    border-left:5px solid transparent; border-right:5px solid transparent;
    border-top:6px solid {C['txt2']}; margin-right:8px;
}}
QComboBox QAbstractItemView {{
    background:{C['card']}; border:1px solid {C['border2']};
    color:{C['txt']}; selection-background-color:{C['blue']}; padding:4px;
}}
QTableWidget {{
    background:{C['bg2']}; border:1px solid {C['border']}; border-radius:8px;
    gridline-color:{C['border']}; color:{C['txt']}; font-size:13px;
    selection-background-color:{C['card']};
}}
QTableWidget::item {{ padding:8px 12px; border-bottom:1px solid {C['border']}; }}
QTableWidget::item:selected {{ background:{C['hover']}; color:{C['txt']}; }}
QHeaderView::section {{
    background:{C['card']}; color:{C['txt2']}; font-size:12px; font-weight:700;
    padding:10px 12px; border:none; border-bottom:2px solid {C['border2']};
}}
QScrollBar:vertical {{ background:{C['bg2']}; width:8px; border-radius:4px; }}
QScrollBar::handle:vertical {{ background:{C['border2']}; border-radius:4px; min-height:30px; }}
QScrollBar::handle:vertical:hover {{ background:{C['txt2']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
QGroupBox {{
    border:1px solid {C['border']}; border-radius:8px; margin-top:12px;
    padding:12px; font-weight:600; color:{C['txt2']};
}}
QGroupBox::title {{
    subcontrol-origin:margin; left:12px; padding:0 6px; color:{C['blue']};
}}
QMessageBox {{ background:{C['card']}; }}
QMessageBox QLabel {{ color:{C['txt']}; font-size:13px; min-width:280px; }}
"""


# ─── HELPERS ─────────────────────────────────────────────────────────────────

def msgbox(parent, titulo, texto, icone):
    m = QMessageBox(parent)
    m.setWindowTitle(titulo)
    m.setText(texto)
    m.setIcon(icone)
    m.setStyleSheet(QSS + f"""
        QPushButton {{ background:{C['blue']}; color:white; border:none; border-radius:6px;
                       padding:6px 20px; font-weight:600; min-width:80px; }}
        QPushButton:hover {{ background:#6AA3FF; }}
    """)
    m.exec_()

def ok(p, t):  msgbox(p, "✅  Sucesso", t, QMessageBox.Information)
def err(p, t): msgbox(p, "❌  Erro", t, QMessageBox.Critical)
def warn(p,t): msgbox(p, "⚠️  Atenção", t, QMessageBox.Warning)

def confirmar(parent, titulo, texto):
    m = QMessageBox(parent)
    m.setWindowTitle(titulo)
    m.setText(texto)
    m.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
    m.setDefaultButton(QMessageBox.No)
    m.setStyleSheet(QSS + f"""
        QPushButton {{ background:{C['blue']}; color:white; border:none; border-radius:6px;
                       padding:6px 20px; font-weight:600; min-width:80px; }}
    """)
    return m.exec_() == QMessageBox.Yes


# ─── WIDGETS BASE ─────────────────────────────────────────────────────────────

class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            Card {{ background:{C['card']}; border:1px solid {C['border']};
                    border-radius:10px; }}
        """)

class StatCard(Card):
    def __init__(self, titulo, valor, cor, icone, parent=None):
        super().__init__(parent)
        self.setFixedHeight(110)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)

        ico = QLabel(icone)
        ico.setStyleSheet(f"font-size:32px; background:transparent;")
        ico.setFixedWidth(50)

        right = QVBoxLayout()
        lbl_t = QLabel(titulo)
        lbl_t.setStyleSheet(f"color:{C['txt2']}; font-size:11px; font-weight:700; background:transparent;")
        self.lbl_v = QLabel(str(valor))
        self.lbl_v.setStyleSheet(f"color:{cor}; font-size:26px; font-weight:800; background:transparent;")
        right.addWidget(lbl_t)
        right.addWidget(self.lbl_v)

        lay.addWidget(ico)
        lay.addLayout(right)
        lay.addStretch()

    def set_valor(self, v):
        self.lbl_v.setText(str(v))


class SidebarBtn(QPushButton):
    def __init__(self, texto, icone):
        super().__init__(f"  {icone}  {texto}")
        self.setCheckable(True)
        self.setFixedHeight(44)
        self.setStyleSheet(f"""
            QPushButton {{
                background:transparent; color:{C['txt2']}; border:none;
                border-radius:8px; text-align:left; padding-left:12px;
                font-size:13px; font-weight:600;
            }}
            QPushButton:hover {{ background:{C['hover']}; color:{C['txt']}; }}
            QPushButton:checked {{ background:{C['blue']}; color:white; }}
        """)


# ─── TABELA GENÉRICA ──────────────────────────────────────────────────────────

def make_table(colunas, larguras=None):
    t = QTableWidget()
    t.setColumnCount(len(colunas))
    t.setHorizontalHeaderLabels(colunas)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setStretchLastSection(True)
    t.setAlternatingRowColors(False)
    if larguras:
        for i, w in enumerate(larguras):
            if w:
                t.setColumnWidth(i, w)
    return t

def item(texto, cor=None, centro=False):
    i = QTableWidgetItem(str(texto))
    if cor:
        i.setForeground(QColor(cor))
    if centro:
        i.setTextAlignment(Qt.AlignCenter)
    return i


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self._build()

    def _build(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0,0,0,0)
        outer.addWidget(scroll)

        inner = QWidget()
        scroll.setWidget(inner)
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(20)

        # Título
        tit = QLabel("🏠  Dashboard")
        tit.setStyleSheet(f"font-size:22px; font-weight:800; color:{C['txt']};")
        lay.addWidget(tit)

        # Cards de stat
        grid = QGridLayout()
        grid.setSpacing(16)
        self.sc_produtos  = StatCard("Total de Produtos",   "—", C['blue'],   "📦")
        self.sc_itens     = StatCard("Itens em Estoque",    "—", C['cyan'],   "🗂")
        self.sc_baixo     = StatCard("Estoque Baixo",       "—", C['orange'], "⚠️")
        self.sc_zerado    = StatCard("Sem Estoque",         "—", C['red'],    "🚫")
        self.sc_vcusto    = StatCard("Valor (Custo)",       "—", C['purple'], "💰")
        self.sc_vvenda    = StatCard("Valor (Venda)",       "—", C['green'],  "💵")
        self.sc_entrada   = StatCard("Entradas Hoje",       "—", C['green'],  "📥")
        self.sc_saida     = StatCard("Saídas Hoje",         "—", C['red'],    "📤")
        cards = [self.sc_produtos, self.sc_itens, self.sc_baixo, self.sc_zerado,
                 self.sc_vcusto, self.sc_vvenda, self.sc_entrada, self.sc_saida]
        for i, c in enumerate(cards):
            grid.addWidget(c, i // 4, i % 4)
        lay.addLayout(grid)

        # Linha inferior: alertas + últimas movimentações
        row = QHBoxLayout()
        row.setSpacing(16)

        # Alertas
        alerta_card = Card()
        alerta_lay = QVBoxLayout(alerta_card)
        alerta_lay.setContentsMargins(16,16,16,16)
        lbl_a = QLabel("⚠️  Alertas de Estoque Baixo")
        lbl_a.setStyleSheet(f"font-size:14px; font-weight:700; color:{C['orange']};")
        alerta_lay.addWidget(lbl_a)
        self.tbl_alertas = make_table(["Produto", "Qtd Atual", "Mínimo"], [None, 90, 90])
        self.tbl_alertas.setFixedHeight(220)
        alerta_lay.addWidget(self.tbl_alertas)
        row.addWidget(alerta_card, 1)

        # Últimas movimentações
        mov_card = Card()
        mov_lay = QVBoxLayout(mov_card)
        mov_lay.setContentsMargins(16,16,16,16)
        lbl_m = QLabel("📋  Últimas Movimentações")
        lbl_m.setStyleSheet(f"font-size:14px; font-weight:700; color:{C['blue']};")
        mov_lay.addWidget(lbl_m)
        self.tbl_ultimas = make_table(["Tipo", "Produto", "Qtd", "Data/Hora"], [80, None, 70, 140])
        self.tbl_ultimas.setFixedHeight(220)
        mov_lay.addWidget(self.tbl_ultimas)
        row.addWidget(mov_card, 2)

        lay.addLayout(row)
        lay.addStretch()

    def atualizar(self):
        d = obter_resumo_dashboard()
        self.sc_produtos.set_valor(d["total_produtos"])
        self.sc_itens.set_valor(d["total_itens"])
        self.sc_baixo.set_valor(d["estoque_baixo"])
        self.sc_zerado.set_valor(d["sem_estoque"])
        self.sc_vcusto.set_valor(f"R$ {d['valor_custo']:,.2f}")
        self.sc_vvenda.set_valor(f"R$ {d['valor_venda']:,.2f}")
        self.sc_entrada.set_valor(d["entradas_hoje"])
        self.sc_saida.set_valor(d["saidas_hoje"])

        self.tbl_alertas.setRowCount(0)
        for r in d["alertas"]:
            row = self.tbl_alertas.rowCount()
            self.tbl_alertas.insertRow(row)
            self.tbl_alertas.setItem(row, 0, item(r["nome"]))
            cor = C["red"] if r["quantidade"] == 0 else C["orange"]
            self.tbl_alertas.setItem(row, 1, item(r["quantidade"], cor, True))
            self.tbl_alertas.setItem(row, 2, item(r["estoque_minimo"], C["txt2"], True))

        self.tbl_ultimas.setRowCount(0)
        for r in d["ultimas_mov"]:
            row = self.tbl_ultimas.rowCount()
            self.tbl_ultimas.insertRow(row)
            cor = C["green"] if r["tipo"] == "ENTRADA" else C["red"]
            self.tbl_ultimas.setItem(row, 0, item(r["tipo"], cor, True))
            self.tbl_ultimas.setItem(row, 1, item(r["nome"]))
            self.tbl_ultimas.setItem(row, 2, item(r["quantidade"], C["txt2"], True))
            self.tbl_ultimas.setItem(row, 3, item(r["data_hora"], C["txt2"], True))


# ─── PRODUTOS ─────────────────────────────────────────────────────────────────

class ProdutosPage(QWidget):
    sinal_atualizar = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._build()
        self.atualizar()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)

        # Título + botões
        top = QHBoxLayout()
        tit = QLabel("📦  Produtos")
        tit.setStyleSheet(f"font-size:22px; font-weight:800; color:{C['txt']};")
        top.addWidget(tit)
        top.addStretch()

        self.btn_novo = QPushButton("＋  Novo Produto")
        self.btn_editar = QPushButton("✏  Editar")
        self.btn_editar.setProperty("class", "secondary")
        self.btn_excluir = QPushButton("🗑  Excluir")
        self.btn_excluir.setProperty("class", "danger")
        for b in [self.btn_novo, self.btn_editar, self.btn_excluir]:
            b.setFixedHeight(38)
            top.addWidget(b)
        lay.addLayout(top)

        # Filtros
        filtro_row = QHBoxLayout()
        self.inp_busca = QLineEdit()
        self.inp_busca.setPlaceholderText("🔍  Buscar por nome ou código...")
        self.inp_busca.setFixedHeight(38)
        self.inp_busca.textChanged.connect(self.atualizar)

        self.cb_cat = QComboBox()
        self.cb_cat.setFixedHeight(38)
        self.cb_cat.setFixedWidth(180)
        self.cb_cat.currentTextChanged.connect(self.atualizar)

        filtro_row.addWidget(self.inp_busca)
        filtro_row.addWidget(QLabel("Categoria:"))
        filtro_row.addWidget(self.cb_cat)
        lay.addLayout(filtro_row)

        # Tabela
        self.tabela = make_table(
            ["ID", "Código", "Nome", "Categoria", "Un.", "Qtd", "Mín.", "Custo (R$)", "Venda (R$)"],
            [50, 90, None, 120, 60, 70, 60, 100, 100]
        )
        self.tabela.doubleClicked.connect(self._editar)
        lay.addWidget(self.tabela)

        # Rodapé
        self.lbl_total = QLabel("")
        self.lbl_total.setStyleSheet(f"color:{C['txt2']}; font-size:12px;")
        lay.addWidget(self.lbl_total)

        self.btn_novo.clicked.connect(self._novo)
        self.btn_editar.clicked.connect(self._editar)
        self.btn_excluir.clicked.connect(self._excluir)

    def atualizar(self):
        cats = ["Todas"] + listar_categorias()
        cat_atual = self.cb_cat.currentText() if self.cb_cat.count() else "Todas"
        self.cb_cat.blockSignals(True)
        self.cb_cat.clear()
        self.cb_cat.addItems(cats)
        idx = self.cb_cat.findText(cat_atual)
        self.cb_cat.setCurrentIndex(max(0, idx))
        self.cb_cat.blockSignals(False)

        busca = self.inp_busca.text() if hasattr(self, "inp_busca") else ""
        cat   = self.cb_cat.currentText()
        prods = listar_produtos(busca, cat)

        self.tabela.setRowCount(0)
        for p in prods:
            r = self.tabela.rowCount()
            self.tabela.insertRow(r)
            self.tabela.setItem(r, 0, item(p["id"], centro=True))
            self.tabela.setItem(r, 1, item(p["codigo"], C["cyan"]))
            self.tabela.setItem(r, 2, item(p["nome"]))
            self.tabela.setItem(r, 3, item(p["categoria"], C["txt2"]))
            self.tabela.setItem(r, 4, item(p["unidade"], centro=True))
            qtd_cor = C["red"] if p["quantidade"] == 0 else (C["orange"] if p["quantidade"] <= p["estoque_minimo"] else C["green"])
            self.tabela.setItem(r, 5, item(p["quantidade"], qtd_cor, True))
            self.tabela.setItem(r, 6, item(p["estoque_minimo"], C["txt2"], True))
            self.tabela.setItem(r, 7, item(f"{p['preco_custo']:.2f}", centro=True))
            self.tabela.setItem(r, 8, item(f"{p['preco_venda']:.2f}", centro=True))
        self.lbl_total.setText(f"{len(prods)} produto(s) encontrado(s)")

    def _id_selecionado(self):
        row = self.tabela.currentRow()
        if row < 0:
            warn(self, "Selecione um produto na tabela.")
            return None
        return int(self.tabela.item(row, 0).text())

    def _novo(self):
        d = DialogProduto(self)
        if d.exec_():
            self.atualizar()
            self.sinal_atualizar.emit()

    def _editar(self):
        pid = self._id_selecionado()
        if pid:
            d = DialogProduto(self, pid)
            if d.exec_():
                self.atualizar()
                self.sinal_atualizar.emit()

    def _excluir(self):
        pid = self._id_selecionado()
        if pid:
            p = buscar_produto_por_id(pid)
            if confirmar(self, "Excluir Produto", f"Excluir '{p['nome']}' e todo o seu histórico?\nEsta ação não pode ser desfeita."):
                s, msg = excluir_produto(pid)
                (ok if s else err)(self, msg)
                if s:
                    self.atualizar()
                    self.sinal_atualizar.emit()


# ─── DIÁLOGO PRODUTO ──────────────────────────────────────────────────────────

class DialogProduto(QDialog):
    def __init__(self, parent, pid=None):
        super().__init__(parent)
        self.pid = pid
        self.setWindowTitle("Novo Produto" if not pid else "Editar Produto")
        self.setMinimumWidth(520)
        self.setStyleSheet(f"background:{C['bg']}; color:{C['txt']};")
        self._build()
        if pid:
            self._carregar()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(14)

        tit = QLabel("Novo Produto" if not self.pid else "Editar Produto")
        tit.setStyleSheet(f"font-size:18px; font-weight:800; color:{C['txt']};")
        lay.addWidget(tit)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color:{C['txt2']}; font-size:12px; font-weight:600;")
            return l

        # Linha 1: código + nome
        r1 = QHBoxLayout()
        c1 = QVBoxLayout(); c1.addWidget(lbl("Código *")); self.inp_cod = QLineEdit(); self.inp_cod.setFixedHeight(38); c1.addWidget(self.inp_cod)
        c2 = QVBoxLayout(); c2.addWidget(lbl("Nome *"));   self.inp_nome = QLineEdit(); self.inp_nome.setFixedHeight(38); c2.addWidget(self.inp_nome)
        r1.addLayout(c1, 1); r1.addLayout(c2, 2); lay.addLayout(r1)

        # Linha 2: categoria + unidade
        r2 = QHBoxLayout()
        c3 = QVBoxLayout(); c3.addWidget(lbl("Categoria"))
        self.cb_cat = QComboBox(); self.cb_cat.setFixedHeight(38)
        self.cb_cat.addItems(listar_categorias())
        c3.addWidget(self.cb_cat)
        c4 = QVBoxLayout(); c4.addWidget(lbl("Unidade"))
        self.cb_un = QComboBox(); self.cb_un.setFixedHeight(38)
        self.cb_un.addItems(["UN", "KG", "L", "M", "CX", "PC", "DZ", "PAR"])
        c4.addWidget(self.cb_un)
        r2.addLayout(c3, 2); r2.addLayout(c4, 1); lay.addLayout(r2)

        # Descrição
        lay.addWidget(lbl("Descrição"))
        self.inp_desc = QLineEdit(); self.inp_desc.setFixedHeight(38)
        lay.addWidget(self.inp_desc)

        # Linha 3: qtd + estoque mín
        r3 = QHBoxLayout()
        c5 = QVBoxLayout(); c5.addWidget(lbl("Quantidade Inicial"))
        self.sp_qtd = QSpinBox(); self.sp_qtd.setRange(0, 999999); self.sp_qtd.setFixedHeight(38)
        c5.addWidget(self.sp_qtd)
        c6 = QVBoxLayout(); c6.addWidget(lbl("Estoque Mínimo"))
        self.sp_min = QSpinBox(); self.sp_min.setRange(0, 999999); self.sp_min.setFixedHeight(38); self.sp_min.setValue(5)
        c6.addWidget(self.sp_min)
        r3.addLayout(c5); r3.addLayout(c6); lay.addLayout(r3)

        # Linha 4: preço custo + venda
        r4 = QHBoxLayout()
        c7 = QVBoxLayout(); c7.addWidget(lbl("Preço de Custo (R$)"))
        self.sp_custo = QDoubleSpinBox(); self.sp_custo.setRange(0, 999999); self.sp_custo.setDecimals(2); self.sp_custo.setFixedHeight(38)
        c7.addWidget(self.sp_custo)
        c8 = QVBoxLayout(); c8.addWidget(lbl("Preço de Venda (R$)"))
        self.sp_venda = QDoubleSpinBox(); self.sp_venda.setRange(0, 999999); self.sp_venda.setDecimals(2); self.sp_venda.setFixedHeight(38)
        c8.addWidget(self.sp_venda)
        r4.addLayout(c7); r4.addLayout(c8); lay.addLayout(r4)

        lay.addStretch()

        # Botões
        btns = QHBoxLayout()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setProperty("class", "secondary")
        btn_cancel.setFixedHeight(40)
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("💾  Salvar Produto")
        btn_save.setFixedHeight(40)
        btn_save.clicked.connect(self._salvar)
        btns.addWidget(btn_cancel)
        btns.addStretch()
        btns.addWidget(btn_save)
        lay.addLayout(btns)

    def _carregar(self):
        p = buscar_produto_por_id(self.pid)
        if not p: return
        self.inp_cod.setText(p["codigo"])
        self.inp_nome.setText(p["nome"])
        self.inp_desc.setText(p.get("descricao", ""))
        idx = self.cb_cat.findText(p["categoria"]); self.cb_cat.setCurrentIndex(max(0, idx))
        idx2 = self.cb_un.findText(p["unidade"]); self.cb_un.setCurrentIndex(max(0, idx2))
        self.sp_qtd.setValue(p["quantidade"])
        self.sp_min.setValue(p["estoque_minimo"])
        self.sp_custo.setValue(p["preco_custo"])
        self.sp_venda.setValue(p["preco_venda"])

    def _salvar(self):
        cod  = self.inp_cod.text().strip()
        nome = self.inp_nome.text().strip()
        if not cod:  warn(self, "Código é obrigatório."); return
        if not nome: warn(self, "Nome é obrigatório."); return
        dados = {
            "codigo": cod, "nome": nome, "descricao": self.inp_desc.text().strip(),
            "categoria": self.cb_cat.currentText(), "unidade": self.cb_un.currentText(),
            "quantidade": self.sp_qtd.value(), "estoque_minimo": self.sp_min.value(),
            "preco_custo": self.sp_custo.value(), "preco_venda": self.sp_venda.value(),
        }
        fn = atualizar_produto if self.pid else cadastrar_produto
        args = (self.pid, dados) if self.pid else (dados,)
        s, msg = fn(*args)
        (ok if s else err)(self, msg)
        if s: self.accept()


# ─── MOVIMENTAÇÃO ─────────────────────────────────────────────────────────────

class MovimentacaoPage(QWidget):
    sinal_atualizar = pyqtSignal()

    def __init__(self, tipo):
        super().__init__()
        self.tipo = tipo
        self._build()
        self.atualizar()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)

        icone = "📥" if self.tipo == "ENTRADA" else "📤"
        cor   = C["green"] if self.tipo == "ENTRADA" else C["red"]
        nome  = "Entrada" if self.tipo == "ENTRADA" else "Saída"

        tit = QLabel(f"{icone}  Registrar {nome}")
        tit.setStyleSheet(f"font-size:22px; font-weight:800; color:{C['txt']};")
        lay.addWidget(tit)

        card = Card()
        card.setMaximumWidth(620)
        form = QVBoxLayout(card)
        form.setContentsMargins(28, 24, 28, 28)
        form.setSpacing(14)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color:{C['txt2']}; font-size:12px; font-weight:600;")
            return l

        # Busca produto
        form.addWidget(lbl("Buscar Produto"))
        self.inp_busca = QLineEdit()
        self.inp_busca.setPlaceholderText("Digite o nome ou código...")
        self.inp_busca.setFixedHeight(38)
        self.inp_busca.textChanged.connect(self._filtrar_produtos)
        form.addWidget(self.inp_busca)

        form.addWidget(lbl("Produto *"))
        self.cb_prod = QComboBox()
        self.cb_prod.setFixedHeight(38)
        self.cb_prod.currentIndexChanged.connect(self._on_produto_change)
        form.addWidget(self.cb_prod)

        # Info estoque atual
        self.lbl_estoque = QLabel("")
        self.lbl_estoque.setStyleSheet(f"color:{C['txt2']}; font-size:12px;")
        form.addWidget(self.lbl_estoque)

        # Quantidade
        r1 = QHBoxLayout()
        c1 = QVBoxLayout(); c1.addWidget(lbl("Quantidade *"))
        self.sp_qtd = QSpinBox(); self.sp_qtd.setRange(1, 999999); self.sp_qtd.setFixedHeight(38)
        c1.addWidget(self.sp_qtd)
        c2 = QVBoxLayout(); c2.addWidget(lbl("Preço Unitário (R$)"))
        self.sp_preco = QDoubleSpinBox(); self.sp_preco.setRange(0, 999999); self.sp_preco.setDecimals(2); self.sp_preco.setFixedHeight(38)
        c2.addWidget(self.sp_preco)
        r1.addLayout(c1); r1.addLayout(c2)
        form.addLayout(r1)

        form.addWidget(lbl("Observação"))
        self.inp_obs = QLineEdit(); self.inp_obs.setFixedHeight(38)
        form.addWidget(self.inp_obs)

        form.addSpacing(8)
        btn = QPushButton(f"{icone}  Confirmar {nome}")
        btn.setFixedHeight(44)
        btn.setStyleSheet(f"background:{cor}; color:white; border:none; border-radius:8px; font-size:14px; font-weight:700;")
        btn.clicked.connect(self._confirmar)
        form.addWidget(btn)

        lay.addWidget(card)
        lay.addStretch()

    def _filtrar_produtos(self):
        self.atualizar()

    def atualizar(self):
        busca = self.inp_busca.text() if hasattr(self, "inp_busca") else ""
        self._prods = listar_produtos(busca)
        self.cb_prod.blockSignals(True)
        self.cb_prod.clear()
        for p in self._prods:
            self.cb_prod.addItem(f"[{p['codigo']}]  {p['nome']}  —  Estoque: {p['quantidade']} {p['unidade']}")
        self.cb_prod.blockSignals(False)
        self._on_produto_change()

    def _on_produto_change(self):
        idx = self.cb_prod.currentIndex()
        if idx >= 0 and hasattr(self, "_prods") and self._prods:
            p = self._prods[idx]
            cor = C["red"] if p["quantidade"] == 0 else (C["orange"] if p["quantidade"] <= p["estoque_minimo"] else C["green"])
            self.lbl_estoque.setText(f"  Estoque atual: {p['quantidade']} {p['unidade']}   |   Mínimo: {p['estoque_minimo']}")
            self.lbl_estoque.setStyleSheet(f"color:{cor}; font-size:12px; font-weight:600;")
            if self.tipo == "ENTRADA":
                self.sp_preco.setValue(p["preco_custo"])
            else:
                self.sp_preco.setValue(p["preco_venda"])

    def _confirmar(self):
        idx = self.cb_prod.currentIndex()
        if idx < 0 or not self._prods:
            warn(self, "Selecione um produto."); return
        p = self._prods[idx]
        qtd = self.sp_qtd.value()
        s, msg = registrar_movimentacao(p["id"], self.tipo, qtd, self.sp_preco.value(), self.inp_obs.text().strip())
        (ok if s else err)(self, msg)
        if s:
            self.sp_qtd.setValue(1)
            self.inp_obs.clear()
            self.atualizar()
            self.sinal_atualizar.emit()


# ─── HISTÓRICO ────────────────────────────────────────────────────────────────

class HistoricoPage(QWidget):
    def __init__(self):
        super().__init__()
        self._build()
        self.atualizar()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)

        tit = QLabel("📋  Histórico de Movimentações")
        tit.setStyleSheet(f"font-size:22px; font-weight:800; color:{C['txt']};")
        lay.addWidget(tit)

        filtros = QHBoxLayout()
        self.inp_busca = QLineEdit()
        self.inp_busca.setPlaceholderText("🔍  Buscar produto...")
        self.inp_busca.setFixedHeight(38)
        self.inp_busca.textChanged.connect(self.atualizar)

        self.cb_tipo = QComboBox()
        self.cb_tipo.setFixedHeight(38)
        self.cb_tipo.setFixedWidth(160)
        self.cb_tipo.addItems(["Todos", "ENTRADA", "SAIDA"])
        self.cb_tipo.currentTextChanged.connect(self.atualizar)

        btn_att = QPushButton("🔄  Atualizar")
        btn_att.setFixedHeight(38)
        btn_att.setProperty("class", "secondary")
        btn_att.clicked.connect(self.atualizar)

        filtros.addWidget(self.inp_busca)
        filtros.addWidget(QLabel("Tipo:"))
        filtros.addWidget(self.cb_tipo)
        filtros.addWidget(btn_att)
        lay.addLayout(filtros)

        self.tabela = make_table(
            ["ID", "Código", "Produto", "Tipo", "Qtd", "Preço Un.", "Total (R$)", "Data/Hora", "Observação"],
            [50, 90, None, 90, 70, 90, 100, 140, 160]
        )
        lay.addWidget(self.tabela)

        self.lbl_total = QLabel("")
        self.lbl_total.setStyleSheet(f"color:{C['txt2']}; font-size:12px;")
        lay.addWidget(self.lbl_total)

    def atualizar(self):
        tipo = self.cb_tipo.currentText() if hasattr(self, "cb_tipo") else ""
        busca = self.inp_busca.text() if hasattr(self, "inp_busca") else ""
        rows = listar_movimentacoes(tipo, busca)
        self.tabela.setRowCount(0)
        for r in rows:
            row = self.tabela.rowCount()
            self.tabela.insertRow(row)
            cor = C["green"] if r["tipo"] == "ENTRADA" else C["red"]
            self.tabela.setItem(row, 0, item(r["id"], centro=True))
            self.tabela.setItem(row, 1, item(r["codigo"], C["cyan"]))
            self.tabela.setItem(row, 2, item(r["nome"]))
            self.tabela.setItem(row, 3, item(r["tipo"], cor, True))
            self.tabela.setItem(row, 4, item(r["quantidade"], cor, True))
            self.tabela.setItem(row, 5, item(f"{r['preco_unit']:.2f}", C["txt2"], True))
            self.tabela.setItem(row, 6, item(f"{r['total']:.2f}", C["txt2"], True))
            self.tabela.setItem(row, 7, item(r["data_hora"], C["txt2"], True))
            self.tabela.setItem(row, 8, item(r["observacao"] or "—", C["muted"]))
        self.lbl_total.setText(f"{len(rows)} registro(s)")


# ─── RELATÓRIOS ───────────────────────────────────────────────────────────────

class RelatorioPage(QWidget):
    def __init__(self):
        super().__init__()
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)

        tit = QLabel("📊  Relatório de Estoque")
        tit.setStyleSheet(f"font-size:22px; font-weight:800; color:{C['txt']};")
        lay.addWidget(tit)

        btn_row = QHBoxLayout()
        btn_gerar = QPushButton("🔄  Gerar Relatório")
        btn_gerar.setFixedHeight(38)
        btn_gerar.clicked.connect(self.atualizar)
        btn_row.addWidget(btn_gerar)
        btn_row.addStretch()
        lay.addLayout(btn_row)

        # Resumo
        self.card_resumo = Card()
        resumo_lay = QHBoxLayout(self.card_resumo)
        resumo_lay.setContentsMargins(20, 14, 20, 14)
        self.lbl_res = QLabel("Clique em 'Gerar Relatório' para carregar.")
        self.lbl_res.setStyleSheet(f"color:{C['txt2']}; font-size:13px;")
        resumo_lay.addWidget(self.lbl_res)
        lay.addWidget(self.card_resumo)

        self.tabela = make_table(
            ["Código", "Nome", "Categoria", "Un.", "Qtd", "Mín.", "Custo (R$)", "Venda (R$)", "Valor Total (R$)"],
            [90, None, 120, 60, 70, 60, 100, 100, 120]
        )
        lay.addWidget(self.tabela)

    def atualizar(self):
        rows = gerar_relatorio_estoque()
        self.tabela.setRowCount(0)
        tot_itens = 0; tot_valor = 0
        for r in rows:
            row = self.tabela.rowCount()
            self.tabela.insertRow(row)
            qtd_cor = C["red"] if r["quantidade"] == 0 else (C["orange"] if r["quantidade"] <= r["estoque_minimo"] else C["green"])
            self.tabela.setItem(row, 0, item(r["codigo"], C["cyan"]))
            self.tabela.setItem(row, 1, item(r["nome"]))
            self.tabela.setItem(row, 2, item(r["categoria"], C["txt2"]))
            self.tabela.setItem(row, 3, item(r["unidade"], centro=True))
            self.tabela.setItem(row, 4, item(r["quantidade"], qtd_cor, True))
            self.tabela.setItem(row, 5, item(r["estoque_minimo"], C["txt2"], True))
            self.tabela.setItem(row, 6, item(f"{r['preco_custo']:.2f}", centro=True))
            self.tabela.setItem(row, 7, item(f"{r['preco_venda']:.2f}", centro=True))
            self.tabela.setItem(row, 8, item(f"{r['valor_total']:.2f}", C["green"], True))
            tot_itens += r["quantidade"]
            tot_valor += r["valor_total"]
        self.lbl_res.setText(
            f"  {len(rows)} produtos  |  "
            f"Total em estoque: {tot_itens} itens  |  "
            f"Valor total (venda): R$ {tot_valor:,.2f}"
        )
        self.lbl_res.setStyleSheet(f"color:{C['green']}; font-size:13px; font-weight:600;")


# ─── JANELA PRINCIPAL ─────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Controle de Estoque")
        self.setMinimumSize(1200, 720)
        self.resize(1400, 800)
        self._build()
        self._ir_para(0)

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(f"background:{C['bg2']}; border-right:1px solid {C['border']};")
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(12, 0, 12, 16)
        sb.setSpacing(4)

        logo_frame = QFrame()
        logo_frame.setFixedHeight(72)
        logo_lay = QVBoxLayout(logo_frame)
        logo_lay.setContentsMargins(4, 16, 4, 8)
        lbl_logo = QLabel("📦  Estoque Pro")
        lbl_logo.setStyleSheet(f"color:{C['blue']}; font-size:17px; font-weight:800;")
        lbl_sub = QLabel("v2.0  —  Gestão de Estoque")
        lbl_sub.setStyleSheet(f"color:{C['muted']}; font-size:10px;")
        logo_lay.addWidget(lbl_logo)
        logo_lay.addWidget(lbl_sub)
        sb.addWidget(logo_frame)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{C['border']};")
        sb.addWidget(sep)
        sb.addSpacing(8)

        menus = [
            ("Dashboard",  "🏠"),
            ("Produtos",   "📦"),
            ("Entrada",    "📥"),
            ("Saída",      "📤"),
            ("Histórico",  "📋"),
            ("Relatórios", "📊"),
        ]
        self.btns = []
        for i, (nome, ico) in enumerate(menus):
            btn = SidebarBtn(nome, ico)
            btn.clicked.connect(lambda _, idx=i: self._ir_para(idx))
            sb.addWidget(btn)
            self.btns.append(btn)

        sb.addStretch()
        sep2 = QFrame(); sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet(f"color:{C['border']};")
        sb.addWidget(sep2)
        lbl_rodape = QLabel("Python + PyQt5 + SQLite")
        lbl_rodape.setStyleSheet(f"color:{C['muted']}; font-size:10px; padding:4px 0;")
        sb.addWidget(lbl_rodape)
        root.addWidget(sidebar)

        # Stack de páginas
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background:{C['bg']};")

        self.pg_dash    = DashboardPage()
        self.pg_prods   = ProdutosPage()
        self.pg_entrada = MovimentacaoPage("ENTRADA")
        self.pg_saida   = MovimentacaoPage("SAIDA")
        self.pg_hist    = HistoricoPage()
        self.pg_rel     = RelatorioPage()

        for pg in [self.pg_dash, self.pg_prods, self.pg_entrada,
                   self.pg_saida, self.pg_hist, self.pg_rel]:
            self.stack.addWidget(pg)

        for pg in [self.pg_entrada, self.pg_saida, self.pg_prods]:
            pg.sinal_atualizar.connect(self._atualizar_dashboard)

        root.addWidget(self.stack)

    def _ir_para(self, idx):
        for i, b in enumerate(self.btns):
            b.setChecked(i == idx)
        self.stack.setCurrentIndex(idx)
        pg = self.stack.currentWidget()
        if hasattr(pg, "atualizar"):
            pg.atualizar()

    def _atualizar_dashboard(self):
        self.pg_dash.atualizar()


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    inicializar_banco()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    app.setFont(QFont("Segoe UI", 13))
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()