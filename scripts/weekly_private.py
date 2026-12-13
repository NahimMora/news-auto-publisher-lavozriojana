"""Solo salida privada. Sin cron ni subida a repositorios."""
import argparse
import json
import os
from pathlib import Path
import sys
from datetime import date,timedelta
from dotenv import load_dotenv

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
load_dotenv(dotenv_path=os.devnull)
from utils.weekly_export import archive,collect_closed,read_week,media_kit
from utils.file_manager import load_json,save_json
from utils.paths import data_dir
from utils.growth_measurement import load_inventory


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("monday",type=date.fromisoformat)
    parser.add_argument("--folder",type=Path,required=True)
    parser.add_argument("--c3",action="store_true")
    parser.add_argument("--revision",type=int,default=1)
    args=parser.parse_args()
    folder=args.folder.resolve()
    if folder==root or root in folder.parents or not os.environ.get("LVR_DATA_DIR"):
        parser.error("Indicá un destino privado externo y datos locales aislados")
    weeks=[]
    if args.c3:
        for days in (0,7):
            weeks.append(read_week(args.monday-timedelta(days=days),os.environ["WEBAPP_BASE_URL"],os.environ["WEB_STATS_READ_KEY"]))
    staged=collect_closed(args.monday,folder/"staging"/str(args.revision),page_views=weeks)
    row=json.loads((staged/"snapshot.json").read_text("utf8"))
    target=archive(row,folder,revision=args.revision)
    kit=media_kit(args.monday,{"inventory":load_inventory(),"media":
        load_json(str(data_dir()/"ig_media_insights.json"),{},expected_type=dict).get("media",{})})
    from utils.editorial_memory import _freeze
    _freeze(target/"private-kit.json",json.dumps(kit,sort_keys=True).encode())
    print("Corte privado",row["week"],"revisión",args.revision)


if __name__=="__main__":
    main()
