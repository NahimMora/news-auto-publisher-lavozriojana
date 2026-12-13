"""Congelar las entradas de cada versión sin conectar al proveedor."""
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch
from dotenv import load_dotenv

here = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
load_dotenv(here/"none")
from tests.test_editorial_close import FLAGS, fixture, rw, cg, ed

extra = {
    1: ["La sala infantil funcionará de 9 a 12.", "Los libros se podrán devolver en el buzón de la entrada incluso fuera de horario.", "La hemeroteca seguirá cerrada los sábados."],
    2: ["El expediente está en etapa preliminar.", "La fiscalía pidió los registros del local.", "Todavía no se incorporaron las grabaciones a la causa."],
    3: ["La atención termina a las 13:00.", "Los trámites se realizan en el centro vecinal.", "Quienes ya tienen turno conservan la fecha asignada.", "No se aceptan pedidos por teléfono."],
    7: ["El boleto estudiantil mantuvo su valor.", "El relevamiento compara las tarifas de cinco líneas.", "El informe no incluye los recorridos interurbanos."],
    9: ["El primer tiempo terminó 1 a 1.", "El equipo visitante había abierto el marcador de penal.", "La entrega de la copa fue después del partido."],
    10: ["La comisión de Hacienda presentó el proyecto.", "La sesión será pública.", "La discusión se centrará en los fondos para obras.", "El jueves no se votará el texto."],
    11: ["Las inscripciones cierran el viernes.", "Cada escuela puede presentar hasta dos proyectos de lectura.", "La organización recibe las propuestas en la biblioteca.", "El traslado queda a cargo de las escuelas."],
    17: ["El personal vial revisará el puente el lunes.", "Mientras tanto se mantiene el desvío por el camino viejo.", "El desvío solo está habilitado para vehículos livianos."],
}


long_cases = {
    31: (1, [
        "Para solicitar un préstamo a domicilio hay que mostrar la credencial vigente y completar una ficha en el mostrador de la sala principal.",
        "Las personas que todavía no tienen credencial pueden tramitarla en la misma visita con una constancia de domicilio.",
        "El personal recibirá pedidos de renovación hasta las 11 y entregará un comprobante con la nueva fecha de devolución.",
        "El catálogo se podrá consultar en las computadoras de la sala y la reserva se hará con el número del ejemplar.",
        "La biblioteca destinará un sector de la sala infantil a la lectura compartida con las familias que acompañen a los chicos.",
        "La convocatoria para voluntarios se difundirá en otro aviso que también incluirá el reglamento del espacio.",
        "La devolución de revistas queda fuera del sistema de buzón y debe hacerse de lunes a viernes en persona."]),
    32: (3, [
        "La fila para solicitar un turno se organiza en el patio cubierto y el ingreso al edificio se hace por el portón lateral.",
        "Las personas con movilidad reducida pueden usar la rampa ubicada junto a la puerta principal y esperar en la sala de recepción.",
        "La constancia de la solicitud se entrega en papel y debe conservarse hasta la fecha asignada para el trámite.",
        "El personal del centro vecinal orientará a las personas que necesiten asistencia para completar los formularios.",
        "La mesa de consultas funciona junto a la entrada y cuenta con un espacio de espera para los acompañantes.",
        "El personal explicó que el centro sigue con sus actividades habituales en las otras dependencias del edificio.",
        "La renovación de credenciales queda excluida del operativo y se mantiene en la oficina habitual."]),
    33: (11, [
        "La inscripción se completa con una reseña de la propuesta, el nombre de la escuela y la cantidad de estudiantes que asistirán.",
        "Los proyectos pueden presentarse en papel o en un archivo digital que se entrega al personal de la biblioteca.",
        "La actividad está dirigida a los cursos del último año de primaria y contará con un espacio de lectura en voz alta.",
        "Cada grupo estará acompañado por docentes de su escuela durante la visita y podrá recorrer los puestos de las editoriales.",
        "El circuito incluye una visita a la sala de lectura de la biblioteca y una charla con quienes coordinan las actividades.",
        "La organización pondrá a disposición el cronograma completo en la entrada de la feria durante las jornadas.",
        "La participación de menores requiere autorización escrita de sus familias."]),
}


def example(i):
    base, more = long_cases.get(i, (i, []))
    item, response, _ = fixture(base)
    item["parrafos"].extend(extra.get(base, []))
    if more:
        item["parrafos"] = [" ".join(item["parrafos"]+more)]
        assert len(item["parrafos"][0]) > 860
    with patch.object(rw, "chat_completion", return_value=json.dumps(response)):
        article = rw.rewrite_noticia(dict(item))
    return item, article


def freeze():
    records = {}
    for i in (long_cases if "--long" in sys.argv else range(1, 31)):
        item, article = example(i)
        for task in ("ig", "web", "title"):
            if (i in long_cases and task == "title") or (i not in long_cases and ((task == "web" and i not in extra) or (task == "ig" and i == 6))):
                continue
            with patch("utils.ai_client.chat_completion", return_value="{}") as client, patch.object(rw,"chat_completion",client):
                if task == "ig":
                    cg.generate_caption(rw.build_meta_item(article))
                elif task == "web":
                    ed._call_ai_enricher(rw.build_web_item(item, article))
                else:
                    rw._call_combined(item, "")
                args = client.call_args_list[0].kwargs
                records[f"{task}-{i}"] = {k: args[k] for k in ("messages","temperature","max_tokens")}
    return records


if __name__ == "__main__":
    with patch.dict(os.environ, FLAGS):
        Path(sys.argv[1]).write_text(json.dumps(freeze(),ensure_ascii=False),encoding="utf8")
