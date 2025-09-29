from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QListWidget, QListWidgetItem,
    QInputDialog, QLineEdit, QMessageBox, QDateEdit, QHBoxLayout, QDialog, QComboBox, QToolBar, QAction, QSpacerItem, QSizePolicy, QFileDialog
)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QColor, QIcon
import sys
import datetime
import os
import json

# Diálogo para criar/editar tarefas
class TaskDialog(QDialog):
    def __init__(self, nome='', detalhes='', prazo=None, rotina=False, dia_semana=None, horario=None, prioridade="Média"):
        super().__init__()
        self.setWindowTitle("Detalhes da Tarefa")

        # Guarda os dados iniciais da tarefa
        self.nome = nome
        self.detalhes = detalhes
        self.prazo = prazo
        self.rotina = rotina
        self.dia_semana = dia_semana
        self.horario = horario

        # Estilo visual do diálogo
        self.setStyleSheet("""
            QDialog {
                background-color: #282a36;
                color: #f8f8f2;
                font-size: 14px;
                font-family: Segoe UI, Arial, sans-serif;
            }
            QLabel {
                color: #ffb86c;
                font-weight: bold;
            }
            QLineEdit, QDateEdit, QComboBox {
                background: #44475a;
                color: #f8f8f2;
                border: 1px solid #6272a4;
                border-radius: 4px;
                padding: 3px;
                margin-bottom: 4px;
            }
            QPushButton {
                background-color: #ffb86c;
                color: #23272e;
                border: none;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: bold;
                margin-right: 6px;
                margin-bottom: 4px;
            }
            QPushButton:hover {
                background-color: #ff9f43;
            }
        """)

        layout = QVBoxLayout()
        # Campo para nome da tarefa
        self.nome_input = QLineEdit(self.nome)
        layout.addWidget(QLabel("Nome da tarefa:"))
        layout.addWidget(self.nome_input)

        # Campo para detalhes da tarefa
        self.detalhes_input = QLineEdit(self.detalhes)
        layout.addWidget(QLabel("Detalhes:"))
        layout.addWidget(self.detalhes_input)

        # Campo para prazo (data)
        self.prazo_input = QDateEdit()
        self.prazo_input.setCalendarPopup(True)
        if self.prazo:
            try:
                dia, mes, ano = map(int, self.prazo.split("/"))
                self.prazo_input.setDate(QDate(ano, mes, dia))
            except Exception:
                self.prazo_input.setDate(QDate.currentDate())
        else:
            self.prazo_input.setDate(QDate.currentDate())
        layout.addWidget(QLabel("Prazo (opcional):"))
        layout.addWidget(self.prazo_input)

        # Combo para definir se é rotina semanal
        self.rotina_combo = QComboBox()
        self.rotina_combo.addItem("Não é rotina")
        self.rotina_combo.addItem("Rotina semanal")
        layout.addWidget(QLabel("Tipo:"))
        layout.addWidget(self.rotina_combo)
        if self.rotina:
            self.rotina_combo.setCurrentIndex(1)

        # Combo para escolher o dia da semana (caso rotina)
        self.dia_semana_combo = QComboBox()
        self.dia_semana_combo.addItems(["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"])
        layout.addWidget(QLabel("Dia da semana (para rotina):"))
        layout.addWidget(self.dia_semana_combo)
        if self.dia_semana:
            idx = self.dia_semana_combo.findText(self.dia_semana)
            if idx >= 0:
                self.dia_semana_combo.setCurrentIndex(idx)

        # Campo para horário (caso rotina)
        self.horario_input = QLineEdit(self.horario if self.horario else "")
        self.horario_input.setPlaceholderText("Ex: 14:00")
        layout.addWidget(QLabel("Horário (para rotina):"))
        layout.addWidget(self.horario_input)

        # Combo para prioridade
        self.prioridade_combo = QComboBox()
        self.prioridade_combo.addItems(["Baixa", "Média", "Alta"])
        layout.addWidget(QLabel("Prioridade (opcional):"))
        layout.addWidget(self.prioridade_combo)
        if prioridade:
            idx = self.prioridade_combo.findText(prioridade)
            if idx >= 0:
                self.prioridade_combo.setCurrentIndex(idx)

        # Botões OK e Cancelar
        btns = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)
        self.setLayout(layout)

    # Retorna os dados preenchidos no diálogo
    def get_data(self):
        nome = self.nome_input.text()
        detalhes = self.detalhes_input.text()
        prazo = self.prazo_input.date().toString("dd/MM/yyyy") if self.prazo_input.date() else ""
        rotina = self.rotina_combo.currentIndex() == 1
        dia_semana = self.dia_semana_combo.currentText() if rotina else ""
        horario = self.horario_input.text() if rotina else ""
        prioridade = self.prioridade_combo.currentText()
        return nome, detalhes, prazo, rotina, dia_semana, horario, prioridade

