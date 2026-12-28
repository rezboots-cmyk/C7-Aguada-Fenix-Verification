"""Fetch and verify the two reference inputs. Run from AF003."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen

inputs = [
    ("map.jpg", "https://cdn.mos.cms.futurecdn.net/VwvN24SRHwjufVS7X98K4B.jpg",
     "d0e70069874c6fa6f6db09ff38e1848f6a78024e0f63e50bcab240483a9c3204"),
    ("stars.csv", "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv",
     "d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd"),
]
for name, source, expected in inputs:
    path = Path(name)
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(source, timeout=120) as response:
            data = response.read()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"{name} differs from the reference input. Check source and version.")
    if not path.exists():
        path.write_bytes(data)
    print(name, "verified")
