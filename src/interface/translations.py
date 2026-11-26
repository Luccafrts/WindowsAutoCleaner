import ctypes
from ctypes import wintypes


TRANSLATIONS = {
    "pt": {
        "app_title": "Windows Auto Cleaner",
        "home": "Início",
        "schedule": "Agendamento",
        "manual_cleaning": "Limpeza manual",
        "history": "Histórico",
        "home_description": "Visão geral do Windows Auto Cleaner.",
        "status": "Status",
        "last_cleaning": "Última limpeza",
        "files_deleted": "Arquivos excluídos",
        "space_freed": "Espaço liberado",
        "not_configured": "Não configurado",
        "no_execution": "Nenhuma execução",
        "schedule_description": "Configure quando a limpeza automática será executada.",
        "week_days": "Dias da semana",
        "time": "Horário",
        "minimum_age": "Idade mínima dos arquivos (dias)",
        "save_settings": "Salvar configurações",
        "manual_description": "Execute uma limpeza ou faça uma simulação antes.",
        "choose_operation": "Escolha uma operação:",
        "simulate": "Simular limpeza",
        "start_cleaning": "Iniciar limpeza",
        "waiting": "Aguardando operação...",
        "history_description": "Consulte os registros das limpezas realizadas.",
        "no_history": "Nenhum histórico carregado.",
        "monday": "Segunda-feira",
        "tuesday": "Terça-feira",
        "wednesday": "Quarta-feira",
        "thursday": "Quinta-feira",
        "friday": "Sexta-feira",
        "saturday": "Sábado",
        "sunday": "Domingo"
    },

    "en": {
        "app_title": "Windows Auto Cleaner",
        "home": "Home",
        "schedule": "Schedule",
        "manual_cleaning": "Manual cleaning",
        "history": "History",
        "home_description": "Windows Auto Cleaner overview.",
        "status": "Status",
        "last_cleaning": "Last cleaning",
        "files_deleted": "Files deleted",
        "space_freed": "Space freed",
        "not_configured": "Not configured",
        "no_execution": "No execution",
        "schedule_description": "Configure when automatic cleaning will run.",
        "week_days": "Days of the week",
        "time": "Time",
        "minimum_age": "Minimum file age (days)",
        "save_settings": "Save settings",
        "manual_description": "Run a cleaning operation or simulate it first.",
        "choose_operation": "Choose an operation:",
        "simulate": "Simulate cleaning",
        "start_cleaning": "Start cleaning",
        "waiting": "Waiting for operation...",
        "history_description": "View records of previous cleaning operations.",
        "no_history": "No history loaded.",
        "monday": "Monday",
        "tuesday": "Tuesday",
        "wednesday": "Wednesday",
        "thursday": "Thursday",
        "friday": "Friday",
        "saturday": "Saturday",
        "sunday": "Sunday"
    },

    "es": {
        "app_title": "Windows Auto Cleaner",
        "home": "Inicio",
        "schedule": "Programación",
        "manual_cleaning": "Limpieza manual",
        "history": "Historial",
        "home_description": "Resumen de Windows Auto Cleaner.",
        "status": "Estado",
        "last_cleaning": "Última limpieza",
        "files_deleted": "Archivos eliminados",
        "space_freed": "Espacio liberado",
        "not_configured": "No configurado",
        "no_execution": "Ninguna ejecución",
        "schedule_description": "Configura cuándo se realizará la limpieza automática.",
        "week_days": "Días de la semana",
        "time": "Horario",
        "minimum_age": "Antigüedad mínima de los archivos (días)",
        "save_settings": "Guardar configuración",
        "manual_description": "Ejecuta una limpieza o realiza una simulación primero.",
        "choose_operation": "Elige una operación:",
        "simulate": "Simular limpieza",
        "start_cleaning": "Iniciar limpieza",
        "waiting": "Esperando operación...",
        "history_description": "Consulta los registros de las limpiezas realizadas.",
        "no_history": "No hay historial cargado.",
        "monday": "Lunes",
        "tuesday": "Martes",
        "wednesday": "Miércoles",
        "thursday": "Jueves",
        "friday": "Viernes",
        "saturday": "Sábado",
        "sunday": "Domingo"
    }
}


def get_windows_language():
    """Identifica o idioma preferido da interface do Windows."""

    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        get_languages = kernel32.GetUserPreferredUILanguages

        get_languages.argtypes = [
            wintypes.DWORD,
            ctypes.POINTER(wintypes.ULONG),
            wintypes.LPWSTR,
            ctypes.POINTER(wintypes.ULONG)
        ]

        get_languages.restype = wintypes.BOOL

        count = wintypes.ULONG()
        size = wintypes.ULONG()

        # Obtém o tamanho necessário para armazenar os idiomas.
        if not get_languages(
            0x8,
            ctypes.byref(count),
            None,
            ctypes.byref(size)
        ):
            return "en"

        buffer = ctypes.create_unicode_buffer(size.value)

        if not get_languages(
            0x8,
            ctypes.byref(count),
            buffer,
            ctypes.byref(size)
        ):
            return "en"

        language_tag = buffer.value.split("-")[0].lower()

        # Se o idioma não estiver disponível, utiliza inglês.
        if language_tag not in TRANSLATIONS:
            return "en"

        return language_tag

    except Exception:
        return "en"


def translate(language, key):
    """Retorna a tradução correspondente."""

    translations = TRANSLATIONS.get(
        language,
        TRANSLATIONS["en"]
    )

    return translations.get(
        key,
        TRANSLATIONS["en"].get(key, key)
    )