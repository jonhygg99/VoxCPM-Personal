import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import pytest

from voz_3idiomas import caso_omitido, leer_escenas, marcar_done


def test_leer_escenas_ignora_notas_finales(tmp_path):
    """El guion cierra con '## Notas'; no es una escena."""
    guion = tmp_path / "2_guion.md"
    guion.write_text(
        "# Guion\n\nEscena uno.\n\nEscena dos.\n\n---\n\n## Notas\n\n- Enlil: en-LIL.\n",
        encoding="utf-8",
    )

    assert leer_escenas(guion) == ["Escena uno.", "Escena dos."]


CLIP = "[CLIP 1 | Ana, 1995 | dice: “Yo no fui.” | https://x.test/watch?v=a | 1:02–1:09 | 01-ana.mp4 | derechos: pendiente]"


def test_leer_escenas_clip_narra_solo_la_parafrasis(tmp_path):
    guion = tmp_path / "2_script.md"
    guion.write_text("Antes.\n%s(Lo que dijo.)\nEn medio.\n\n%s()\n\nFin.\n" % (CLIP, CLIP), encoding="utf-8")
    assert leer_escenas(guion) == ["Antes.", "Lo que dijo.", "En medio.", "Fin."]


@pytest.mark.parametrize("mala", [CLIP, CLIP + "(a (b))", "Texto " + CLIP + "(a)", "[CLIP 1 | Ana](a)", CLIP.replace("dice: ", "") + "(a)"])
def test_leer_escenas_clip_mal_escrito_se_detiene(tmp_path, mala):
    guion = tmp_path / "2_script.md"
    guion.write_text("Antes.\n\n" + mala + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="linea 3"):
        leer_escenas(guion)


def test_leer_escenas_clip_sin_palabras(tmp_path):
    guion = tmp_path / "2_script.md"
    sonido = CLIP.replace("dice: “Yo no fui.”", "dice:")
    guion.write_text("Antes.\n\n%s()\n\n%s(Aplausos.)\n" % (sonido, sonido), encoding="utf-8")
    assert leer_escenas(guion) == ["Antes.", "Aplausos."]


def test_caso_omitido_con_archivo_done(tmp_path):
    caso = tmp_path / "caso"
    caso.mkdir()
    assert caso_omitido(caso) is False
    (caso / "done.md").write_text("", encoding="utf-8")
    assert caso_omitido(caso) is True


def test_caso_omitido_con_status_published(tmp_path):
    caso = tmp_path / "caso"
    caso.mkdir()
    (caso / "5_publicacion.md").write_text("# Pub\n\nTexto.\n\nStatus: Published\n", encoding="utf-8")
    assert caso_omitido(caso) is True
    (caso / "5_publicacion.md").write_text("# Pub\n\nTexto.\n", encoding="utf-8")
    assert caso_omitido(caso) is False


def test_marcar_done_crea_archivo(tmp_path):
    caso = tmp_path / "caso"
    caso.mkdir()
    marcar_done(caso)
    assert (caso / "done").is_file()
    assert caso_omitido(caso) is True
