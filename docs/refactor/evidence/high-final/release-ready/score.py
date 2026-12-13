"""Reproducir la validación de salidas crudas sin volver a llamar al modelo."""
import json
import os
import sys
from unittest.mock import patch

from prepare import here, FLAGS, example, rw, ed, cg


def assess(row):
    _,task,index = row["id"].split("-")
    item, article = example(int(index))
    try:
        data = json.loads(row["answer"])
        if task=="title":
            with patch.object(rw,"chat_completion",return_value=row["answer"]):
                rw._candidate_title(item, True)
            return [], data["titulo"]
        if task=="ig":
            return cg.caption_errors(article,data), data["texto_instagram"]
        web = rw.build_web_item(item, article)
        result = ed._result_from_ai_payload(data, web)
        errors = ed.validate_editorial_result(result,web)
        errors += ed._quality_warnings(result,min_score=1,item=web)
        body = [result.lead]
        for section in result.sections:
            body.extend(section.paragraphs+section.items)
        return errors, "\n".join(body+[result.closing_paragraph]).strip()
    except (KeyError, ValueError, TypeError) as exc:
        return [str(exc)], ""


if __name__=="__main__":
    with patch.dict(os.environ, FLAGS):
        rows = json.loads((here/"gemini.json").read_text("utf8"))
        scores = {}
        for row in rows:
            if row["id"][0] not in sys.argv[1]:
                continue
            errors, body = assess(row)
            scores[row["id"]] = dict(errors=sorted(set(errors)),words=len(body.split()),body=body)
        (here/("scores-"+sys.argv[1]+".json")).write_text(
            json.dumps(scores,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
