import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.validar import validar


def cargar(tipo):
    return json.loads(Path("ejemplos", tipo + ".json").read_bytes())


def aviso(**datos):
    return validar("avisos/ejemplo.json", json.dumps({**cargar("aviso"), **datos}).encode())


class Propuestas(unittest.TestCase):
    def test_formatos(self):
        aviso()
        aviso(caso="ejemplo")
        validar("mejoras/acceso.json", Path("ejemplos/mejora.json").read_bytes())

    def test_rechazos(self):
        for datos in (dict(version=True), dict(caso=[]), dict(entidad=" "), dict(canal="otro"),
                      dict(comentario="prueba@example.invalid"), dict(comentario="600 000 000"),
                      dict(comentario="00000000T"), dict(comentario="<b>dato</b>"),
                      dict(url="https://example.org/info?correo=a"), dict(url="https://x.com/u/status/123"),
                      dict(url="https://example.org/600123456"), dict(url="http://example.org/fuente"),
                      dict(url="https://127.0.0.1/x"), dict(url="https://example.org/login/abc")):
            with self.subTest(campos=list(datos)), self.assertRaises(ValueError):
                aviso(**datos)
        for cuerpo in [b"{}", b"[]", b" " * 8193, b"\xff", b'{"version":1,"version":1}']:
            with self.assertRaises(ValueError):
                validar("avisos/ejemplo.json", cuerpo)

    def test_diff_git(self):
        ejemplo = Path("ejemplos/aviso.json").read_bytes()
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()
            def commit():
                git("add", ".")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "-c", "commit.gpgsign=false", "commit", "-qm", "test")
                return git("rev-parse", "HEAD")
            def comprobar(antes, despues, exito=False):
                script = Path("tools/validar.py").resolve()
                r = subprocess.run(["python3", "-IB", script, "--pr", antes, despues],
                                   cwd=repo, capture_output=True)
                self.assertEqual(r.returncode, 0 if exito else 1, r.stderr)
                self.assertNotIn(b"ejemplo.json", r.stderr)
            git("init", "-q", "--template=")
            Path(repo, "README.md").write_text("Prueba")
            base = commit()
            d = Path(repo, "avisos")
            d.mkdir()
            p = d / "ejemplo.json"
            p.write_bytes(ejemplo)
            uno = commit()
            comprobar(base, uno, True)
            (d / "otro.json").write_bytes(ejemplo)
            dos = commit()
            comprobar(base, dos)
            (d / "enlace.json").symlink_to("ejemplo.json")
            tres = commit()
            comprobar(dos, tres)
            p.unlink()
            cuatro = commit()
            comprobar(tres, cuatro)
            Path(repo, "otro.py").write_text("raise SystemExit(0)")
            comprobar(cuatro, commit())