# Classe principal da aplicação
class TaskFlow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("TaskFlow - Gerenciador de Tarefas")
        self.setGeometry(100, 100, 900, 600)

        # Estilo geral da janela principal
        self.setStyleSheet("""
            QWidget {
                background-color: #23272e;
                color: #f8f8f2;
                font-size: 14px;
                font-family: Segoe UI, Arial, sans-serif;
            }
            QLabel {
                font-weight: bold;
                color: #ffb86c;
                margin-top: 8px;
                margin-bottom: 2px;
            }
            QListWidget {
                background: #282a36;
                border: 1px solid #44475a;
                border-radius: 6px;
                padding: 2px;
                margin-bottom: 8px;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 2px 4px;
                min-height: 18px;
            }
            QPushButton {
                background-color: #ffb86c;
                color: #23272e;
                border: none;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: bold;
                margin-right: 6px;
                margin-bottom: 4px;
            }
            QPushButton:hover {
                background-color: #ff9f43;
            }
            QLineEdit, QDateEdit, QComboBox {
                background: #44475a;
                color: #f8f8f2;
                border: 1px solid #6272a4;
                border-radius: 4px;
                padding: 3px;
                margin-bottom: 4px;
            }
            QToolBar {
                background: #282a36;
                border-bottom: 2px solid #ffb86c;
                spacing: 8px;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(6)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Barra de ferramentas no topo
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setStyleSheet("QToolBar { padding: 6px 12px; }")

        # Botão para adicionar tarefa
        add_action = QAction(QIcon.fromTheme("list-add"), "Adicionar", self)
        add_action.triggered.connect(self.add_task)
        toolbar.addAction(add_action)

        # Botão para remover tarefa
        remove_action = QAction(QIcon.fromTheme("edit-delete"), "Remover", self)
        remove_action.triggered.connect(self.remove_task)
        toolbar.addAction(remove_action)

        # Botão para marcar tarefa como concluída
        complete_action = QAction(QIcon.fromTheme("emblem-ok"), "Concluir", self)
        complete_action.triggered.connect(self.mark_completed)
        toolbar.addAction(complete_action)

        # Botão para visualizar rotinas semanais
        calendar_action = QAction(QIcon.fromTheme("view-calendar"), "Rotinas Semanais", self)
        calendar_action.triggered.connect(self.show_weekly_calendar)
        toolbar.addAction(calendar_action)

        # Espaços para centralizar o título
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        toolbar.addWidget(spacer)

        # Título centralizado
        title = QLabel("TASKFLOW")
        title.setStyleSheet("color: #ffb86c; font-size: 22px; font-weight: bold; letter-spacing: 2px;")
        toolbar.addWidget(title)

        spacer2 = QWidget()
        spacer2.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        toolbar.addWidget(spacer2)

        main_layout.addWidget(toolbar)

        # Barra com os dias da semana
        days_layout = QHBoxLayout()
        days = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        for day in days:
            lbl = QLabel(day)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("color: #8be9fd; font-size: 13px; font-weight: bold;")
            days_layout.addWidget(lbl)
        main_layout.addLayout(days_layout)

        # Lista de pendências (maior)
        self.pending_tasks = QListWidget()
        self.pending_tasks.setMinimumHeight(260)#260
        self.pending_tasks.setMaximumHeight(350)#350
        self.pending_tasks.setSelectionMode(QListWidget.ExtendedSelection)
        main_layout.addWidget(QLabel("📌 Pendências"))
        main_layout.addWidget(self.pending_tasks, stretch=2)

        # Listas menores para progresso e concluído
        self.in_progress_tasks = QListWidget()
        self.in_progress_tasks.setMaximumHeight(90)
        self.completed_tasks = QListWidget()
        self.completed_tasks.setMaximumHeight(90)

        self.pending_tasks.itemDoubleClicked.connect(self.edit_task)
        self.in_progress_tasks.itemDoubleClicked.connect(self.edit_task)
        self.completed_tasks.itemDoubleClicked.connect(self.edit_task)

        main_layout.addWidget(QLabel("🚀 Em Progresso"))
        main_layout.addWidget(self.in_progress_tasks)
        main_layout.addWidget(QLabel("✅ Concluído"))
        main_layout.addWidget(self.completed_tasks)

        # Botões em linha
        btn_layout = QHBoxLayout()
        add_task_button = QPushButton("Adicionar Tarefa")
        add_task_button.setFixedHeight(22)
        add_task_button.clicked.connect(self.add_task)
        btn_layout.addWidget(add_task_button)

        remove_task_button = QPushButton("Remover Tarefa")
        remove_task_button.setFixedHeight(22)
        remove_task_button.clicked.connect(self.remove_task)
        btn_layout.addWidget(remove_task_button)

        complete_task_button = QPushButton("Marcar como Concluída")
        complete_task_button.setFixedHeight(22)
        complete_task_button.clicked.connect(self.mark_completed)
        btn_layout.addWidget(complete_task_button)

        calendar_button = QPushButton("Ver Rotinas Semanais")
        calendar_button.setFixedHeight(22)
        calendar_button.clicked.connect(self.show_weekly_calendar)
        btn_layout.addWidget(calendar_button)

        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)
        self.routine_tasks = []

        self.save_folder = self.load_save_folder()
        self.load_tasks()

    def load_save_folder(self):
        config_path = os.path.join(os.path.dirname(__file__), "config.txt")
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                folder = f.read().strip()
            if os.path.isdir(folder):
                return folder
        # Primeira vez: pedir ao usuário
        folder = QFileDialog.getExistingDirectory(self, "Escolha a pasta para salvar as tarefas")
        if folder:
            with open(config_path, "w", encoding="utf-8") as f:
                f.write(folder)
            return folder
        else:
            QMessageBox.warning(self, "Aviso", "Nenhuma pasta selecionada. O programa será fechado.")
            sys.exit(0)

    def save_tasks(self):
        data = {
            "pending": [self._item_to_dict(self.pending_tasks.item(i)) for i in range(self.pending_tasks.count())],
            "in_progress": [self._item_to_dict(self.in_progress_tasks.item(i)) for i in range(self.in_progress_tasks.count())],
            "completed": [self._item_to_dict(self.completed_tasks.item(i)) for i in range(self.completed_tasks.count())],
            "routine": self.routine_tasks
        }
        path = os.path.join(self.save_folder, "tasks.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_tasks(self):
        path = os.path.join(self.save_folder, "tasks.json")
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.pending_tasks.clear()
        self.in_progress_tasks.clear()
        self.completed_tasks.clear()
        for item in data.get("pending", []):
            self.pending_tasks.addItem(self._dict_to_item(item))
        for item in data.get("in_progress", []):
            self.in_progress_tasks.addItem(self._dict_to_item(item))
        for item in data.get("completed", []):
            self.completed_tasks.addItem(self._dict_to_item(item))
        self.routine_tasks = data.get("routine", [])

    def _item_to_dict(self, item):
        return {
            "text": item.text(),
            "tooltip": item.toolTip(),
            "bg": item.background().color().name()
        }

    def _dict_to_item(self, d):
        item = QListWidgetItem(d["text"])
        item.setToolTip(d.get("tooltip", ""))
        item.setBackground(QColor(d.get("bg", "#ffffff")))
        return item

    def add_task(self):
        dialog = TaskDialog()
        if dialog.exec_():
            nome, detalhes, prazo, rotina, dia_semana, horario, prioridade = dialog.get_data()
            if nome.strip():
                if rotina:
                    self.routine_tasks.append((nome, detalhes, dia_semana, horario, prioridade))
                else:
                    # Visualização compacta: nome | prazo | prioridade
                    resumo = nome
                    if prazo:
                        resumo += f" | {prazo}"
                    if prioridade:
                        resumo += f" | {prioridade[0].upper()}"
                    item = QListWidgetItem(resumo)
                    # Cor conforme prioridade
                    if prioridade == "Alta":
                        item.setBackground(QColor("#ff5555"))
                    elif prioridade == "Média":
                        item.setBackground(QColor("#ffe066"))
                    else:
                        item.setBackground(QColor("#50fa7b"))
                    item.setToolTip(f"{nome}\n{detalhes}\nPrazo: {prazo}\nPrioridade: {prioridade}")
                    self.pending_tasks.addItem(item)

    def edit_task(self, item):
        texto = item.text().split('|')
        nome_atual = texto[0].strip()
        prazo_atual = ""
        prioridade_atual = "Média"
        if len(texto) > 1:
            for parte in texto[1:]:
                parte = parte.strip()
                if parte in ["B", "M", "A"]:
                    prioridade_atual = {"B": "Baixa", "M": "Média", "A": "Alta"}[parte]
                elif "/" in parte:
                    prazo_atual = parte
        # Corrige detalhes_atual para evitar erro se não houver tooltip
        detalhes_atual = ""
        if item.toolTip():
            tooltip_lines = item.toolTip().split('\n')
            if len(tooltip_lines) > 1:
                detalhes_atual = tooltip_lines[1]
        # Passa todos argumentos para TaskDialog
        dialog = TaskDialog(nome_atual, detalhes_atual, prazo_atual, False, None, "", prioridade_atual)
        if dialog.exec_():
            nome, detalhes, prazo, rotina, dia_semana, horario, prioridade = dialog.get_data()
            if nome.strip():
                resumo = nome
                if prazo:
                    resumo += f" | {prazo}"
                if prioridade:
                    resumo += f" | {prioridade[0].upper()}"
                item.setText(resumo)
                item.setToolTip(f"{nome}\n{detalhes}\nPrazo: {prazo}\nPrioridade: {prioridade}")
                if prioridade == "Alta":
                    item.setBackground(QColor("#ff5555"))
                elif prioridade == "Média":
                    item.setBackground(QColor("#ffe066"))
                else:
                    item.setBackground(QColor("#50fa7b"))

    def remove_task(self):
        for task_list in [self.pending_tasks, self.in_progress_tasks, self.completed_tasks]:
            selected_items = task_list.selectedItems()
            if selected_items:
                for item in selected_items:
                    task_list.takeItem(task_list.row(item))
                break

    def mark_completed(self):
        for task_list in [self.pending_tasks, self.in_progress_tasks]:
            selected_items = task_list.selectedItems()
            if selected_items:
                for item in selected_items:
                    self.completed_tasks.addItem(item.text())
                    task_list.takeItem(task_list.row(item))
                break

    def show_weekly_calendar(self):
        dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        calendario = {dia: [] for dia in dias}
        for nome, detalhes, dia_semana, horario, prioridade in self.routine_tasks:
            if dia_semana in calendario:
                calendario[dia_semana].append(f"{horario} - {nome}: {detalhes} [{prioridade}]")
        texto = ""
        for dia in dias:
            texto += f"{dia}:\n"
            if calendario[dia]:
                texto += "\n".join(calendario[dia]) + "\n"
            else:
                texto += "Sem tarefas\n"
            texto += "\n"
        QMessageBox.information(self, "Rotina Semanal", texto)

    def check_and_move_overdue_tasks(self):
        today = QDate.currentDate()
        items_to_move = []
        for i in range(self.pending_tasks.count()):
            item = self.pending_tasks.item(i)
            # Extrai o prazo do texto do item
            texto = item.text().split('|')
            prazo = ""
            if len(texto) > 1:
                for parte in texto[1:]:
                    parte = parte.strip()
                    if "/" in parte:
                        prazo = parte
            if prazo:
                try:
                    dia, mes, ano = map(int, prazo.split("/"))
                    prazo_date = QDate(ano, mes, dia)
                    if prazo_date < today:
                        items_to_move.append(item)
                except Exception:
                    continue
        # Move os itens vencidos
        for item in items_to_move:
            self.in_progress_tasks.addItem(item.text())
            self.pending_tasks.takeItem(self.pending_tasks.row(item))

    def closeEvent(self, event):
        self.save_tasks()
        event.accept()

# Inicializando aplicativo
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskFlow()
    window.show()
    sys.exit(app.exec_())