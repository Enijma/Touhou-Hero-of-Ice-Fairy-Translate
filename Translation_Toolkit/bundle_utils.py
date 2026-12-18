import os
import json
import base64
import struct
from typing import Callable, Dict, List, Optional, Tuple
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

AES_KEY = b'SuperCrazyRabbit'


def get_unityfs_size(data: bytes) -> int:
    """Извлекает точный размер UnityFS архива из заголовка, отсекая padding байты AES."""
    try:
        null1 = data.find(b'\x00')
        if null1 == -1:
            return len(data)
        offset = null1 + 1 + 4
        null2 = data.find(b'\x00', offset)
        if null2 == -1:
            return len(data)
        offset = null2 + 1
        null3 = data.find(b'\x00', offset)
        if null3 == -1:
            return len(data)
        offset = null3 + 1
        size = struct.unpack('>q', data[offset:offset + 8])[0]
        return size if 0 < size <= len(data) else len(data)
    except Exception:
        return len(data)


def decrypt_bundle_bytes(raw: bytes) -> Tuple[bytes, bool]:
    """Возвращает (unityfs_bytes, was_encrypted). Автоматически определяет AES-шифрование."""
    if raw.startswith(b'UnityFS'):
        return raw, False
    cipher = Cipher(algorithms.AES(AES_KEY), modes.ECB(), backend=default_backend())
    dec_data = cipher.decryptor().update(raw) + cipher.decryptor().finalize()
    if dec_data.startswith(b'UnityFS'):
        return dec_data[:get_unityfs_size(dec_data)], True
    raise ValueError("Файл не является валидным UnityFS бандлом (ни открытым, ни зашифрованным AES).")


def load_bundle_bytes(bundle_path: str) -> Tuple[bytes, bool]:
    """Читает .bundle с диска и при необходимости расшифровывает."""
    with open(bundle_path, 'rb') as f:
        raw = f.read()
    return decrypt_bundle_bytes(raw)


def save_bundle_bytes(data: bytes, encrypt: bool = False, zero_pad: bool = False) -> bytes:
    """Готовит .bundle к записи: в актуальной версии игры шифрование отключено (encrypt=False)."""
    if not encrypt:
        return data
    pad_len = 16 - (len(data) % 16) if (len(data) % 16) != 0 else 0
    if pad_len > 0:
        pad = (b'\x00' * pad_len) if zero_pad else bytes([pad_len] * pad_len)
        data = data + pad
    cipher = Cipher(algorithms.AES(AES_KEY), modes.ECB(), backend=default_backend())
    return cipher.encryptor().update(data) + cipher.encryptor().finalize()


def find_game_paths(game_root: str) -> Tuple[Optional[str], Optional[str]]:
    """Находит папку StreamingAssets игры и имя *_Data каталога."""
    for entry in os.listdir(game_root):
        full_entry = os.path.join(game_root, entry)
        if not os.path.isdir(full_entry) or not entry.endswith("_Data"):
            continue
        sa_dir = os.path.join(full_entry, "StreamingAssets")
        if os.path.isdir(sa_dir):
            aa_sw = os.path.join(sa_dir, "aa", "StandaloneWindows64")
            if os.path.isdir(aa_sw) or os.path.exists(os.path.join(sa_dir, "Dialogue.xlsx")):
                return sa_dir, entry

    for root, _, files in os.walk(game_root):
        if any(x in root for x in ["Dist_Patch", "Translation_Toolkit", "Translation_Work"]):
            continue
        if os.path.basename(root) == "StreamingAssets":
            if "Dialogue.xlsx" in files or os.path.exists(os.path.join(root, "aa", "catalog.json")):
                return root, os.path.basename(os.path.dirname(root))
    return None, None


