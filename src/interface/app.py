import winreg
import os
import sys
import logging
import threading
from pathlib import Path
from datetime import datetime
from tkinter import messagebox

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from history import record_execution, load_history, format_history_entry

import customtkinter as ctk

from translations import get_windows_language, translate
from profiles import get_user_profiles
from cleaner import clean_temp_directory
import installer


def get_windows_theme():
    """Detecta o tema claro ou escuro do Windows."""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        )

        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)

        return "light" if value == 1 else "dark"

    except Exception:
        return "light"


class WindowsAutoCleaner(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.language = get_windows_language()
        ctk.set_appearance_mode(get_windows_theme())

        self.cleaning_running = False
        self.history_entries = []

        self.configure_logging()

        self.title(self.tr("app_title"))
        self.geometry("1000x650")
        self.minsize(850, 550)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.pages = {}
        self.nav_buttons = {}

        self.create_sidebar()
        self.create_pages()

        self.show_page("home")

    # Tradução
    def tr(self, key):
        return translate(self.language, key)

    def configure_logging(self):
        log_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        log_dir = log_dir / "WindowsAutoCleaner" / "Logs"
        log_dir.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger("WindowsAutoCleaner.GUI")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.FileHandler(
                log_dir / "cleanup.log",
                encoding="utf-8"
            )

            handler.setFormatter(logging.Formatter(
                "%(asctime)s - %(levelname)s - %(message)s"
            ))

            self.logger.addHandler(handler)

    def ui_text(self, key):
        messages = {
            "pt": {
                "working_simulation": "Analisando arquivos... aguarde.",
                "working_cleaning": "Executando limpeza... aguarde.",
                "simulation_result": (
                    "SIMULAÇÃO CONCLUÍDA\n"
                    "Arquivos elegíveis: {files}\n"
                    "Espaço que poderia ser liberado: {size:.2f} MB\n"
                    "Nenhum arquivo foi excluído."
                ),
                "cleaning_result": (
                    "LIMPEZA CONCLUÍDA\n"
                    "Arquivos excluídos: {files}\n"
                    "Espaço liberado: {size:.2f} MB\n"
                    "Arquivos em uso: {in_use}\n"
                    "Acessos negados: {denied}\n"
                    "Outros erros: {errors}"
                ),
                "confirm_title": "Confirmar limpeza",
                "confirm_message": (
                    "Isso excluirá os arquivos elegíveis da pasta Temp "
                    "do usuário atual. Com idade mínima igual a 0, arquivos "
                    "de qualquer idade podem ser excluídos. Deseja continuar?"
                ),
                "error": "Não foi possível concluir a operação: {error}",
                "already_running": "Já existe uma operação em andamento.",
                "no_profile": "Não foi possível localizar o perfil do usuário atual.",
                "no_temp": "A pasta Temp do usuário atual não foi encontrada.",
                "history_line": "{date} — {mode}: {files} arquivos; {size:.2f} MB.",
            },
            "en": {
                "working_simulation": "Analyzing files... please wait.",
                "working_cleaning": "Cleaning files... please wait.",
                "simulation_result": (
                    "SIMULATION COMPLETED\n"
                    "Eligible files: {files}\n"
                    "Space that could be freed: {size:.2f} MB\n"
                    "No files were deleted."
                ),
                "cleaning_result": (
                    "CLEANING COMPLETED\n"
                    "Files deleted: {files}\n"
                    "Space freed: {size:.2f} MB\n"
                    "Files in use: {in_use}\n"
                    "Access denied: {denied}\n"
                    "Other errors: {errors}"
                ),
                "confirm_title": "Confirm cleaning",
                "confirm_message": (
                    "This will delete eligible files from the current user's "
                    "Temp folder. With minimum age set to 0, files of any age "
                    "may be deleted. Continue?"
                ),
                "error": "The operation could not be completed: {error}",
                "already_running": "An operation is already running.",
                "no_profile": "Could not locate the current user's profile.",
                "no_temp": "The current user's Temp folder was not found.",
                "history_line": "{date} — {mode}: {files} files; {size:.2f} MB.",
            },
            "es": {
                "working_simulation": "Analizando archivos... espera.",
                "working_cleaning": "Ejecutando limpieza... espera.",
                "simulation_result": (
                    "SIMULACIÓN COMPLETADA\n"
                    "Archivos elegibles: {files}\n"
                    "Espacio que podría liberarse: {size:.2f} MB\n"
                    "No se eliminó ningún archivo."
                ),
                "cleaning_result": (
                    "LIMPIEZA COMPLETADA\n"
                    "Archivos eliminados: {files}\n"
                    "Espacio liberado: {size:.2f} MB\n"
                    "Archivos en uso: {in_use}\n"
                    "Acceso denegado: {denied}\n"
                    "Otros errores: {errors}"
                ),
                "confirm_title": "Confirmar limpieza",
                "confirm_message": (
                    "Esto eliminará los archivos elegibles de la carpeta "
                    "Temp del usuario actual. Con antigüedad mínima 0, "
                    "se pueden eliminar archivos de cualquier antigüedad. "
                    "¿Deseas continuar?"
                ),
                "error": "No se pudo completar la operación: {error}",
                "already_running": "Ya hay una operación en curso.",
                "no_profile": "No se pudo localizar el perfil del usuario actual.",
                "no_temp": "No se encontró la carpeta Temp del usuario actual.",
                "history_line": "{date} — {mode}: {files} archivos; {size:.2f} MB.",
            },
        }

        language_messages = messages.get(self.language, messages["en"])
        return language_messages[key]

    # Menu lateral
    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=210,
            corner_radius=0
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text=self.tr("app_title"),
            font=("Segoe UI", 18, "bold")
        ).pack(
            padx=20,
            pady=(30, 35)
        )

        nav_items = [
            ("home", "home"),
            ("schedule", "schedule"),
            ("manual", "manual_cleaning"),
            ("history", "history"),
        ]

        for page_id, translation_key in nav_items:

            button = ctk.CTkButton(
                self.sidebar,
                text=self.tr(translation_key),
                anchor="w",
                height=38,
                corner_radius=5,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray85", "gray25"),
                command=lambda p=page_id: self.show_page(p)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=3
            )

            self.nav_buttons[page_id] = button

    # Criação das páginas
    def create_pages(self):

        self.pages["home"] = self.create_home()
        self.pages["schedule"] = self.create_schedule()
        self.pages["manual"] = self.create_manual()
        self.pages["history"] = self.create_history()

    # Navegação
    def show_page(self, page_id):

        for page in self.pages.values():
            page.grid_forget()

        self.pages[page_id].grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=35,
            pady=30
        )

        for name, button in self.nav_buttons.items():

            if name == page_id:
                button.configure(fg_color=("gray80", "gray30"))
            else:
                button.configure(fg_color="transparent")

        if page_id == "home":
            self.refresh_home()

    # Título das páginas
    def create_title(self, parent, title, description):

        ctk.CTkLabel(
            parent,
            text=title,
            font=("Segoe UI", 28, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        ctk.CTkLabel(
            parent,
            text=description,
            font=("Segoe UI", 13),
            text_color=("gray40", "gray70")
        ).pack(
            anchor="w",
            pady=(0, 25)
        )

    # Cartões da página inicial
    def create_card(self, parent, title, value, key):

        card = ctk.CTkFrame(
            parent,
            corner_radius=12
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 13),
            text_color=("gray40", "gray70")
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 5)
        )

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 22, "bold")
        )

        value_label.pack(
            anchor="w",
            padx=18,
            pady=(0, 18)
        )

        self.home_values[key] = value_label

        return card

    # Página inicial
    def create_home(self):

        page = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.create_title(
            page,
            self.tr("home"),
            self.tr("home_description")
        )

        self.home_values = {}

        # Indicadores
        cards_frame = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        cards_frame.pack(
            fill="x",
            pady=10
        )

        cards_frame.grid_columnconfigure((0, 1), weight=1)

        labels = {
            "pt": [
                "Arquivos analisados",
                "Arquivos excluídos",
                "Espaço liberado",
                "Última execução"
            ],
            "en": [
                "Files analyzed",
                "Files deleted",
                "Space freed",
                "Last execution"
            ],
            "es": [
                "Archivos analizados",
                "Archivos eliminados",
                "Espacio liberado",
                "Última ejecución"
            ]
        }

        titles = labels.get(self.language, labels["en"])

        cards = [
            (titles[0], "0", "files_found"),
            (titles[1], "0", "files_deleted"),
            (titles[2], "0 MB", "space_freed"),
            (titles[3], "Nenhuma", "last_execution")
        ]

        for index, (title, value, key) in enumerate(cards):

            card = self.create_card(
                cards_frame,
                title,
                value,
                key
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=8,
                pady=8
            )

        # Execuções recentes
        recent_title = {
            "pt": "Execuções recentes",
            "en": "Recent executions",
            "es": "Ejecuciones recientes"
        }

        ctk.CTkLabel(
            page,
            text=recent_title.get(self.language, recent_title["en"]),
            font=("Segoe UI", 17, "bold")
        ).pack(
            anchor="w",
            pady=(25, 10)
        )

        self.home_recent_text = ctk.CTkTextbox(
            page,
            height=160,
            corner_radius=10
        )

        self.home_recent_text.pack(
            fill="both",
            expand=True
        )

        self.home_recent_text.configure(state="disabled")

        return page

    # Atualização do Dashboard
    def refresh_home(self):

        try:
            entries = load_history()

            total_found = sum(
                entry.get("files_found", 0)
                for entry in entries
            )

            total_deleted = sum(
                entry.get("files_deleted", 0)
                for entry in entries
            )

            total_bytes = sum(
                entry.get("bytes_freed", 0)
                for entry in entries
            )

            total_mb = total_bytes / (1024 ** 2)

            if total_mb >= 1024:
                space = f"{total_mb / 1024:.2f} GB"
            else:
                space = f"{total_mb:.2f} MB"

            if entries:
                last = entries[0]

                try:
                    last_date = datetime.fromisoformat(
                        last["timestamp"]
                    ).astimezone().strftime("%d/%m/%Y %H:%M")
                except (ValueError, KeyError, TypeError):
                    last_date = "Data desconhecida"

                last_execution = (
                    f"{last.get('operation', 'Execução')}\n{last_date}"
                )
            else:
                last_execution = "Nenhuma"

            self.home_values["files_found"].configure(
                text=f"{total_found:,}".replace(",", ".")
            )

            self.home_values["files_deleted"].configure(
                text=f"{total_deleted:,}".replace(",", ".")
            )

            self.home_values["space_freed"].configure(
                text=space
            )

            self.home_values["last_execution"].configure(
                text=last_execution,
                font=("Segoe UI", 14, "bold")
            )

            # Últimas três execuções
            self.home_recent_text.configure(state="normal")
            self.home_recent_text.delete("1.0", "end")

            if entries:
                recent = entries[:3]

                text = "\n\n".join(
                    format_history_entry(entry)
                    for entry in recent
                )

                self.home_recent_text.insert("1.0", text)

            else:
                self.home_recent_text.insert(
                    "1.0",
                    self.tr("no_history")
                )

            self.home_recent_text.configure(state="disabled")

        except Exception:
            self.logger.exception("Falha ao atualizar Dashboard.")

    # Página de agendamento
    def create_schedule(self):

        page = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        page._scrollbar.grid_remove()

        page._parent_frame.bind(
            "<Configure>",
            lambda event: self.after_idle(
                lambda: self.update_scrollbar(page)
            )
        )

        page._parent_canvas.bind(
            "<Configure>",
            lambda event: self.after_idle(
                lambda: self.update_scrollbar(page)
            )
        )

        self.create_title(
            page,
            self.tr("schedule"),
            self.tr("schedule_description")
        )

        ctk.CTkLabel(
            page,
            text=self.tr("week_days"),
            font=("Segoe UI", 15, "bold")
        ).pack(
            anchor="w",
            pady=(5, 10)
        )

        days = [
            ("Monday", "monday"),
            ("Tuesday", "tuesday"),
            ("Wednesday", "wednesday"),
            ("Thursday", "thursday"),
            ("Friday", "friday"),
            ("Saturday", "saturday"),
            ("Sunday", "sunday")
        ]

        self.day_vars = {}

        days_frame = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        days_frame.pack(
            anchor="w",
            pady=(0, 20)
        )

        for day, translation_key in days:

            variable = ctk.BooleanVar(value=False)

            checkbox = ctk.CTkCheckBox(
                days_frame,
                text=self.tr(translation_key),
                variable=variable
            )

            checkbox.pack(
                anchor="w",
                pady=5
            )

            self.day_vars[day] = variable

        # Horário
        ctk.CTkLabel(
            page,
            text=self.tr("time"),
            font=("Segoe UI", 14, "bold")
        ).pack(
            anchor="w",
            pady=(5, 5)
        )

        self.time_entry = ctk.CTkEntry(
            page,
            width=150,
            placeholder_text="04:00"
        )

        self.time_entry.insert(0, "04:00")

        self.time_entry.pack(
            anchor="w",
            pady=(0, 15)
        )

        # Idade mínima
        ctk.CTkLabel(
            page,
            text=self.tr("minimum_age"),
            font=("Segoe UI", 14, "bold")
        ).pack(
            anchor="w",
            pady=(5, 5)
        )

        self.days_entry = ctk.CTkEntry(
            page,
            width=150
        )

        self.days_entry.insert(0, "0")

        self.days_entry.pack(
            anchor="w",
            pady=(0, 20)
        )

        # Botão salvar
        ctk.CTkButton(
            page,
            text=self.tr("save_settings"),
            command=self.save_schedule
        ).pack(
            anchor="w",
            pady=5
        )

        return page

    def update_scrollbar(self, page):

        content_height = page._parent_frame.winfo_reqheight()
        visible_height = page._parent_canvas.winfo_height()

        if content_height > visible_height:
            page._scrollbar.grid()
        else:
            page._scrollbar.grid_remove()

    # Salvar configurações
    def save_schedule(self):

        selected_days = [
            day
            for day, variable in self.day_vars.items()
            if variable.get()
        ]

        selected_time = self.time_entry.get()
        minimum_age = self.days_entry.get()

        try:
            datetime.strptime(selected_time, "%H:%M")

        except ValueError:
            messagebox.showwarning(
                "Horário inválido",
                "Informe um horário válido no formato HH:MM (ex.: 04:00).",
                parent=self
            )
            return

        try:
            minimum_age_value = int(minimum_age)

            if minimum_age_value < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Idade mínima inválida",
                "Informe um número inteiro maior ou igual a zero.",
                parent=self
            )
            return

        if not installer.is_admin():
            messagebox.showwarning(
                "Permissão necessária",
                "Para criar ou atualizar a tarefa do Windows, execute o Windows Auto Cleaner como administrador e tente novamente.",
                parent=self
            )
            return

        success, result = installer.install(
            days=minimum_age_value,
            run_time=selected_time,
            schedule_days=selected_days
        )

        if success:
            messagebox.showinfo("Agendamento salvo", result, parent=self)

            self.logger.info(
                "Agendamento salvo | Dias: %s | Horário: %s | Idade mínima: %s",
                selected_days or "Todos os dias",
                selected_time,
                minimum_age_value
            )

        else:
            messagebox.showerror("Erro no agendamento", result, parent=self)
            self.logger.error("Falha ao salvar agendamento: %s", result)

    # Página de limpeza manual
    def create_manual(self):

        page = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.create_title(
            page,
            self.tr("manual_cleaning"),
            self.tr("manual_description")
        )

        ctk.CTkLabel(
            page,
            text=self.tr("choose_operation"),
            font=("Segoe UI", 15, "bold")
        ).pack(
            anchor="w",
            pady=(10, 15)
        )

        self.simulate_button = ctk.CTkButton(
            page,
            text=self.tr("simulate"),
            width=200,
            command=self.simulate_cleaning
        )

        self.simulate_button.pack(
            anchor="w",
            pady=5
        )

        self.clean_button = ctk.CTkButton(
            page,
            text=self.tr("start_cleaning"),
            width=200,
            command=self.start_cleaning
        )

        self.clean_button.pack(
            anchor="w",
            pady=5
        )

        self.manual_status = ctk.CTkLabel(
            page,
            text=self.tr("waiting"),
            font=("Segoe UI", 13)
        )

        self.manual_status.pack(
            anchor="w",
            pady=25
        )

        return page

    def simulate_cleaning(self):
        self.run_cleaning(clean=False)

    def start_cleaning(self):

        confirmed = messagebox.askyesno(
            self.ui_text("confirm_title"),
            self.ui_text("confirm_message"),
            parent=self
        )

        if confirmed:
            self.run_cleaning(clean=True)

    def run_cleaning(self, clean):

        if self.cleaning_running:
            self.manual_status.configure(
                text=self.ui_text("already_running")
            )
            return

        self.cleaning_running = True

        self.simulate_button.configure(state="disabled")
        self.clean_button.configure(state="disabled")

        status_key = "working_cleaning" if clean else "working_simulation"

        self.manual_status.configure(
            text=self.ui_text(status_key)
        )

        thread = threading.Thread(
            target=self.cleaning_worker,
            args=(clean,),
            daemon=True
        )

        thread.start()

    def cleaning_worker(self, clean):

        try:
            profiles = get_user_profiles()
            current_profile = Path.home().resolve()

            profile = next(
                (
                    item for item in profiles
                    if item.resolve() == current_profile
                ),
                None
            )

            if profile is None:
                raise RuntimeError(self.ui_text("no_profile"))

            temp_dir = profile / "AppData" / "Local" / "Temp"

            if not temp_dir.is_dir():
                raise RuntimeError(self.ui_text("no_temp"))

            stats = clean_temp_directory(
                temp_dir=temp_dir,
                days=0,
                clean=clean
            )

            self.after(
                0,
                lambda: self.finish_cleaning(clean, stats)
            )

        except Exception as error:
            self.logger.exception("Falha na operação de limpeza.")

            self.after(
                0,
                lambda message=str(error): self.cleaning_error(message)
            )

    def finish_cleaning(self, clean, stats):

        self.cleaning_running = False

        self.simulate_button.configure(state="normal")
        self.clean_button.configure(state="normal")

        size_bytes = (
            stats.get("deleted_bytes", 0)
            if clean
            else stats.get("total_bytes", 0)
        )

        size_mb = size_bytes / (1024 ** 2)

        if clean:
            result = self.ui_text("cleaning_result").format(
                files=stats["files_deleted"],
                size=size_mb,
                in_use=stats["files_in_use"],
                denied=stats["access_denied"],
                errors=stats["errors"]
            )

            mode = "Limpeza"
            files_count = stats["files_deleted"]

        else:
            result = self.ui_text("simulation_result").format(
                files=stats["files_found"],
                size=size_mb
            )

            mode = "Simulação"
            files_count = stats["files_found"]

        self.manual_status.configure(text=result)

        operation = "Limpeza manual" if clean else "Simulação manual"

        try:
            record_execution(
                operation=operation,
                files_found=stats.get("files_found", 0),
                files_deleted=stats.get("files_deleted", 0),
                bytes_freed=stats.get("deleted_bytes", 0) if clean else 0,
                files_in_use=stats.get("files_in_use", 0),
                access_denied=stats.get("access_denied", 0),
                errors=stats.get("errors", 0),
                days=0,
                profiles=1,
            )

        except OSError as error:
            self.logger.exception(
                "Não foi possível gravar no histórico persistente."
            )

            messagebox.showwarning(
                "Histórico",
                f"A operação terminou, mas não foi possível salvar o histórico: {error}",
                parent=self,
            )

        self.refresh_history()
        self.refresh_home()

        self.logger.info(
            "%s concluída | Arquivos: %s | Bytes: %s | Em uso: %s | "
            "Acesso negado: %s | Erros: %s",
            mode,
            files_count,
            size_bytes,
            stats["files_in_use"],
            stats["access_denied"],
            stats["errors"]
        )

    def cleaning_error(self, error):

        self.cleaning_running = False

        self.simulate_button.configure(state="normal")
        self.clean_button.configure(state="normal")

        self.manual_status.configure(
            text=self.ui_text("error").format(error=error)
        )

    # Atualização do histórico
    def refresh_history(self):

        self.history_text.configure(state="normal")
        self.history_text.delete("1.0", "end")

        try:
            entries = load_history()

            lines = [
                format_history_entry(entry)
                for entry in entries
            ]

        except Exception as error:
            self.logger.exception("Falha ao carregar histórico.")

            lines = [
                f"Não foi possível carregar o histórico: {error}"
            ]

        if lines:
            self.history_text.insert(
                "1.0",
                "\n\n".join(lines)
            )

        else:
            self.history_text.insert(
                "1.0",
                self.tr("no_history")
            )

        self.history_text.configure(state="disabled")

    # Página de histórico
    def create_history(self):

        page = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.create_title(
            page,
            self.tr("history"),
            self.tr("history_description")
        )

        self.history_text = ctk.CTkTextbox(
            page,
            width=600,
            height=350
        )

        self.history_text.pack(
            fill="both",
            expand=True
        )

        self.history_text.insert(
            "1.0",
            self.tr("no_history")
        )

        self.history_text.configure(
            state="disabled"
        )

        self.after(100, self.refresh_history)

        return page


if __name__ == "__main__":

    # Solicita elevação automaticamente antes de abrir a interface.
    # O Windows ainda exibirá a confirmação do UAC por segurança.
    if not installer.is_admin():

        elevated = installer.relaunch_as_admin(sys.argv[1:])

        if not elevated:
            sys.exit(1)

        sys.exit(0)

    app = WindowsAutoCleaner()
    app.mainloop()