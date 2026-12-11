import hmac
import time
import streamlit as st
from core.config import secret


@st.cache_resource
def _client(url: str, key: str):
    from supabase import create_client
    return create_client(url, key)


def _table(name: str):
    url, key = secret("SUPABASE_URL"), secret("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("Supabase ayarlanmamış. Streamlit secrets alanını doldurun.")
    return _client(url, key).table(name)


def _run(action):
    """(veri, hata_mesajı) döndürür; uygulama çökmez."""
    try:
        return action().data or [], None
    except RuntimeError as e:
        return [], str(e)
    except Exception as e:
        return [], f"Veritabanı hatası ({type(e).__name__}). Bağlantıyı ve schema.sql'i kontrol edin."


def fetch(table: str, limit: int = 500):
    return _run(lambda: _table(table).select("*").order("id", desc=True).limit(limit).execute())


def insert(table: str, row: dict):
    return _run(lambda: _table(table).insert(row).execute())[1]


def update(table: str, row_id: int, values: dict):
    return _run(lambda: _table(table).update(values).eq("id", row_id).execute())[1]


def admin_ok(key: str) -> bool:
    """Herkese açık sitede yazma işlemleri yalnızca yönetici parolasıyla yapılır."""
    expected = secret("ADMIN_PIN")
    if not expected:
        st.caption("Kaydetme kapalı: ADMIN_PIN tanımlı değil.")
        return False
    pin = st.text_input("Yönetici parolası (kaydetmek için)", type="password", key=key)
    if not pin:
        return False
    if hmac.compare_digest(pin.encode(), expected.encode()):
        return True
    time.sleep(1)
    st.error("Parola yanlış.")
    return False


def select(table: str, build):
    return _run(lambda: build(_table(table).select("*")).execute())


def upsert(table: str, rows: list):
    return _run(lambda: _table(table).upsert(rows).execute())[1]


def upsert_new(table: str, rows: list, conflict: str):
    """Var olan kaydı değiştirmeden yalnızca yenileri ekler."""
    return _run(lambda: _table(table).upsert(rows, on_conflict=conflict, ignore_duplicates=True).execute())[1]


def delete(table: str, row_id: int):
    return _run(lambda: _table(table).delete().eq("id", row_id).execute())[1]