class CatalogIndex:
    """Индекс соответствия путей ассетов и имён .bundle из Unity Addressables catalog.json."""

    def __init__(self, aa_dir: str):
        self.aa_dir = aa_dir
        self.bundle_dir = os.path.join(aa_dir, "StandaloneWindows64")
        self.catalog_path = os.path.join(aa_dir, "catalog.json")
        self.asset_to_bundles: Dict[str, List[str]] = {}
        self.bundle_to_assets: Dict[str, List[str]] = {}

        if os.path.exists(self.catalog_path):
            self._parse_catalog()

    def _parse_catalog(self) -> None:
        with open(self.catalog_path, 'r', encoding='utf-8') as f:
            cat = json.load(f)

        internal_ids = cat.get("m_InternalIds", [])
        bucket_bytes = base64.b64decode(cat["m_BucketDataString"])
        entry_bytes = base64.b64decode(cat["m_EntryDataString"])

        entry_count = struct.unpack_from("<i", entry_bytes, 0)[0]
        entries = [struct.unpack_from("<7i", entry_bytes, 4 + i * 28) for i in range(entry_count)]

        b_count = struct.unpack_from("<i", bucket_bytes, 0)[0]
        buckets = []
        b_pos = 4
        for _ in range(b_count):
            key_off, cnt = struct.unpack_from("<2i", bucket_bytes, b_pos)
            b_pos += 8
            idxs = struct.unpack_from(f"<{cnt}i", bucket_bytes, b_pos)
            b_pos += 4 * cnt
            buckets.append((key_off, idxs))

        a2b: Dict[str, set] = {}
        b2a: Dict[str, set] = {}
        for e in entries:
            iid_idx, _prov, dep_idx, _dep_hash, _data_idx, _pk_idx, _rt_idx = e
            iid = internal_ids[iid_idx]
            if 0 <= dep_idx < len(buckets):
                for bi in buckets[dep_idx][1]:
                    dep_iid = internal_ids[entries[bi][0]]
                    bname = os.path.basename(dep_iid.replace("\\", "/"))
                    if bname.endswith(".bundle"):
                        a2b.setdefault(iid, set()).add(bname)
                        b2a.setdefault(bname, set()).add(iid)

        self.asset_to_bundles = {k: sorted(v) for k, v in a2b.items()}
        self.bundle_to_assets = {k: sorted(v) for k, v in b2a.items()}

    def find_bundles_by_predicate(self, predicate: Callable[[str], bool]) -> Dict[str, List[str]]:
        """Возвращает {bundle_filename: [matching_asset_paths]} для всех ассетов, удовлетворяющих predicate."""
        matched: Dict[str, List[str]] = {}
        for asset_path, bundles in self.asset_to_bundles.items():
            if predicate(asset_path):
                for b in bundles:
                    matched.setdefault(b, []).append(asset_path)
        return {b: sorted(set(paths)) for b, paths in matched.items()}

    def find_bundle_for_asset(self, asset_path: str) -> Optional[str]:
        """Возвращает имя .bundle для точного пути ассета (или None)."""
        bundles = self.asset_to_bundles.get(asset_path)
        if bundles:
            return bundles[0]
        target_low = asset_path.lower()
        for k, bs in self.asset_to_bundles.items():
            if k.lower() == target_low and bs:
                return bs[0]
        return None


def find_config_bundle(streaming_dir: str) -> Optional[str]:
    """Находит актуальный бандл конфигураций (через catalog.json или fallback)."""
    aa_dir = os.path.join(streaming_dir, "aa")
    sw_dir = os.path.join(aa_dir, "StandaloneWindows64")
    if os.path.exists(os.path.join(aa_dir, "catalog.json")):
        idx = CatalogIndex(aa_dir)
        bname = idx.find_bundle_for_asset("Assets/AddressableAssets/Config/CfgDialogue.txt")
        if bname:
            cand = os.path.join(sw_dir, bname)
            if os.path.exists(cand):
                return cand
    legacy = os.path.join(sw_dir, "assets-addressableassets-config_assets_all.bundle")
    return legacy if os.path.exists(legacy) else None
