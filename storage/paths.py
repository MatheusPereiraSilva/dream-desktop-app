from pathlib import Path


def app_base_dir() -> Path:
    """
    Base directory for the DREAM application inside the project workspace.
    """
    path = Path(__file__).resolve().parent.parent / "runtime_data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def data_dir() -> Path:
    """
    Base data directory.
    """
    path = app_base_dir() / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def exports_dir() -> Path:
    """
    Directory for exported data.
    """
    path = app_base_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def main_database_path() -> Path:
    """
    Main shared database path.
    """
    return data_dir() / "database.db"


def conversations_db_path() -> Path:
    """
    Conversations database path.
    """
    path = data_dir() / "conversations"
    path.mkdir(parents=True, exist_ok=True)
    return path / "conversations.db"


def episodic_memory_db_path() -> Path:
    """
    Episodic memory database path.
    """
    path = data_dir() / "memory"
    path.mkdir(parents=True, exist_ok=True)
    return path / "episodic.db"


def export_file(name: str, ext: str = "json") -> Path:
    """
    Generate an export file path with given name and extension.
    """
    filename = f"{name}.{ext.lstrip('.')}"
    return exports_dir() / filename
